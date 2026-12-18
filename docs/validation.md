# Workspace validation

Validated on 2026-10-11 on this Windows machine. The game installation is Steam
app 1086940, build 25605617. This record describes workspace/toolchain checks,
not a finished outfit's appearance or gameplay.

## Passed

- `python outfit.py doctor --run`: Python 3.12.10; native Divine --help; texconv
  --help; portable Blender 4.5.14 with `io_scene_dos2de` enabled, native Divine
  path, BG3 game setting, X-flip off and GR2 enabled; game/profile discovery;
  local GustavX dependency read successfully.
- `python -m unittest tests.test_outfits -v`: 19 tests. Version packing, manifest
  validation, localization/escaping, camp/combat inheritance, root-template
  equipment shape, generated-directory ownership, profile preservation/idempotence,
  required pak files, source hashes, mesh requirements and texture fallback.
- `python tools/smoke_test.py`: disposable six-file data paks for all nine presets;
  original synthetic meshes exported as GLB and addon-driven GR2; skinned GR2
  conversion/readback; BM/NM/PM/MSK DDS conversion; all three banks compiled to LSF
  and read back successfully; complete 19-file mesh pak listing verified.
- `workshop-camp` and `workshop-armour`: generated, compiled, packed and listed.
  Each has the six required data files. These examples use vanilla parent visuals.
- HUM_F/HUM_M/HUM_FS/HUM_MS vanilla bodies extracted with size checks, converted
  to glTF and opened in Blender with skeleton metadata. Reference `.blend` scenes
  contain 82/82/80/82 bones respectively; lower LOD meshes are hidden.
- All nine preset parent template UUIDs exist in the local Shared root templates.
  Corresponding stats parents were confirmed in Shared's Armor.txt. Native
  `CHAR_BASE.lsf` and its texture parameter names were confirmed in Materials.pak.
- Blender archive checksum matches the official SHA256 manifest. Portable tool
  versions/commit and download hashes are pinned for recreation.

No starter pak was deployed, no game was launched or restarted, and the existing
Mods directory and modsettings.lsx were not modified.

## Remaining validation for authored outfits

- In-game appearance, equipment inheritance and runtime loading of generated
  banks have not been tested. Successful compilation is not an in-game test.
- The synthetic skin has two test bones; it proves conversion and packing, not
  correct binding to a BG3 body. Original fitted garments need actual transferred
  vanilla weights and in-game animation tests.
- Unfitted races now get the parent's full race map (see the 2026-11-15 record
  below). In game on Derethee 1.0.0.26, elf and tiefling females wore the HUM_F mesh
  and other bodies showed the vanilla camp clothes (the 1.0.0.26 record below).
  Camp-body race overrides can disable expected fallback for some races.
  The other races' default parents still need checking for each parent template.
- Vertex-color cutting and multiple materials are not implemented
  or validated by the simple one-material pipeline. LOD meshes are built since 2026-11-25
  (`windows-workflow.md`, "Distance versions"); the Y2K items' look right in game (1.0.0.20). Dye channels from the MSK work
  in game on Derethee 1.0.0.26 (the user, 2026-11-20). Custom inventory icons are built since Derethee 1.0.0.19
  (2026-11-20), and item and container icons look right in game since 1.0.0.26. Cloth meshes (further skinned meshes on
  the same material, flagged Cloth) are built since 2026-11-19. Dorothy 1.0.0.8's
  swing in game; where they hang is set by where the pin ends (below). A
  garment's own cloth colliders are built since Dorothy 1.0.0.10, and its arm
  capsules work in game. The HUM_F body's leg capsules act on a mod's cloth as
  well (Dorothy 1.0.0.11), so Dorothy 1.0.0.12 ships its thigh tails skinned,
  which looks right in game.
- Live deployment was first exercised for Neon campwear (discarded since); see the record below.
- The reference extractor reads named base packages. It does not automatically
  overlay hotfix packages; recheck parents and references after relevant game updates.

The earlier Linux guide's open questions about unknown glove/head/cloak/combat
parents were resolved for the specific presets documented here. Other parents
still need individual verification.

## Pop Princess Peekaboo skirt test 1.0.0.6, seen in game 2026-12-03: A (back hem 0.96) picked

The user asked for the Peekaboo skirt's hem to angle up "from the front to the back", the back "hiked up just enough so
that the bottom of the buttocks are visible", and picked two heights from the clay sheet
(`projects/pop-princess/review/skirt-hike-v1.png`): "make two, 0.96 and 0.99, and build the test". Test mod
`PopPrincessTest` (bundle `projects/pop-princess-test`), straight into the Tutorial Chest, Body Type 1 (HUM_F) only:
- **A, "Peekaboo Test A: back hem 0.96"** (`projects/pop-princess-test-hike960`) and **B, "Peekaboo Test B: back hem
  0.99"** (`-hike990`): the Peekaboo tee as passed, the skirt with its hem on one plane from z 0.88 in front to 0.96 / 0.99
  at the centre back (side 0.915 / 0.928; 16.5 / 22.1 degrees), and the briefs with the thong's back strip kept up the
  cleft to z 1.08 (it was trimmed at 1.03 under the level skirt). Method: docs/developer-handbook.md, 2026-12-03 "A hem
  tilted toward the back". The clothes item's maps unchanged; the pleats' paint is squeezed to 0.67 / 0.55 of its length
  at the centre back.
- **Offline pose check** [measured, `tools/check_pop_princess_skirt_hike.py`,
  `projects/pop-princess/review/skirt-hike-measure.json`], against the passed level skirt in HUM_F idle, walk, run,
  sprint, sneak walk and sneak and ELF_F idle, walk and run: no worse anywhere. Idle, walks and runs 0 frames through
  (all three). Sprint the same as passed (43 mm at the front thigh and hips, the front is unchanged). Sneak walk better at
  the back: back thigh 0 mm (level 51), seat 31 / 6 mm (level 44). Hands inside the skirt in the walks 10-11 mm (level
  9-14). Seat bare from straight behind, in motion: level 3%, A 32-46%, B 62%; from 40 degrees above: level 0%, A 8-11%,
  B 22-31% (the share counts z 0.86-1.08, so the level skirt's 3% is thigh under its hem).
- **Built:** garment check 0 folded or mis-wound UV triangles and 0 rest crossings on all three meshes of each item;
  distance versions 8,095 / 5,907 (A) and 7,963 / 5,849 (B) triangles at 12 and 25 m. Pak SHA-256 `014dfb54b56dab39...`.
- **Installed 2026-12-03** with BG3 and the Toolkit closed: the installed pak matches the build; the mod list has
  `PopPrincessTest` at 1.0.0.6 beside Pop Princess 1.0.0.28 (21 entries). Not a Toolkit mod: no sync. Not committed.
- How to read it [mine]: if A shows the lower curve of the seat from a normal camera and B shows too much, the real
  skirt takes 0.96; if A hides it in motion, B (or between). Check also that the front looks as it did, the back hem
  reads as a smooth rise and not a step, the thong strip sits in the cleft with no gap, and the squeezed pleat paint at
  the back doesn't read as wrong.
- **The user, in game (2026-12-03): A picked.** "A is just right. B is too overt. Looks great, I'll go with that." The
  Peekaboo item takes skirt A and the briefs with the strip from 1.0.0.29 (below).

## Pop Princess Outfit: Toolkit identity, 1.0.0.24 built, synced and installed (2026-12-03)

The user created the Toolkit project `PopPrincessOutfit` on 2026-12-03. The Toolkit named the module folder
`PopPrincessOutfit_67be076e-e855-4204-7809-a95975e2ce8d` and gave it module UUID `67be076e-e855-4204-7809-a95975e2ce8d`.
The bundle adopted both. The test identity `59e3c1ac-a491-4bf0-8932-8f278ee63c57` is retired; never reuse it. Item
template UUIDs and handles are unchanged.

- Before the switch: 1.0.0.22 put only the backpack in the Tutorial Chest (1.0.0.21 also dropped the Modest Tee and Skirt
  loose there: no `loot.json` in `pop-princess-covered`); 1.0.0.23 has the Peekaboo icon redone (D, picked by the user).
  Neither seen in game yet.
- **Build 1.0.0.24** (`projects/pop-princess/dist/PopPrincessOutfit_67be076e-e855-4204-7809-a95975e2ce8d.pak`):
  Version64 36028797018963992; no generated file names the old UUID; banks in `Content/[PAK]_PopPrincessOutfit`, the
  folder the Toolkit created. No publish logo yet.
- **Retired by hand**, BG3 and the Toolkit closed: the old pak and its `.pak.pre-outfits` copy moved to
  `projects/pop-princess/dist/deployment-backups/20261203-185141-retire-test-identity/` with the profile as it was;
  the old entry removed (20 -> 19 entries, every other entry unchanged, LF kept); the old build pak moved to
  `dist/retired/`. Then `outfit.py deploy`: the new pak installed (SHA-256 equal to the build), one Pop Princess entry
  at 1.0.0.24, 20 entries.
- **Toolkit sync:** applied with BG3 and the Toolkit closed; a second dry run finds 78 files matching and no extra
  workspace files. The Toolkit's `meta.lsx` has the build's name, author, description and Version64. Backup:
  `projects/pop-princess/toolkit-backup/20261203-185204`.
- Saves holding the old module's items will show them missing; take fresh ones from the Tutorial Chest.
- **1.0.0.25** (Version64 36028797018963993), the same day: only the publish logo added, the mod.io cover with
  Serelith Moonspire (`projects/pop-princess/thumbnail-brief.md`). Installed (SHA-256 equal to the build, one Pop
  Princess entry at 1.0.0.25, 20 entries) and synced to the Toolkit (a second dry run: 80 files matching). Backup:
  `projects/pop-princess/toolkit-backup/20261203-190129`. The turnaround sheet is in `projects/pop-princess/art/promo/`.
- **1.0.0.26** (Version64 36028797018963994): the Peekaboo icon scaled to 0.89 of its width to match the model's own
  proportions (handbook, 2026-12-03 icon entry), and the cover recomposed with it. Installed (SHA-256 equal to the
  build, 20 entries) and synced (80 files matching). Backup: `projects/pop-princess/toolkit-backup/20261203-190500`.
- **Publish Local 1.0.0.27**, by the user: audited with `tools/audit_publish_local.py pop-princess`, passed (78 files
  identical; only ours has the top-level `.loca`; `GUI/metadata.lsf` and `meta.lsx` differ as allowed; the logo is in).
  Version64 36028797018963995, MD5 `a13d6ac48b96bb41cfd8a54b25a7ed86`, PublishHandle 0. Profile entry raised to both,
  BG3 and the Toolkit closed: only those two lines changed, 174 lines and 20 entries before and after, CRLF kept.
  Backup: `projects/pop-princess/dist/deployment-backups/20261203-191101-raise-1.0.0.27/`. Next build > 1.0.0.27.
- **1.0.0.28** (Version64 36028797018963996, SHA-256 `520847ebbd62b110...`): a fifth item, the Pop Princess Choker
  and Navel Bar (`projects/pop-princess-choker`, Underwear slot, HUM_F; template `86aba484-d97b-42ea-aee1-79559ce656e9`),
  added to the backpack and the bundle; the backpack's and the bundle's text name it (bundle 247 characters). The item:
  a black lace band (`Choker_2S`, two-sided, 2,304 triangles) and a curved silver bar (`NavelBar`, 1,024) on one atlas,
  CHAR_BASE_AlphaTest; lace B (dot and bars) picked by the user; LODs 274 / 121 / 76 triangles. Offline before the
  build: the band follows the neck skin with the face bones folded into Head_M (handbook, 2026-12-03 choker entry); in
  the game loops head B's throat stays inside the band except 1.0 mm at one back vertex in the cast, the bar stays
  2.5 mm or more off the skirts (`projects/pop-princess-choker/review/stage4-poses.json`). Export: the bar's 96 own
  crossings are its shells meeting by design. Installed (equal to the build, one Pop Princess entry at 1.0.0.28, 20
  entries) and synced (a second dry run: 96 files matching). Backup: `projects/pop-princess/toolkit-backup/20261203-201400`.
  **Seen in game 2026-12-03: passed on Body Type 1.** The user: "everything looks perfect and looks fine on each of our
  BT1 races" (the choker's fit and lace, the navel bar, the icon and the backpack).
- **1.0.0.29** (Version64 36028797018963997, SHA-256 `7fce53e4306bbc10...`): the Peekaboo Tee and Skirt takes the
  Peekaboo test's skirt A, its hem rising from z 0.88 in front to 0.96 at the back, and the briefs with the thong's back
  strip kept up the cleft (`PP_SkirtHike960`, `PP_BriefsHike`; `tools/export_pop_princess.py`, "clothes"); the Modest
  set stays level. Its meshes are test A's (13,056 triangles in the skirt; 12,441 / 8,095 / 5,907 at distance), on the
  same maps. The 1.0.0.28 GLB is kept in `reference/game/workbench/pre-hike/`. Installed (equal to the build, one Pop
  Princess entry at 1.0.0.29, 21 entries with `PopPrincessTest`) and synced: the dry run listed 28 files changed, the
  clothes GR2 and 27 LSF files whose content converts to the same LSX (checked on two unchanged items' files); a second
  dry run: 96 files matching. Backup: `projects/pop-princess/toolkit-backup/20261203-210411`. Seen in game as test A
  (above); the item itself not yet. Not committed.
- **1.0.0.30** (Version64 36028797018963998, SHA-256 `1ef034de61b15374...`): only the publish logo changed. The new
  cover shows all four worn items in a 2 x 2 grid, with "(also as the Modest Tee and Skirt)" under the Peekaboo panel,
  and a new hero painting with the 0.96 hem, the choker and the navel bar (`projects/pop-princess/thumbnail-brief.md`).
  The labels' line spacing was opened from -8 to 0 px after the user saw "Leg" touch "Janes" (`clear_spacing` in
  `tools/compose_thumbnail.py`); rebuilt under the same version, never installed before that. The staged
  `mod_publish_logo.png` matches the cover pixel for pixel. The turnaround sheet was redone to match. Installed (equal
  to the build, one Pop Princess entry at 1.0.0.30) and synced: logo, Toolkit thumbnail and the 27 LSF files that
  differ bytewise on every build; a second dry run: 96 files matching. Backup:
  `projects/pop-princess/toolkit-backup/20261203-220814`.
- **Publish Local 1.0.0.31**, by the user: audited with `tools/audit_publish_local.py pop-princess`, passed (94 files
  identical; only ours has the top-level `.loca`; `GUI/metadata.lsf` and `meta.lsx` differ as allowed; the logo is in).
  Version64 36028797018963999, MD5 `68bf8fcec3ca8f25cdc5791a761751d0`, PublishHandle 0. Profile entry raised to both,
  BG3 and the Toolkit closed: only those two lines changed, 221 lines and 26 entries before and after, CRLF kept.
  Backup: `projects/pop-princess/dist/deployment-backups/20261203-221108-raise-1.0.0.31/`. Next build > 1.0.0.31.

## Dragon Officer Outfit on Body Type 3, 1.0.0.18 (and Outfit Pack 1.0.0.18), seen in game 2026-12-03: passed

Both items refitted from Body Type 1 through the body map (`tools/refit_dragon_officer.py HUM_FS`; method in
docs/developer-handbook.md, 2026-12-03 "Body Type 3 for a garment with hardware and skin pieces"). Skin pieces cut again
from HUM_FS, with a TIF_FS skin twin for Karlach; elves and half-elves on the HUM_FS skin. Offline: no crossings between
pieces at rest; the dress crosses itself in 495 face pairs (Larian's doublet: 485 on Body Type 1); the walk showed the
thigh through the skirt's front panel in 12 of 20 frames (`projects/dragon-officer/review/skirt-loops-hum_fs.json`);
the toe sinks deeper in run and sneak (bigger foot). Seen in game by the user on Karlach, a Body Type 3 human, a
half-elf and an elf: "Looks good to me. I can't find anything incorrect."
Publish Local 1.0.0.20 (1.0.0.19's content) audited 2026-12-03 (`tools/audit_publish_local.py dragon-officer`): only
the three expected differences, logo identical, MD5 3b09907217a6d95087c50b9e714be7bf; profile raised (backup with a copy
of the pak in `projects/dragon-officer/dist/deployment-backups/20261203-161900-raise-1.0.0.20/`). Not live.
Cover redone without the Kit Bag (two panels; the user, 2026-12-03); Publish Local 1.0.0.22 (1.0.0.21's content) audited:
only the three expected differences, logo identical, MD5 1eb75c9e4f1951e5a17bbf2062bf52be; profile raised (backup
`projects/dragon-officer/dist/deployment-backups/20261203-163818-raise-1.0.0.22/`). Not live.
Published by the user from the Toolkit 2026-12-04 as 1.0.0.23 (mod.io 6572306, file 8567877, Windows approved, scan
clean). Uploaded pak audited: the three expected differences only, logo identical, MD5 1eb75c9e4f1951e5a17bbf2062bf52be,
PublishHandle 6572306; backed up in `projects/dragon-officer/dist/deployment-backups/*-published-1.0.0.23/`. The page
was public when first read; its description matches `modio-description.html` word for word and its logo is the
two-panel cover pixel for pixel.
Tags, 2026-12-04 (the user: "correct the tags and make sure all my outfit mods tags are consistent"): Dragon Officer
gained Equipment and For Fun, Derethee For Fun, Y2K Other; Hello Owlie lost Other Customisation. All seven live
outfit pages re-read after: Equipment, For Fun, their body types, Drow, Elf, Human, Half-Elf, Tiefling, Other, English.

## Pop Princess Marvelous Designer warmers 1.0.0.8, seen in game 2026-12-03: passed on Body Type 1

The rolled warmer replaced by the MD drape the user picked (C: low-gauge knit, 15 mm collision thickness, lower piece
2.8x), brought in by tools/pop_princess_md_warmer.py and tools/pop_princess_md_warmer_maps.py (method and gates:
docs/developer-handbook.md, 2026-12-03 "Bunching a tube in Marvelous Designer"). Offline pose check against the rolled
warmer: no buckle or rest crossings; self-crossings in run 1 / sneak 9 / walk 2 frames (rolled 1 / 7 / 0); the left
warmer brushes the right shoe in one run and three sneak frames (up to 5.4 mm). 89,824 triangles close up; 25,358 /
16,783 / 12,176 at distance. The user: "They look absoltuely perfect. Don't change a thing."

## Pop Princess Mary Janes 1.0.0.7, seen in game 2026-12-03: passed on Body Type 1

The high-tops were replaced by the Sock Hop Mary Janes (black patent, white socks without the ruffle) with the leg
warmers refit over them (tools/create_pop_princess_warmers.py --shoe=maryjane; weights tools/skin_pop_princess_maryjanes.py;
UVs tools/pop_princess_warmer_uv_copy.py). One item, two material sets (layer_suffix _Warmer, skin_suffix _Skin with the
TIF_F twin). Offline pose check before the build, against the high-tops: run 0 crossing frames (was 1), sneak 1 (was 19);
the sit_ground knee slivers come from Sock Hop's leg piece. 76,584 triangles close up; 18,019 / 11,588 / 8,910 at
distance. The user: "yes that looks much better with the pumps". Not yet seen: other races in the bundle by name.

## Pop Princess rough test 1.0.0.5, seen in game 2026-12-02: 3 mm thick (B) picked; the skirt test is done

From the user's run screenshots of 1.0.0.3 (below) and the question "can the skirt material be made thicker? Could part
of the problem we're experiencing is making it paper thin?":
- **Reproduced in the run** [rendered, the HUM_F run at 30 fps]: both circled places are the skirt crossing itself, not
  the thong (0 of 43 frames with the thong outside the skirt). Her right front at 0.17-0.83 s: the lower front, on the
  thigh's weights, rides up over the held part as the hip flexes about 80 degrees (the hip joint at z 1.015); on 1.0.0.3's
  weights the skin also came through just above it, on 1.0.0.4's it does not. The back centre near the hem (0.07 s, 1.03
  s): the left and right legs' pleats cross where they meet.
- **Weights alone don't remove either** [measured, `projects/pop-princess/review/fold-variants.json`, `-2.json`]: a longer
  turn into the legs (z 1.08 to the hem instead of 1.00-0.93) and a shared middle 4, 6 or 8 cm wide (instead of 2) moved
  the crossings without removing them, and the wider middles let the back of the thigh through (run 5-11 mm, sprint
  14-26, from 0 and 4). The skeleton has no helper bones at the hip (only Hip, Knee and the twist bones), so a front
  that lifts 80 degrees under a held waist folds.
- **What thickness changes** [rendered, `projects/pop-princess/review/skirt-test-5-thin-vs-thick.png`]: one sheet on the
  two-sided shader shows its own back wherever it folds (the slivers; Hello Owlie's shards, handbook 2026-11-30). Drawn
  one-sided with a 3 mm lining (`pl.thicken`: a smooth tube 3 mm inside the pleats' roots, the waist and hem closed and
  bevelled, each pleat's fold closed under its crease), a fold shows cloth and an edge; the hem reads as cloth from
  below. It doesn't stop the crossing: the front still folds with the knee up.
- **Built:** both items wear 1.0.0.4's skirt and weights. A (yellow) one sheet, two-sided (7,168 triangles); B (blue) 3 mm
  thick, `CHAR_BASE_AlphaTest`, the briefs kept two-sided (`two_sided_suffix: "_Body"`; 12,992 triangles in the skirt).
  Garment check: 0 fails on both; at rest 0 crossings in B. Read back from the build: B's materials one-sided and
  two-sided, Version64 1.0.0.5.
- **Installed 2026-12-02** with BG3 closed: the installed pak matches the build (SHA-256 752b9442d728cd75...), the mod list
  has `PopPrincessTest` 1.0.0.5. Not committed.
- How to read it [mine]: if B's back centre shows no slivers and its hem reads as cloth, the real skirt is thick and
  one-sided; if B shows holes or dark edges where A shows slivers, the lining needs work. The front fold with the knee
  up is in both: tell me whether it reads as cloth lifting or as a fault.
- **The user, in game (2026-12-02): B picked.** "both skirts look great, but the thicker version looks the best. I can
  see no clipping on a pure elf (elf and drow). I still see that right-side hip/leg join crease on a half-elf and human
  but what's odd is when I recorded it the recording doesn't show it. So you know what let's move on. I think this is
  good enough. so the thicker blue skirt one is my selection." So the real skirt is 3 mm thick and one-sided, on these
  weights; the crease at the front of her right hip on humans and half-elves (who run with the human loops, which swing
  the hip further than the elves') is accepted.

## Pop Princess rough test 1.0.0.3, seen in game 2026-12-02: yellow (pleats follow the legs) picked; skin through at the waist and the cleft; the hidden thighs show

1.0.0.2's B shape and hold on both items, no cloth, the user's two fixes ("let's see 1 and 2 in a test skirts. And I
agree just remove the underwear straps. if they can't be seen then who cares"):
- The thong cut below z 1.03 (`TRIM`): 102 of 248 vertices left, z 0.947-1.017; the strings under the skirt are gone.
- More leg hidden: `Thighs` drawn back from whole faces below z 0.9125, the lowest the faces allow without a hidden face
  reaching under the hem (they span 2-3 cm), then the skin piece's front sliced flat at z 0.884, 4 mm above the hem; the
  seat behind the hip joints still drawn. Before: drawn up to about 0.92.
- **A, yellow:** toward the hem each pleat follows its thigh (`pl.weights_pleats`: from z 1.00 down to 0.93 the
  weights turn into the leg bones' own, the same across each pleat's face, the middle shared within 2 cm): 100% on the
  legs at the hem. **B, blue:** 1.0.0.2's B weights (90% on the legs at the hem).
- Posed in the game's loops [measured, `projects/pop-princess/review/skirt-test-3.json`]: the skirt where it lies inside
  the drawn body, judged against the whole body (an earlier version of this check, judging against the drawn faces
  only, read 87 mm at rest: the faces at the seat's cut edge face sideways). Rest, idle and walk: 0-1 mm on both. Run:
  A 4 mm (10 of 43 frames, 2 points), B 8 mm (12 frames, 5 points); the elves' run A 4, B 15 mm (24 points). Sprint A
  43, B 34 mm; sneak walk A 49, B 41; crouch A 19, B 10. So A helps in the run, which the user reported, and is a
  little worse in the sprint and the sneak.
- **Installed 2026-12-02** with BG3 closed: the installed pak matches the build (SHA-256 dc583160fe84bb82...), the mod
  list has `PopPrincessTest` 1.0.0.3; no cloth in either visual, `Thighs` masked. Not committed.
- How to read it [mine]: the strings should be gone in both. If A's legs stay inside while running and the pleats read
  well as they part, A's weights go into the real skirt; if A's pleats look torn apart at the front, B, with the lower
  cut, is the base, and the sprint and the sneak are what is left.
- **The user, in game (2026-12-02):** "Yellow is the best. but there is skin clipping around the waist area and butt
  crack area. Let me know if you need screenshots. also you can clearly see the missing upper legs so that's not going to
  work". So the thighs hidden to 4 mm above the hem show as holes (1.0.0.2's line, about 0.92-0.93, was not reported);
  hiding the leg to the hem is out. My loops measured the skirt inside the drawn body at 0-1 mm at rest, idle and walk,
  so the waist and cleft clipping is not yet reproduced.
- Then measured by zone [measured, `projects/pop-princess/review/skirt-test-measure-*.json`, yellow's weights]: the skin
  through the waist 4 mm in the run, 7-10 in the sprint and the crouch; the seat 23 mm in the sneak walk. Hiding the leg
  made little difference: the run read 4 mm hidden to 0.884 or to 0.93, 8 mm with nothing hidden. With the held part on
  the body's own weights (smoothed 8 mm, middle shared within 3 cm, instead of 35 mm and 5 cm) and nothing hidden: walk
  0 mm, run 1 mm (elves 3), the waist 0 in both; still the seat 32 mm in the sneak walk and the front of the thigh 44 mm
  in the sprint. 4 mm smoothing was no better. Built as 1.0.0.4 (yellow only, no `Thighs` mask, no skin piece; pak
  30f3de8f524627f8...), install held for the user's screenshots of 1.0.0.3.
- **The user's screenshots of 1.0.0.3 yellow, running (2026-12-02), red circles:** from behind, white slivers at the
  back centre of the seat; from the front, a dark notch at the front of her right hip with that knee up. With them: "can
  the skirt material be made thicker? Could part of the problem we're experiencing is making it paper thin?"

## Pop Princess rough test 1.0.0.2, seen in game 2026-12-02: B's shape and hold picked; the thong's string and the legs come through

Stand-ins, not art (`tools/create_pop_princess_test.py`, bundle `projects/pop-princess-test`, module `PopPrincessTest`;
test C dropped): a pleated mini from the user's photo, white plain, hem at z 0.88 (8 cm below the crotch, the user's pick),
32 knife pleats 1.2 cm deep at the hem, 2 mm at the waistband [mine]. Waistband 2 mm off the skin. Each item hides
`Thighs` and draws back a skin piece on the wearer's skin: below the cut, the seat behind the hip joints, so only the
front and sides under the skirt are hidden. The elves' thong in white under each.
- **A, yellow, the hem moves:** the cloth the user picked in 1.0.0.1 (spring 100, damping force 500, stiffness frequency
  100, linear stiffness 5, no wind; read back from the built visuals). Drawn on the body's colliders, held down to z
  1.03 in front and 1.05 behind (1.015-1.054 round), 16 cm of free cloth. Roots 42.0 x 31.0 cm at the hem. Skin piece
  cut at 0.95. The Sock Hop dress's arm and hand colliders.
- **B, blue, held to the body:** no cloth; the skin's weights smoothed 35 mm, the middle shared between the legs within
  5 cm (the Dragon Officer skirt's rule). Roots 39.7 x 27.0 cm at the hem. Skin piece cut at 0.93.
- Posed in the game's loops, counting only the body still drawn [measured, `projects/pop-princess/review/skirt-test-2.json`;
  rigid drive shape]: idle hands 0 mm inside both (1.0.0.1's bell: 59); walk 35 (A) and 22 (B), the bell 111; drawn body
  through the held part in the walk 0 and 1 mm; the run 41 and 40 mm; the sneak walk 99 and 109 mm. The sprint and the
  crouch read 36-42 cm for both, as every skirt did (the thigh leaving the hem counts). The bare seat from behind at 40
  degrees down: at most 1% (A) and 10% (B, sprint).
- **Installed 2026-12-02** with BG3 closed: the installed pak matches the build (SHA-256 a4ff35b10ccc5237...), the mod
  list has `PopPrincessTest` 1.0.0.2. Not committed.
- How to read it [mine]: if A's hem looks right and moves well, the skirt is simulated below the hips and stands as far
  off as the colliders make it. If A stands too far out and B looks right, it ships held, like the Dragon Officer's, and
  the pleats' movement is drawn, not simulated. Watch the waistband (no gap now), the front over the thighs in the run
  and the sneak, the seat in the sprint, and whether the pleats read as pleats.
- **The user, in game (2026-12-02), with a screenshot from behind (B, standing):** "test B is perfect in shape and how it
  holds to the body. However you can see the underwear (I suspect this is the underwear straps) clipping through. ANd of
  course when the character runs their legs are clipping through. We need to figure out a way to prevent this without
  adding things that push the skirt away because the way it hugs the body is exactly what I want."
- The string, measured [`tools/create_pop_princess_test.py` shapes]: the elves' thong's string stands 3.4-4.6 mm off the
  skin behind the hips (z 1.11-1.13), and B's skirt 2 mm, so 22 of its points are outside the skirt already at rest, up
  to 4.2 mm, at z 1.08-1.127 behind: the white marks in the screenshot. Not a motion fault.

## Pop Princess rough test 1.0.0.1, seen in game 2026-12-02: yellow's cloth picked, the bell too puffy

Stand-ins, not art (`tools/create_pop_princess_test.py`, bundle `projects/pop-princess-test`, module `PopPrincessTest`):
how the short ruffle skirt should move, and whether it hides the briefs. Three body items, each the same plain bell (the
approved pack's outline, `tools/pop_princess_lib.py`; 84 columns, simulated as drawn, held down to where it clears the
body's colliders: z 1.075 in front, 1.080 behind, up to 1.131 at the sides; hem 0.85) over the elves' own thong in
white, with white dots to show the motion. The cloth set three ways, read back from the built visuals:
- **A, yellow:** the Sock Hop dress's shipped cloth (spring 100, damping force 500, damping .10, stiffness frequency 100,
  linear stiffness 5), no wind.
- **B, blue:** A with the area's wind (`AtmosphericWindEnabled` True).
- **C, green:** the Mulhorandi skirt's light cloth with wind (spring 25, damping force 0, damping .02, stiffness frequency
  200, linear stiffness 1).
Colliders: the Sock Hop dress's (its arms and hands). Masks: `Underwear_Panties`, `Underwear_Panties_Tail`,
`Private_Parts`, `ModestyLeaf` (no top in the test, so the character's own stays). Delivered straight into
`TUT_Chest_Potions`.

- **Installed 2026-12-02** with BG3 closed: the installed pak matches the build (SHA-256 e2f6b092eb02376e...), the mod
  list has `PopPrincessTest` (UUID 27365d72-...) enabled. Not committed.
- How to read it [mine]: A against B is whether the wind adds life without lifting the hem off the briefs; C is whether
  a floatier cloth reads more like chiffon, or flaps and lets the legs through. In all three: the idle hands against the
  skirt's sides (the block-out put them 60 mm inside on humans, against 144 on the Sock Hop skirt that passed), the run's
  and sprint's thigh at the front, and the briefs at the normal camera (the block-out kept them covered from 40 degrees
  above in every loop; level from behind, 21-46% of the bare seat in the sprint).
- **The user, in game (2026-12-02):** "Definitely yellow as this material shoudln't be affected by wind although its good
  to note that the wind effect does in fact work. Also I feel like this is too puffed out from the body. there's a
  noticeable gap in the waistband area with the skin. I feel like this should fall naturally from the waistline down onto
  the upper legs but the skirt itself is of a thicker material." Then a photo of a snug, low-rise pleated mini
  (`projects/pop-princess/reference/source/skirt-fit.png`): "This might be a better representation of what I'm going
  for", and "recommending sock hop dress was probably a mistake. I would not model it after it."
- Measured afterwards [measured, `tools/pop_princess_lib.py` `drape_table`]: the bell stood 0.2-2.2 cm off the skin at the
  waistband's top (z 1.155) and 3.5 cm at z 1.12 behind the hip, and about 10 cm off the hips at their widest (side radius
  28.8 cm at z 0.95 against the skin's 18.4). A cloth hung from the waistband onto the hips and thighs stands 0.3 cm off
  the skin at the band and 1 cm off the thigh's side at the hem; the body's cloth colliders stand 1.2-2.3 cm outside that
  below the hip, and up to 4.7 cm in front and 8 cm behind at the waist (the Spine1 ball). So a simulated hem cannot rest
  as close as the photo shows; a skinned skirt can.
- Not passed: the shape. The cloth's settings (yellow, no wind) are the user's pick for this material.

## Hello Owlie Outfit 1.0.0.21, passed in game 2026-11-30

The user: "Everything looks good. I have viewed it on half-elves, elves, drow, humans, and tieflings." (Body Type 1.)
What 1.0.0.21 is, after the rounds recorded in `docs/developer-handbook.md` (2026-11-30 entries):

- Items: "Hello Owlie Top and Shorts" (camp body), "Hello Owlie Top, Shorts and Jacket" (camp body; the top's pieces
  and the jacket in one item, the jacket on its own maps through `layer_suffix`), and the boots (camp shoes). No
  Underwear-slot jacket.
- Jacket: Larian's `HUM_F_CLT_Jacket_C` cut at the hem, her right half mirrored onto her left, lifted over the crop
  top's bust, no padding, ribbed cuffs and hem band, Larian's weights; one-sided shader (the top two-sided); the arms
  hidden under the sleeves (`upperarm`, `lowerarm`); zip painted along the front edges and the lapels' lower edges;
  white heart band round the torso to 139.5 cm; owl patch on the back. No collar stitching (tried in 1.0.0.19, dropped).
- Shorts: the two front openings are heart cut-outs with the pink backing.
- Boots: cuff fur and pom-poms in their own mesh, kept whole at every distance.
- Not checked or still open: other body types; icons, bag icon, thumbnail, listing, Toolkit; the boots' far level's
  texture slide on the Body mesh (669 mm at the 99th percentile); the jacket atlas's 213 overlapping cells; the top's
  maps packed twice (pak 108 MB); the jacket's GLB is an edited Larian mesh (out of Git; Larian's terms unchecked).

## Hello Owlie jacket built on Larian's coat, 1.0.0.8, installed 2026-11-30

Not yet seen in game. The jacket was started over on Larian's `HUM_F_CLT_Jacket_C` (the user's pick, from FearTaylor's
Camp Clothes' "Ramona Flintsplitter"): `tools/create_hello_owlie_jacket_base.py`. The user on the clay at rest and in
the game's idle and sprint: "the clay models above look fantastic"; on the first textures: the white heart panel
lowered to wrap the torso (done, shown; then "Yes, build it").

- Mesh: 11,796 triangles close up (jacket 5,464, mascot patch, zip), distance versions 7,188 / 6,207 / 5,398. Larian's
  weights kept; new cuffs and hem band take theirs from the coat. Two-sided shader (`CHAR_BASE_AlphaTest_2S`).
- At rest: 0 crossings within the item and with the crop top; check_garment 0 fails, 3 warnings (edge length; 20
  vertices more than 1.5 mm inside the body, at the armpits; 1,420 faces facing the body: the lining).
- In the game's loops, own / top / skin triangle crossings (`tools/check_hello_owlie_jacket_anims.py`, jacket mesh
  only): idle 339 / 247 / 604, sprint 385 / 148 / 649. The first generated jacket in the idle: 2,347 / 521 / 963; the
  Marvelous Designer one: 3,360 / 1,464 / 2,239. Sheets and counts: `projects/hello-owlie-jacket/review/base/`.
- 1.0.0.8 in game, 2026-11-30 (the user's screenshot, a drow, character sheet): "That looks so much better." Faults:
  the zip's teeth "hanging off into space", and the zip should reach the end of the collar. 1.0.0.9 (installed
  2026-11-30, not yet seen): one zip weighted per station, up the front edge and out along the lapel's lower edge to
  its tip, as the user marked in red; 0 crossings at rest, check_garment 0 fails. Close-up:
  `projects/hello-owlie-jacket/review/base/zip.png`.
- 1.0.0.9 in game, 2026-11-30: "The zipper tape is huge. You might want to make it 1/4 the size"; "the zipper pull
  is hanging off into space". 1.0.0.10 (installed 2026-11-30, not yet seen): tape 2.9 mm wide (was 11.5), the pull a
  slider and tab on the tape above the hem band; 0 crossings at rest, check_garment 0 fails.
- 1.0.0.10 in game, 2026-11-30: the separate zip "isn't working. it's not following the coat edge correctly and
  there are gaps and open space"; the user asked to paint it on. 1.0.0.11 (installed 2026-11-30, not yet seen): no zip
  object; teeth and tape painted in the jacket's maps along the front edges and the lapels' lower edges
  (`projects/hello-owlie-jacket/review/base/zip-painted.png`); check_garment 0 fails, 0 crossings at rest.
- UVs: gate clean, 292 islands (the unwrap folded and fell back to projection). Watch for shading seams in game.
- To check in game: the shape with arms down and moving, the cuffs at the wrists, the zip and the lapels over the
  bust, the white band's top edge under the arms, seams in the shading, the inside seen at the open front.
- `projects/hello-owlie-jacket/art/mesh/HUM_F.glb` is an edited Larian mesh: it must not go into Git (AGENTS.md), and
  Larian's terms for shipping one are not yet checked. Both are open before any commit or release.

## Hello Owlie jacket from Marvelous Designer, 1.0.0.7, installed 2026-11-30

Failed in game, 2026-11-30. The user: "no that's a complete total mess. The non-MD version was better than
this." Then: "Its very crumpled, which is fine if it looked natural, but it's very distorted. Theres even an opening
in the right arm showing the skin. the collar is a crumpled mess too." No screenshot. Likely causes, not checked:
the sleeves are unlined on a one-sided shader, so wherever a sleeve fold turns its inside to the camera it is culled
and the skin shows; and the drape's many wrinkles, made in the A pose, bend out of shape when skinned to arms-down. The jacket is the MD drape n2 (`Documents\MarvelousDesigner-HelloOwlie\ho-jacket-md-07-finish-n2.zprj`),
made a game piece by `tools/create_hello_owlie_jacket_md.py` on `mdlib.py`: welded, lined 5 mm inward (sleeves
unlined, 107 lining vertices laid flat on the outside), lifted 2.5 mm clear of the crop top. No collar fur (the user's
call). One-sided shader `CHAR_BASE_AlphaTest`, so the flat lining is culled with the back faces.

- Export: 44,506 triangles, 26,419 vertices, 0 crossings at rest within the item; garment check 0 fails. Its warnings
  are the lining facing the body (by design), 124 vertices more than 1.5 mm inside the body (the armpit crest
  below), and 5,144 unused sleeve-lining vertices, which the GLB drops.
- Residue named before the test: the body's armpit crest pokes through about 280 sleeve triangle pairs at rest
  (MD collides cloth vertices only). The synthetic poses give 690 crossings with the arms forward and 20 with the arms
  raised; walk, stride, sit and the pelvis poses give 0. The distance-version check counts 130 skin crossings at
  rest and about 1,400-1,500 in its walk and sprint frames. There is no v1 figure to compare.
- Weights are the body's at the nearest skin, smoothed over 50 mm (`skin_hello_owlie.py`, `JK_SIGMA`).
- Distance versions: 25,664 / 16,945 / 13,220 triangles from 6 / 12 / 25 m.
- Textures: sleeve, cuff and band come from the MD pattern pieces; the turned collar shows its lining.
  Renders: `projects/hello-owlie-jacket/review/md-tex/`.
- To check in game: how it hangs at idle and in motion, the collar, the sleeves and armpit, layering over the
  crop top, the dyes.

## Aerobics Instructor Outfit on mod.io, 1.0.0.29, published 2026-11-29

The user: "I have published it live". The update: the Terry Headband and Terry Wristbands, the badge on the belt's
back keeper, no rarity, the pink bag frame and shorter tooltips (`projects/aerobics/publishing/modio-listing.md`,
"Update 1.0.0.29").

- **The Toolkit's `meta.lsx`:** Version64 1.0.0.29 (36028797018963997) and `PublishHandle` 6549683, the mod.io ID,
  unchanged. The Mods-folder pak (13:29:59, 24,931,609 bytes, sha256 `4a064807…`) carries the same `meta.lsx`, byte for
  byte.
- **Audit:** its 92 files are byte-identical to Publish Local 1.0.0.28's apart from `meta.lsx`; against the 1.0.0.27
  build the differences are the expected three (no top-level `.loca`, a re-saved `GUI/metadata.lsf`, `meta.lsx`). So
  the upload is the content the user passed in game. This is the local copy the Toolkit wrote; the file mod.io serves
  wasn't downloaded.
- **Backup** of the published pak: `projects/aerobics/dist/deployment-backups/20261129-133845-modio-1.0.0.29/`.
- **Profile:** raised in place to 1.0.0.29 once the user had closed the Toolkit ("the toolkit is closed"); MD5 and
  handle as 1.0.0.28's, so only Version64 changed; 29 entries before and after, the others unchanged. The profile
  before it is in the same backup folder.
- **The page** (description, changelog, live file): the user's; not read from mod.io.

## Aerobics Instructor Outfit in game, 1.0.0.26 and 1.0.0.27, installed 2026-11-29

Not on mod.io; the update waits for the user's word (`projects/aerobics/publishing/modio-listing.md`, "Next update").

- **1.0.0.26:** the Terry Headband and Terry Wristbands as items of their own, in the bag beside the set (plan §26).
  The user: "It looks correct". The headband alone was a one-bone mesh, which Divine refuses; one hidden vertex
  carries 2/255 of `Neck_M` (`tools/export_aerobics.py`, `SECOND_BONE`).
- **1.0.0.27:** the belt's back keeper widened to 60 mm, with the maker's badge pressed in (finish A, letters 0.40
  darker so they show at 0.79 of the face as built), and the user's icons for the two new items (plan §27). Installed
  pak sha256 `790a5e55…`, profile 1.0.0.27. The user, after the install: "That all looks great".
- **Publish Local 1.0.0.26, 13:21 (stale, don't test or publish it):** the user ran it before 1.0.0.27 was synced to
  the Toolkit, so it packed the workspace's 2026-11-25 content: no Terry items, no badge (19,277,886 bytes, the
  1.0.0.25 pak's size; `meta.lsx` Version64 36028797018963994, `PublishHandle` 6549683 kept). It replaced the
  installed 1.0.0.27 test pak. The profile entry still reads 1.0.0.27 from the deploy; left as it is until the next
  Publish Local.
- **Toolkit sync of 1.0.0.27, 13:22**, BG3 and the Toolkit closed: all 92 files match the build (backup
  `projects/aerobics/toolkit-backup/20261129-132234`). The next Publish Local writes 1.0.0.28 from it.
- **Publish Local 1.0.0.28, 13:27** (the user: "I have published local again"): 24,931,609 bytes; `meta.lsx`
  Version64 36028797018963996, MD5 `530c4aa0…`, `PublishHandle` 6549683, three `Script` entries, `FileSize` the stale
  pak's. Audit: 89 of the 1.0.0.27 build's 92 files are byte-identical (meshes, textures, icons, the logo); the
  differences are the expected three: no top-level `.loca`, a re-saved `GUI/metadata.lsf`, `meta.lsx` (name, author,
  description and UUID unchanged, attributes reordered). The tooltips include the Terry Headband, the Terry Wristbands
  and the bag's text naming them. So 1.0.0.28 is the 1.0.0.27 content the user passed in game.
- **Profile** raised in place to 1.0.0.28 with the MD5 and the handle, BG3 and the Toolkit closed; only those three
  lines changed, 29 entries before and after. Backup:
  `projects/aerobics/dist/deployment-backups/20261129-132809-publish-local-1.0.0.28/`.
- **Still open:** whether a bag taken before the update gains the two new items (listing review question 8).

## Sock Hop Outfit on mod.io, 1.0.0.36, published 2026-11-27

The user: "okay I have published live."

- **The Toolkit's `meta.lsx`:** Version64 1.0.0.36 (36028797018964004) and `PublishHandle` 6558386, the mod.io ID. The
  Mods-folder pak (19:46:48, 30,801,204 bytes, MD5 `f91d64468fa3609a…`) carries the same `meta.lsx`, byte for byte.
- **Audit:** 42 of the 1.0.0.34 build's 45 files are byte-identical, the tiefling visuals and the Shadowheart thumbnail
  among them. The rest is the expected three: no top-level `.loca`, a re-saved `GUI/metadata.lsf` and `meta.lsx`. All 44
  files of the pak are byte-identical to the Toolkit workspace. So the upload is the content of Publish Local 1.0.0.35,
  which the user looked at in game (elf, half-elf, tiefling), with the publish's `meta.lsx`. This is the local copy the
  Toolkit wrote; the file mod.io serves wasn't downloaded.
- **Backup** of the published pak: `projects/sock-hop/dist/deployment-backups/20261127-195124-modio-1.0.0.36/`.
- **Profile:** once the Toolkit was closed, the Sock Hop entry's Version64 and PublishHandle were raised to 1.0.0.36 and
  6558386 (the MD5 is 1.0.0.35's); the other 20 entries are unchanged. The profile's backup is in the same folder.
- **The page** (text, tags, visibility): the user's; not read from mod.io.

## Y2K Street Outfit on mod.io, 1.0.0.23, published 2026-11-25

The user: "I have published it live".

- **The Toolkit's `meta.lsx`:** Version64 1.0.0.23 (36028797018963991) and `PublishHandle` 6552733, the mod.io ID. The
  Mods-folder pak (11:21:50, 52,407,942 bytes, MD5 `54cebdc7…`) carries the same `meta.lsx`, byte for byte.
- **Audit:** 61 of the 1.0.0.21 build's 64 files are byte-identical, the thumbnail among them. The rest is the expected
  three: no top-level `.loca`, a re-saved `GUI/metadata.lsf` (same content, only LSLib's own marker differs) and
  `meta.lsx`. All 63 files of the pak are byte-identical to the Toolkit workspace. So the upload is the 1.0.0.22 content
  the user looked at on five races, with the publish's `meta.lsx`. This is the local copy the Toolkit wrote; the file
  mod.io serves wasn't downloaded.
- **Profile:** with BG3 and the Toolkit closed, the Y2K entry's Version64 and PublishHandle were raised to 1.0.0.23 and
  6552733 (the MD5 is the same as 1.0.0.22's); the other 40 entries are unchanged.
- **Backup** of the published pak and the profile: `projects/y2k/dist/deployment-backups/20261125-112847-modio-1.0.0.23/`.
- **The page** (text, tags, visibility): the user's; not read from mod.io.

## Aerobics Instructor Outfit on mod.io, 1.0.0.23, published 2026-11-23

The user: "Published and the Toolkit is closed".

- **The Toolkit's `meta.lsx`:** Version64 1.0.0.23 (36028797018963991) and `PublishHandle` 6549683, the mod.io ID. The
  Mods-folder pak, dated 18:43, carries the same `meta.lsx`, byte for byte.
- **Audit:** 58 of the build's 61 files are byte-identical, as on Publish Local 1.0.0.22. The differences are the
  expected three: no top-level `.loca`, a re-saved `GUI/metadata.lsf`, and `meta.lsx`. The bands' template maps
  Tiefling Female to the bands. So the upload is the 1.0.0.22 content tested in game, with the publish's
  `meta.lsx`. This is the local copy the Toolkit wrote; the file mod.io serves wasn't downloaded.
- **Profile:** the entry was raised in place to 1.0.0.23, with the handle and the meta's MD5. BG3 and the Toolkit
  were closed. The other 38 entries are unchanged and in order.
  - Between 18:29 and 18:47, `MoreHirelingsTieflings` left the profile; it had joined between 18:12 and 18:29.
    This tool didn't touch it; it was most likely the in-game Mod Manager during the tiefling test.
- **Backup** of the published pak and the profile, before a Publish Local replaces the pak:
  `projects/aerobics/dist/deployment-backups/20261123-184756-modio-1.0.0.23/`.
- **The page on mod.io** (steps 8–10): done by the user, 2026-11-23 ("The mod.io page is done"). Not read from
  mod.io here.

## Aerobics Instructor Outfit Toolkit identity, 1.0.0.19, synced 2026-11-23

The user created the Toolkit project `AerobicsInstructorOutfit` on 2026-11-23. The Toolkit named the module folder
`AerobicsInstructorOutfit_0349b8c4-e561-6a37-99c4-800ad3af9ee5` and gave it module UUID
`0349b8c4-e561-6a37-99c4-800ad3af9ee5` (project UUID `28916765-4e55-288d-10d2-49c31ebe3ebf`). The bundle adopted
both, as Derethee's did. The earlier UUID, `d85bb5d2-ab12-4513-8894-7ec36184e39e`, is retired; never reuse it.

- **Build 1.0.0.19:**
  - The pak is `AerobicsInstructorOutfit_0349b8c4-e561-6a37-99c4-800ad3af9ee5.pak`, with 61 files.
  - The resource banks are in `Content/[PAK]_AerobicsInstructorOutfit`, the folder the Toolkit created.
  - No generated file names the old folder or UUID, and 77 unit tests pass.
  - The old 1.0.0.18 pak was moved to `projects/aerobics/dist/retired/`.
- **Toolkit sync:**
  - The dry run listed 59 new files, `Projects/<Folder>/thumbnail.png` among them, plus the merged `meta.lsx`.
  - Applied with BG3 and the Toolkit closed. The Toolkit's original `meta.lsx` is in
    `projects/aerobics/toolkit-backup/20261123-180726/`.
  - A second dry run finds all 60 files matching. The workspace's `meta.lsx` has the name "Aerobics Instructor
    Outfit", the author, the summary as its description, and Version64 1.0.0.19. The Toolkit's PublishVersion and
    GustavX MD5 are kept.
- **Stats editor copy:** not written, as for Derethee.
- **Publish Local, 1.0.0.20 (the user, 2026-11-23):** it wrote
  `AerobicsInstructorOutfit_0349b8c4-e561-6a37-99c4-800ad3af9ee5.pak` (19,285,697 bytes) to the Mods folder.
  - **Listing:** 60 files, ours less the top-level `.loca`.
  - **Contents:** 58 files are byte-identical to ours, the logo among them (also identical to `art/modio`).
  - **`GUI/metadata.lsf`:** re-saved, with the same entries.
  - **`meta.lsx`:** Version64 1.0.0.20 (36028797018963988) and MD5 `69c67b8a8645dc39298b966f72dcbfb1`. It has the
    two `Script` entries (`1953f77d-…`, `0d6510f5-…`), the Toolkit's PublishVersion, PublishHandle 0, and no
    `TargetModes` node.
  - These are the differences Derethee's Publish Local showed.
- **Installed for testing** (2026-11-23, BG3 and the Toolkit closed). The backups are in
  `projects/aerobics/dist/deployment-backups/20261123-181220/`.
  - The old `AerobicsInstructorOutfit.pak` (1.0.0.18, `d85bb5d2`) and deploy's `.pak.pre-outfits` copy were moved
    there, not deleted.
  - In `modsettings.lsx`, the old entry was replaced in place: Aerobics Instructor Outfit `0349b8c4-…`, 1.0.0.20,
    with the pak's MD5. The other 38 entries are unchanged and in order (39 in total), and the file parses.
  - The Mods folder now holds one Aerobics pak, the Toolkit's.
  - Test saves holding the old module's items will show them missing.
- **In game on 1.0.0.20 (the user):** "the underwear headband/wristbands do not appear on tieflings. it reverts
  to reguar camp clothes".
  - **Cause:** the bands' parent, `Underwear_Humans_A`, lists Tiefling Female (`cf421f4e-…`) with her own vanilla
    underwear. The builder replaced only the Human Female entry, so tieflings kept the vanilla underwear.
  - **Why the other items worked:** the camp parents don't list tieflings, so they reach the HUM_F fit through
    `DefaultParent`.
  - **Not affected:** elves, half-elves and drow, which the underwear parent doesn't list.
- **Fix, 1.0.0.21:**
  - **The rule:** a race with no body of its own (tieflings, elves, half-elves: `SAME_BODY`) wears the fitted
    human body's visual wherever the parent lists it. The workflow's race-map section records it.
  - **Result:** the bands' template now gives Tiefling Female the bands' visual (`71c82e8e-…`). Tiefling Female
    Strong keeps the vanilla underwear, since Body Type 3 isn't fitted.
  - **Other projects:** the rule changes nothing in any other project, because no other parent lists these races
    for a fitted body. A new unit test covers it; 78 tests pass.
  - **The headband on tieflings:** it was fitted to tiefling heads A–F at stage 3 (plan §14).
  - **Synced** to the workspace with BG3 and the Toolkit closed. The backup is
    `projects/aerobics/toolkit-backup/20261123-182423/`, and a second dry run finds all 60 files matching.
- **Publish Local 1.0.0.22 (the user, 2026-11-23), audited:**
  - **Identical files:** 58 of the build's 61 files are byte-identical. The differences are the expected three:
    no top-level `.loca`, a re-saved `GUI/metadata.lsf`, and `meta.lsx`. The meta has Version64 1.0.0.22
    (36028797018963990), MD5 `905b4360da153b7254cfb5544d94e556`, the two `Script` entries, the Toolkit's
    PublishVersion and no TargetModes.
  - **The fix is in the pak:** the bands' template (`ff69a61b-…`) maps Tiefling Female to the bands' visual
    (`71c82e8e-…`).
  - **Profile:** the entry was raised in place to 1.0.0.22 with the meta's MD5. BG3 and the Toolkit were closed.
    The other entries are unchanged and in order (40 in total), and the file parses. The profile backup is in
    `projects/aerobics/dist/deployment-backups/20261123-182906/`.
- **In game on 1.0.0.22 (the user, 2026-11-23):** "The bands show on tieflings now". Then: "Ive examined
  human females, elves and half-elves and tieflings and they all look correct". Drow share the elves' equipment
  race, so the listing's tags name all five Body Type 1 races.
- **Published** as 1.0.0.23 (see "Aerobics Instructor Outfit on mod.io, 1.0.0.23").

## Aerobics Instructor Outfit in game, 1.0.0.11, deployed 2026-11-23

Two camp items on HUM_F, built from the outfit's own turnaround sheet (`projects/aerobics/review/stage1-plan.md`):
the leotard and belt (camp body, since 1.0.0.1), and the high-tops and leg warmers (camp shoes, new in 1.0.0.11).

- **Footwear:** seven pieces in one mesh, 56,336 triangles, one 2048 set, `CHAR_BASE_AlphaTest_2S`, masking `feet`
  and `shins`. The warmers' worsted rib is drawn on the mesh grid, not the UVs (plan §12.8).
- **Build and deploy:** the checks in plan §12.10; installed pak matches the build, one mod-list entry, 21 others kept.
- **In game (the user, 2026-11-23):** "I checked out the outfit in-game and I think it looks pretty darn good."
  It was the footwear's first build, with no fixes between export and the pass.
- **Not reported separately:** each dye channel, sitting and running, and the bodies reached through
  `DefaultParent` (elf, drow, half-elf and tiefling females wear the HUM_F fit; other bodies show the parent's
  vanilla look).
- **1.0.0.12, deployed 2026-11-23:** the belt in the uppers' white (`Leather_Primary`), the buckle frame and slider
  in the soles' off-white (`Leather_Secondary`), each leotard part keyed to the channel, default and BM tone of the
  footwear part it matches (plan §12.11). Asked to check the undyed colours and one dye on both items, the user:
  "everything looks great". So two items of one outfit dye consistently when their matching parts share a channel.
- **1.0.0.13, deployed 2026-11-23: an Underwear-slot item drawn with camp clothes.** The third item, "Headband and
  Wristbands", as crude test bands (plan §13.6): the new `underwear` preset (`ARM_Underwear`, root
  `Underwear_Humans_A` from SharedDev) with `keep_parent_visuals`, so HUM_F lists the bands' visual and then the
  vanilla underwear's. The user: "the bands show with the leotard on and underwear stays". So the Underwear slot
  draws over a camp body item, and a race entry with two visuals draws both. Some hairstyles clip the headband; the
  user accepts it ("it's not possible to be compatible with them all. this is an optional piece"). Helmets and
  gloves in adventure mode weren't reported.
- **1.0.0.14–1.0.0.16, deployed 2026-11-23: the real headband and wristbands.** Rigid to `Head_M` and skinned
  from the forearm (plan §14–§18).
  - 1.0.0.14 wore the leg warmers' rib-knit maps almost exactly (roughness 0.765, 11° NM tilt), and the bands read
    "like rubber" where the warmers read as knit. So the same maps can read as knit on rolled, uneven geometry and
    as rubber on an even 5 mm band.
  - 1.0.0.15 swapped in Poly Haven's `terry_cloth` scan (matte 0.85, 14° tilt; plan §20): "The bands look better.
    Still kind of rubber-like but probably 'good enough'".
  - It also showed the vanilla underwear with the bands, and a line on the leg. 1.0.0.16 dropped
    `keep_parent_visuals`, so Body Type 1 draws only the bands (plan §21). The user: "The line is gone and the
    bands look good". So the leg line came from the vanilla underwear's visual (`HUM_F_CLT_Humans_Underwear_A`),
    and an Underwear-slot accessory can draw alone; wearing it alone leaves the body bare.
- **1.0.0.17, deployed 2026-11-23: the icons.** Each item has its own icon from `art/icon`, and the bag has the gym
  bag from `art/container-icon` (the second cell of the leotard's 128 × 64 sheet; plan §22). The user: "everything
  checks out fine in-game". Controller icons weren't reported separately.
- **1.0.0.18, deployed 2026-11-23: the text** (plan §23). The bundle, leotard, bands and bag descriptions were
  rewritten under their existing handles. The user: "The text looks right in game".

## Neon campwear discarded, 2026-11-22

The user wasn't happy with the Neon leotard and asked for it to be discarded
completely. `projects/neon-leotard`, `neon-leggings` and `neon-campwear` were
deleted, along with the four Neon scripts in `tools/` (`create_`,
`finalize_neon_sources`, `check_`, `texture_neon_campwear.py`) and the
workbench scene. Their build outputs, `.blend1` backups and the uninstalled
pak backups weren't in Git and are gone. The tracked files can be recovered
from commit 8aba284. Neon wasn't installed in the game or the Toolkit at the time.
The reference images in `leotard.zip` (repo root) were kept for a possible
redo. On the same day the user said that `leotard.zip` is the old experiment and
must not be used: the new aerobics outfit works from its own turnaround sheet
(`projects/aerobics/review/stage1-plan.md`). The records below are kept as history. Their lessons are already in
[the art workflow](outfit-art-workflow.md).

## Neon campwear prototype, 2026-10-11

Original HUM_F leotard and leggings/sneakers meshes, UVs, transferred weights,
neutral texture sets and dye defaults are authored. Both item paks build and have
verified contents. Source Blender scenes exclude the vanilla body; previews and
the local workbench use it only as an ignored fitting reference. The expanded
unit suite passes 21 tests; the integration smoke check verifies dye presets,
exact body-mask strings, and AG-packed BC3 normal compression.

Synthetic pose results and remaining intersections are recorded in
`projects/neon-leotard/review/validation.json` and the project's README. The generic
"synthetic skin only" limitation above is now supplemented with actual HUM_F
weights and pose checks for these two originals. Runtime dye response, body
hiding and real BG3 animations have not been tested, and no paks were deployed.

## Neon campwear container and deployment, 2026-10-11

- Both mods retain their identities and are version 1.0.0.1. NeonLeotard declares
  NeonLeggings as a dependency; the companion is enabled before the bag owner.
- `TUT_Chest_Potions` merges one Neon Campwear Bag. Its backpack parent
  `0238abf9-d0c5-44c8-87fa-7a72f0826065` and `OBJ_Backpack` stats were verified
  against vanilla data. Its InventoryList references a custom treasure table
  with separate guaranteed subtables for the two items. The companion's loose
  chest delivery is disabled.
- 27 unit tests pass, including container generation/localization, dependency
  metadata, delivery suppression, source-hash invalidation and input validation.
  The real-tool smoke suite also passes.
- Both paks were rebuilt. NeonLeotard has 16 verified paths and NeonLeggings has
  14. The packed bag root was converted back to LSX, and its inventory pointer,
  Object stats and both guaranteed treasure entries were checked.
- Both paks were deployed to the configured Mods directory and enabled exactly
  once in Public's modsettings.lsx. Installed SHA256 hashes match the build outputs.
  All 58 unrelated paks and 15 existing enabled mod entries were preserved.
  `modsettings.lsx.pre-outfits` contains the pre-deployment profile.
- BG3 was closed during deployment. No game was launched or save loaded; runtime
  bag delivery, appearance, body masking and dye behavior still need a game check.

## Neon campwear invisible when worn, 2026-10-11

- In game, both items equipped but neither garment was drawn. Root templates,
  stats and the bag all loaded, so the pak itself was read.
- The GR2s, visual banks, materials and textures matched vanilla patterns.
  Inverse bind matrices matched `HUM_F_NKD_Body_A` within 7e-6, every vertex was
  fully weighted, and ObjectID/Template names matched the LSLib read-back.
  `CHAR_BASE.lsf` has the same compiled shader passes as `CHAR_BASE_VertCut_VT.lsf`.
- The one structural outlier was bank placement: `Content/<Item>_Visuals.lsf`
  rather than `Content/[PAK]_*/`. The generator now writes banks to
  `Content/[PAK]_<Module>/`, and the bundle merges member banks there too.
- 33 unit tests and the real-tool smoke suite pass. Bundle version 1.0.0.3 was
  rebuilt with unchanged module, template, visual, material and texture IDs.
  It still needs an in-game check that the garments now render.

## Neon campwear appearance pass, 2026-10-11 (paused)

After the `[PAK]_` fix, both garments appeared in game but looked like flat
colour, not fabric. The work below is unfinished; nothing from it has been
rebuilt or deployed. The installed pak is still 1.0.0.3, built from the original art.

### Causes found

- **Placeholder maps.** The original 1024 maps from `create_neon_campwear.py`
  carry almost no detail:
  - BM is near-uniform grey: leotard 214–235, leggings mostly 236.
  - The leggings NM is completely flat. The leotard's ribs are about 7 px apart
    with ±5% relief, so they disappear at game distance.
  - PM roughness is nearly constant.
- **Wrong normal-map conventions.** NM blue was written as 0 instead of the
  normal's Z. The pipeline also assumed Blender's OpenGL green, but BG3 uses
  DirectX green. The evidence for both:
  - Vanilla blue matches the Z rebuilt from X and Y with correlation 0.85 and a
    mean difference of 0.03.
  - A curl test on the vanilla map gives −0.66. Correlating against the shading
    baked into vanilla BM gives +0.28 for X and −0.30 for Y.
  - Vanilla and Neon GR2s read back with the same tangent-to-UV relationship:
    the glTF tangent runs along −V and the bitangent along +U.
- **UV defects.** Many parts shared single texels or 2-texel slivers, and the
  leotard's side strips overlapped the back panel. See
  [the art workflow](outfit-art-workflow.md#3-uv-unwrap).
- **Geometry defects.**

  | Garment | Inward-facing faces | Self-intersecting faces | Where |
  |---|---|---|---|
  | Leotard | 94 | 217 | Bust and underarm sides (the dark chest marks), gusset, seat cleft |
  | Leggings | 21 | 63 | Seat cleft |

  No vertex lies inside the body.
- **Sneaker geometry, not yet addressed:**
  - pointed loft toe and slab sole
  - collar ring and laces floating above the shoe
  - bare ankle between the hem and the shoe

### Done so far

`tools/texture_neon_campwear.py` (discarded 2026-11-22; in Git at 8aba284) was
written and run several times. It:

- relaxes folds, with garment edges sliding and the binding carried along
- bridges the cleavage, bust-to-collarbone and seat cleft against convex spans of
  the body
- re-unwraps without overlaps
- bakes position, normal, part, hem distance and AO at 2048
- writes rib knit, seams, binding stitches, twin-needle hems, folds and sneaker
  details in BG3 map conventions

The last complete run (12:53) gave these results:

- **Leggings:** zero fold defects; a matte jersey look with irregular creases;
  the seat cleft bridged.
- **Leotard:** the cleft is bridged and the chest is clean. However, the
  bust-to-collarbone span grabbed side-facing cloth and tore the waist sides open.
  The script now limits front spans to forward-facing cloth and the centre 5 cm,
  but no complete run has used that change.

The pass was never resumed. The art was left half-converted (the leotard's
textures didn't match its mesh), the sneakers were never remodelled, and dye
swaps and MSK channels other than `Cloth_Secondary` were never tested in game.
The whole outfit was discarded on 2026-11-22 (above).

## Derethee half-orc text, 1.1.0.24, synced 2026-11-24

Stage H (`projects/dorothy/review/halforc-plan.md` §20). The user: "commit and go ahead with stage H", then "The
mod.io summary will eventually have to fit githyanki".

- **Tooltips**, under their existing handles: the corset, both boots and the bag now end "female gnomes,
  halflings, dwarves and half-orcs". `english.xml` keeps its 8 handles, each with the same text in the module XML
  and the global LOCA; only these four texts changed.
- **Mod Manager description** (`bundle.json`, 238 characters), also the mod.io summary: "…satin corset, studded
  denim, stockings and two pairs of boots. For female characters of every race except githyanki and dragonborn,
  Body Types 1 and 3. In the Tutorial Chest." Listing half-orcs took the old form to 259; naming the two races
  not fitted leaves room for githyanki ("except dragonborn", 224) [mine]. "YouTube" and "studded" come back.
- **Listing** (`projects/dorothy/publishing/modio-listing.md`, HTML regenerated): the Half-Orc tag (on mod.io's
  BG3 race filter, read 2026-11-24), "female gnomes, halflings, dwarves and half-orcs" in "Good to know" and the
  1.1 update note, the warning that half-orcs clip removed, and review question 13.
- **Build:** `bundle.json` 1.1.0.24 (Version64 36169534507319320), above the Toolkit's 1.1.0.23. 74 files.
  79 unit tests pass. Only text changed.
- **Sync:** dry run, then applied once with BG3 and the Toolkit closed. Changed: `english.xml`,
  `GUI/metadata.lsf` and the usual 16 other LSF files; 55 match, every mesh and texture among them. A second dry
  run: 73 match. Backup: `projects/dorothy/toolkit-backup/20261124-095030/`.
- **Not published locally:** the user will wait until the githyanki fit (2026-11-24), and the summary will then
  say "fitted for every female race". The Toolkit's `meta.lsx` reads 1.1.0.24, so the next build goes above it.

## Derethee half-orc neckline, 1.1.0.22, synced 2026-11-24; passed in game as 1.1.0.23

Stage G (`projects/dorothy/review/halforc-plan.md` §19). In game on 1.1.0.21 she wore her own fit ("this fits now"),
but a little of each nipple showed at the outer top of both cups. The user: "Go ahead" (the 12 mm default).

- **Cause [measured]:** her body mask (`HRC_F_NKD_Body_A_MSK`, blue channel, also green) paints an areola disc
  about 40 mm across (peak 123/255) that Body Type 3's mask lacks. The cup edge cleared her nipple by 15 mm or
  more, but the disc's top rose up to 11 mm above it from the front and 24 mm from above and to the side.
- **Fix:** `tools/raise_dorothy_neckline.py --body=HRC_F --clear=DOR_Vest:2.9 --riders=DOR_Studs,DOR_VestBows
  --rigid=DOR_Studs` raised the outer half of each cup 12 mm [mine] (shell columns 12-20, fading by 6 and 27);
  piping, facing and cords ride along, cords keep at least 0.3 mm. The vest moved out by up to 1.13 mm to keep
  2.9 mm. Re-skinned with `skin_dorothy_outfit.py --body=HRC_F`; only the corset's weights changed. The disc is
  covered from the front and 20 degrees above in rest, both idles and the walk; from steeper angles only its pale
  rim shows (at most 0.11%). Pose check: 0 FAIL, the same 5 WARN as stage E.
- **Workbench:** `dorothy-hrc.blend` is now the candidate; the previous one is
  `dorothy-hrc-20261124-preneck.blend`.
- **Export:** `HRC_F.glb` 29,980 vertices / 54,388 triangles, 80 bones, 0 FAIL, the stage F warnings unchanged.
  Against 1.1.0.21's GLB: UVs and triangles identical; weights differ on 1,084 exported vertices (at most 0.045).
  In the workbench only three pieces moved: the corset (1,128 vertices, up to 17.3 mm), the vest (92, up to
  1.13 mm) and the studs (610, up to 0.73 mm).
- **Build:** `bundle.json` 1.1.0.22 (Version64 36169534507319318), above the Toolkit's 1.1.0.21. 74 files,
  68.3 MB. 79 unit tests pass. No builder code changed.
- **Sync:** dry run, then applied with BG3 and the Toolkit closed. Changed: her clothes' GR2, `GUI/metadata.lsf`
  and the usual 16 other LSF files; 55 match. A second dry run: 73 match. Backup:
  `projects/dorothy/toolkit-backup/20261124-085929/`.
- **Publish Local 1.1.0.23** (the user, 09:19; 67,691,492 bytes): 73 files, ours minus the top-level `.loca`;
  only `GUI/metadata.lsf` and `meta.lsx` differ. `meta.lsx` has Version64 36169534507319319, MD5 `b136dd1c…`,
  `PublishHandle` 6541643 and the two `Script` entries; its `FileSize` (67,691,493) is the previous pak's. Her
  clothes' GR2 is byte-identical to our build's.
- **Profile:** Derethee's entry raised from 1.1.0.21 to 1.1.0.23 with the meta's MD5, BG3 and the Toolkit closed.
  40 entries; every byte outside ours unchanged. Backup: `projects/dorothy/dist/deployment-backups/20261124-092053/`.
- **In game, 1.1.0.23** (the user, 2026-11-24): "that looks perfect now". The cups cover her areola. With
  1.1.0.21's "this fits now", the female half-orc passes stage G; no other problem has been reported.

## Derethee half-orc female, 1.1.0.18, synced 2026-11-23

Stage G (`projects/dorothy/review/halforc-plan.md` §17-18). The user: "Go ahead" (after stage F). The release still
waits: Body Type 3, gnomes, halflings, dwarves and now half-orcs go out together after a githyanki female fit.

- **Build:** `bundle.json` 1.1.0.18 (Version64 36169534507319314). 74 files, 68.3 MB. The clothes have HUM_F,
  HUM_FS, GNO_F, HFL_F, DWR_F and HRC_F visuals on one texture set; the boots have the first five. Half-Orc Female
  (`eb81b1de-…`, DefaultParent Human Strong Female) is added to the clothes' race map, pointing to the HRC_F
  visual; the boots have no entry for her, so she wears the Body Type 3 boots through DefaultParent. Her clothes
  have no cloth: the shoulder bows' tails are skinned into the one mesh, because her vanilla collider's 117 mm
  shoulder spheres threw them out in the cloth preview (plan §16). So her visual has no ClothProxyMapping and no
  collider. 79 unit tests pass.
- **Version:** the Toolkit's `meta.lsx` read 1.1.0.17 (the 20:50 Publish Local), so the build skipped to 1.1.0.18.
- **Sync:** dry run, then applied with BG3 and the Toolkit closed. New: `HRC_F_ARM_DeretheeCorset_Body.GR2`.
  Changed: `GUI/metadata.lsf` and 16 other LSF files. A second dry run: 73 match. Backup:
  `projects/dorothy/toolkit-backup/20261123-224531/`.
- **Publish Local 1.1.0.19** (the user, 2026-11-24 05:08; 67,691,431 bytes): 73 files, ours minus the top-level
  `.loca`. Only `GUI/metadata.lsf` and `meta.lsx` differ. `meta.lsx` has Version64 1.1.0.19 (36169534507319315),
  MD5 `d3d631ce…`, `PublishHandle` 6541643 and the two `Script` entries. Its `FileSize` (66,454,802) is again the
  previous pak's. Her clothes' GR2 is there, and the logo matches our build.
- **Profile:** not raised. At 05:06, two minutes before the Publish Local, something outside this workshop rewrote
  `modsettings.lsx`: 39 entries -> 32. Derethee (last in the order) and six other mods are gone; the other 32 keep
  their order and versions. The raise script found no Derethee entry and wrote nothing. The user: "I'll do it in
  game" (enable Derethee in the game's Mod Manager), so the profile is left as it is.
- **In game, 1.1.0.19** (a new female half-orc, the user's screenshot, 2026-11-24): she wore Body Type 3's
  clothes, clipping at the abs and knees, "no different from the unfitted version". Cause: her race has
  `DefaultParent` Human Strong Female, and the game reads a DefaultParent race's own `Visuals` entry only when the
  item's `ParentRace` lists it with the zero GUID. The builder had appended her visual without that entry. Every
  vanilla template pairs them (514 with a race map checked). The player half-orc female template
  (`HalfOrcs_Female_Player`, `cf7809c0-…`) has `EquipmentRace eb81b1de`, so the key itself was right.
- **Fix, 1.1.0.20:** `bg3outfits/generate.py` `race_entries` gives each fitted race with a DefaultParent
  (`DEFAULT_PARENT_RACES`, `bg3outfits/model.py`) a zero `ParentRace` entry. The clothes' template now lists
  `eb81b1de` there beside the githyanki and dragonborn; the boots' maps are unchanged. 79 unit tests and the smoke
  test pass. Synced with BG3 and the Toolkit closed: the clothes' root template and the usual LSF churn changed,
  every mesh and texture matched; a second dry run: 73 match. Backup: `projects/dorothy/toolkit-backup/
  20261124-052710/`.
- **Publish Local 1.1.0.21** (the user, 05:30; 67,691,493 bytes): ours minus the top-level `.loca`; only
  `GUI/metadata.lsf` and `meta.lsx` differ (Version64 36169534507319317, MD5 `109be707…`, handle 6541643, two
  `Script` entries). The published clothes template, converted back to LSX, lists `eb81b1de` in `ParentRace` with the
  zero GUID. The user had re-enabled Derethee in the game (05:16, 40 entries); its profile entry was raised from
  1.1.0.19 to 1.1.0.21 with BG3 and the Toolkit closed, every byte outside it unchanged. Backup:
  `projects/dorothy/dist/deployment-backups/20261124-053132/`. Next: the in-game test again.

## Derethee dwarf text, 1.1.0.16, synced 2026-11-23

Stage H (`projects/dorothy/review/dwarf-plan.md` §19). The user: "commit and go ahead with stage H".

- **Tooltips**, under their existing handles: the corset, both boots and the bag now end "fitted for
  Body Types 1 and 3 (humans, elves, half-elves, drow and tieflings) and for female gnomes, halflings and
  dwarves". `english.xml` keeps its 8 handles, each with the same text in the module XML and the global
  LOCA; only these four texts changed.
- **Mod Manager description** (`bundle.json`, 248 characters), also the mod.io summary: "…satin corset,
  denim, stockings and two pairs of boots. For Body Types 1 and 3 (humans, elves, half-elves, drow,
  tieflings), female gnomes, halflings and dwarves. In the Tutorial Chest." It drops "studded" to make
  room (listing review question 12) [mine].
- **Listing** (`projects/dorothy/publishing/modio-listing.md`, HTML regenerated): the Dwarf tag (on
  mod.io's BG3 race filter beside Gnome and Halfling, read 2026-11-23), "female gnomes, halflings and
  dwarves" in "Good to know" and the 1.1 update note, and the dwarf in-game pass under review question 1.
  `EquipmentRaces.lsx` has one Dwarf Female race and no duergar one, so gold, shield and duergar dwarves
  wear the same fit [measured; each subrace inferred until seen].
- **Build:** `bundle.json` 1.1.0.16 (Version64 36169534507319312), above the Toolkit's 1.1.0.15. 73 files.
  78 unit tests pass. Only text changed.
- **Sync:** dry run, then applied once with BG3 and the Toolkit closed. Changed: `english.xml`,
  `GUI/metadata.lsf` and the usual 16 other LSF files; 54 match, every mesh and texture among them. A
  second dry run: 72 match. Backup: `projects/dorothy/toolkit-backup/20261123-204735/`.
- **Publish Local 1.1.0.17** (the user, 20:50; 66,454,802 bytes, the same size as 1.1.0.15's): 72 files,
  ours minus the top-level `.loca`.
  - Only `GUI/metadata.lsf` and `meta.lsx` differ. `meta.lsx` has Version64 1.1.0.17 (36169534507319313),
    MD5 `d95b151d…`, `PublishHandle` 6541643, the two `Script` entries and the new description, identical
    to `bundle.json`'s.
  - The four tooltips carry the new text. The logo is byte-identical to `art/modio`.
  - Profile entry raised from 1.1.0.15 to 1.1.0.17, with the meta's MD5, and BG3 and the Toolkit closed.
    39 entries; the other 38 and every byte outside ours are unchanged. Backup:
    `projects/dorothy/dist/deployment-backups/20261123-205106/`.
- **Not yet:** a look at a tooltip in game, and the mod.io update with Body Type 3, gnomes, halflings and
  dwarves. The user (2026-11-23): "I will not publish public yet. I forgot we still need to do githyanki and
  also look at half-orc."

## Derethee dwarf female, 1.1.0.14, synced 2026-11-23

Stage G (`projects/dorothy/review/dwarf-plan.md` §17-18). The user: "go ahead with stage G". The Body Type 3,
gnome and halfling update was not published on mod.io (only Body Type 1, 1.0.0.31, is), and the user chose to
release it together with the dwarf after her stage H.

- **Build:** `bundle.json` 1.1.0.14 (Version64 36169534507319310). 73 files, 67.1 MB. Each item has HUM_F,
  HUM_FS, GNO_F, HFL_F and DWR_F visuals; the five bodies share one texture set. Dwarf Female (`b4a34ce7-…`)
  maps to our visuals. 78 unit tests pass.
- **Version:** the stage F build was 1.1.0.13, but the Toolkit's `meta.lsx` already read 1.1.0.13: a Publish
  Local at 20:28 built it from 1.1.0.12's content (the Mods-folder pak, 63,820,053 bytes). The first sync
  (20:30, backup `toolkit-backup/20261123-203033/`) carried our 1.1.0.13; the build was then raised to
  1.1.0.14 and synced again, so no two builds share a number.
- **Sync:** dry run, then applied with BG3 and the Toolkit closed. New: the three `DWR_F_ARM_*_Body.GR2`.
  Changed: `GUI/metadata.lsf` and the usual 17 LSF files. A second dry run: 72 match. Backup of the last
  apply: `projects/dorothy/toolkit-backup/20261123-203144/`.
- **Publish Local 1.1.0.15** (the user, 20:36; 66,454,802 bytes): 72 files, ours minus the top-level `.loca`.
  - Only `GUI/metadata.lsf` and `meta.lsx` differ. `meta.lsx` has Version64 1.1.0.15 (36169534507319311), MD5
    `35b0e4c5…`, `PublishHandle` 6541643 and the two `Script` entries. Its `FileSize` (63,820,053) is again the
    previous pak's.
  - The three dwarf meshes are there. The logo is byte-identical to `art/modio`. The description and tooltips
    still name Body Types 1 and 3, female gnomes and halflings (dwarves wait for stage H).
  - Profile entry raised from 1.1.0.12 to 1.1.0.15, with the meta's MD5, and BG3 and the Toolkit closed. 39
    entries; the other 38 and every byte outside ours are unchanged. Backup:
    `projects/dorothy/dist/deployment-backups/20261123-203710/`.
- **In game, 1.1.0.15** (a female dwarf): the user: "Dwarf looks great and I checked all other races to make
  sure nothing was broken and they are fine." This is the first in-game check of the dwarf fit, and a re-check
  of Body Types 1 and 3, the gnome and the halfling on this build, whose meshes are byte-identical to 1.1.0.12.
- **Not yet:** her text (stage H), and the mod.io update with Body Type 3, gnomes, halflings and dwarves.

## Derethee halfling text, 1.1.0.11, synced 2026-11-22

Stage H (`projects/dorothy/review/halfling-plan.md` §17). The user: "Proceed to stage h".

- **Tooltips**, under their existing handles: the corset, both boots and the bag now end "fitted for
  Body Types 1 and 3 (humans, elves, half-elves, drow and tieflings) and for female gnomes and
  halflings". `english.xml` keeps its 8 handles; only these four texts changed.
- **Mod Manager description** (`bundle.json`, 247 characters), also the mod.io summary: "…satin
  corset, studded denim, stockings and two pairs of boots. For Body Types 1 and 3 (humans, elves,
  half-elves, drow, tieflings), female gnomes and halflings. In the Tutorial Chest." It drops "a" and
  "ribboned" to make room, the cut drafted in the listing's review question 11 [mine].
- **Listing** (`projects/dorothy/publishing/modio-listing.md`, HTML regenerated): the Halfling tag
  (read on mod.io's BG3 filter list 2026-11-22, beside Gnome), "female gnomes and halflings" in
  "Good to know" and the 1.1 update note, and the halfling in-game pass under review question 1.
- **Build:** `bundle.json` 1.1.0.11 (Version64 36169534507319307), above the Toolkit's 1.1.0.10.
  70 files. 70 unit tests pass. Only text changed.
- **Sync:** dry run, then applied once with BG3 and the Toolkit closed. Changed: `english.xml`,
  `GUI/metadata.lsf` and the usual 17 LSF files; 51 match, every mesh and texture among them. A
  second dry run: 69 match. Backup: `projects/dorothy/toolkit-backup/20261122-145924/`.
- **Publish Local 1.1.0.12** (the user, 15:01): 69 files, ours minus the top-level `.loca`.
  - Only `GUI/metadata.lsf` and `meta.lsx` differ. `meta.lsx` has Version64 1.1.0.12
    (36169534507319308), MD5 `2aacf728…`, `PublishHandle` 6541643, the two `Script` entries and
    the new description, identical to `bundle.json`'s. Its `FileSize` (61,186,840) is still 1.1.0.8's
    (this pak: 63,820,053).
  - The four tooltips carry the new text. The logo is byte-identical to `art/modio`.
  - Profile entry raised from 1.1.0.10 to 1.1.0.12, with the meta's MD5, and BG3 and the Toolkit
    closed. 9 entries: the profile had been rewritten after 14:37 (38 entries then; the 14:37 backup
    keeps them). The other 8 and every byte outside ours are unchanged. Backup:
    `projects/dorothy/dist/deployment-backups/20261122-150225/`.
- **Not yet:** a look at a tooltip in game, and the mod.io release of Body Type 3, gnomes and
  halflings, which the user publishes.

## Derethee halfling female, 1.1.0.9, synced 2026-11-22

Stage G (`projects/dorothy/review/halfling-plan.md` §15-16). The user: "I'll create a new one. Just get it
everything in place for a publish local".

- **Build:** `bundle.json` 1.1.0.9 (Version64 36169534507319305), above the Toolkit's 1.1.0.8. 70 files,
  64.5 MB. Each item has HUM_F, HUM_FS, GNO_F and HFL_F visuals; the four bodies share one texture set.
  Halfling Female (`8f00cf38-…`) maps to our visuals. 70 unit tests pass.
- **Subraces:** `EquipmentRaces.lsx` has one Halfling Female race, so lightfoot and strongheart halflings
  wear the same fit [measured].
- **Sync:** dry run, then applied once with BG3 and the Toolkit closed. New: the three
  `HFL_F_ARM_*_Body.GR2`. Changed: `GUI/metadata.lsf` and the usual 17 LSF files; 49 match. A second dry
  run: 69 match. Backup: `projects/dorothy/toolkit-backup/20261122-143319/`.
- **What it will replace:** the Mods-folder pak is 1.1.0.8's Publish Local (11:47, 61,186,840 bytes).
- **Publish Local 1.1.0.10** (the user, 14:35): 69 files, ours minus the top-level `.loca`.
  - Only `GUI/metadata.lsf` and `meta.lsx` differ. `meta.lsx` has Version64 1.1.0.10
    (36169534507319306), MD5 `a601bc37…`, `PublishHandle` 6541643 and the two `Script` entries. Its
    `FileSize` (61,186,840) is again the previous pak's (this one: 63,820,049).
  - The three halfling meshes are there. The logo is byte-identical to `art/modio`. The tooltips still
    name Body Types 1 and 3 and female gnomes (halflings wait for stage H).
  - Profile entry raised from 1.1.0.8 to 1.1.0.10, with the meta's MD5, and BG3 and the Toolkit closed.
    38 entries now (the game has rewritten the profile with more mods since 11:48); the other 37 and every
    byte outside ours are unchanged. Backup: `projects/dorothy/dist/deployment-backups/20261122-143717/`.
- **In game, 1.1.0.10** (a new female halfling): the user: "It all looks great." This is the first
  in-game check of the halfling fit. The user didn't say which other bodies were looked at. Body Types 1
  and 2 and the gnome keep byte-identical meshes to 1.1.0.8, which passed on all three.
- **Not yet:** halfling text (tooltips, description, listing: stage H), and the mod.io update, which
  waits for the user's request.

## Derethee gnome text, 1.1.0.7, synced 2026-11-22

Stage H (`projects/dorothy/review/gnome-plan.md` §16). The user: "go ahead with stage H", then
"Instead of 'women' just say 'female'".

- **Tooltips**, under their existing handles: the corset, both boots and the bag say "fitted for
  Body Types 1 and 3 (humans, elves, half-elves, drow and tieflings) and for female gnomes". The
  module XML and the global LOCA carry the same text and handles.
- **Mod Manager description** (`bundle.json`, 247 characters), also the mod.io summary: "…a satin
  corset, studded denim, ribboned stockings and two pairs of boots. For Body Types 1 and 3 (humans,
  elves, half-elves, drow, tieflings) and female gnomes. In the Tutorial Chest." It had 3
  characters to spare, so "studded denim vest and shorts" became "studded denim" [mine].
- **Listing** (`projects/dorothy/publishing/modio-listing.md`, HTML regenerated): the Gnome tag
  (read on mod.io's BG3 filter list 2026-11-22), "female gnomes" in "Good to know" and the 1.1
  update note, and "female half-orcs" for the half-orc line.
- **Subraces:** `EquipmentRaces.lsx` has one Gnome Female race, so forest, deep and rock gnomes
  wear the same fit [measured]. The test character's subrace wasn't recorded.
- **Build:** `bundle.json` 1.1.0.7 (Version64 36169534507319303), above the Toolkit's 1.1.0.6.
  70 unit tests pass. Only text changed.
- **Sync:** dry run, then applied once with BG3 and the Toolkit closed. Changed: `english.xml`,
  `GUI/metadata.lsf` and the usual 17 LSF files; 48 match, every mesh and texture among them. A
  second dry run: 66 match. Backup: `projects/dorothy/toolkit-backup/20261122-114511/`.
- **Publish Local 1.1.0.8** (the user, 11:47): 66 files, ours minus the top-level `.loca`.
  - Only `GUI/metadata.lsf` and `meta.lsx` differ. `meta.lsx` has Version64 1.1.0.8
    (36169534507319304), MD5 `ad450ba3…`, `PublishHandle` 6541643, the two `Script` entries and
    the new description. Its `FileSize` (61,186,784) is again the previous pak's.
  - The four tooltips carry the new text. The logo is byte-identical to `art/modio`.
  - Profile entry raised from 1.1.0.6 to 1.1.0.8, with the meta's MD5, and BG3 and the Toolkit
    closed. 8 entries; the other 7 and every byte outside ours are unchanged. Backup:
    `projects/dorothy/dist/deployment-backups/20261122-114813/`.
- **In game, 1.1.0.8:** the user: "I also re-checked the other female model types and they all
  look correct." Body Types 1 and 3 are seen unchanged after the gnome was added.
- **Not yet:** the tooltip text seen in game; the mod.io update, which waits for halflings and
  the user's request.

## Derethee gnome female, 1.1.0.5, synced 2026-11-22

Stage G (`projects/dorothy/review/gnome-plan.md` §14). The user: "I am home now. go ahead".

- **Build:** `bundle.json` 1.1.0.5 (Version64 36169534507319301). 67 files, 61.8 MB. Each item
  has HUM_F, HUM_FS and GNO_F visuals; the three bodies share one texture set.
- **Sync:** dry run, then applied once with BG3 and the Toolkit closed. New: the three
  `GNO_F_ARM_*_Body.GR2`. Changed: `GUI/metadata.lsf` and the usual 17 LSF files; 46 match. A
  second dry run: 66 match. Backup: `projects/dorothy/toolkit-backup/20261122-112534/`.
- **What it replaced:** the Mods-folder pak was 1.1.0.3's Publish Local (20 November, 22:21,
  58,548,140 bytes), though the profile entry read 1.1.0.4 with 1.1.0.3's MD5. 1.1.0.4's text
  was synced but never published locally, so its Body Type 3 tooltips reach the game for the
  first time here.
- **Publish Local 1.1.0.6** (the user, 11:28): 66 files, ours minus the top-level `.loca`.
  - Only `GUI/metadata.lsf` and `meta.lsx` differ. `meta.lsx` has Version64 1.1.0.6
    (36169534507319302), MD5 `33de12a4…`, `PublishHandle` 6541643 and the two `Script` entries.
    Its `FileSize` (58,548,140) is the previous pak's, not this one's (61,186,784).
  - The three gnome meshes are there. The logo is identical to our build's. The four
    tooltips say "fitted for Body Types 1 and 3" (the gnome waits for stage H).
  - Profile entry raised from 1.1.0.4 to 1.1.0.6, with the meta's MD5, and BG3 and the Toolkit
    closed. 8 entries: the game had rewritten the profile at 11:22, adding More Hirelings 2's
    Githyanki and Half-Orc Pack and Gnome Pack. The other 7 and every byte outside ours are
    unchanged. Backup: `projects/dorothy/dist/deployment-backups/20261122-112943/`.
- **In game, 1.1.0.6** (a new gnome character): the user: "I just checked it out, I can't find
  anything wrong with what you've created." This is the first in-game check of the gnome fit.
  Body Types 1 and 3 weren't reported in this test. Their GR2s match the Toolkit's, which were
  1.1.0.3's, the build that passed on both.
- **Not yet:** gnome text (tooltips, description, listing: stage H), and the mod.io update,
  which waits for the user's request.

## Derethee Body Type 3 text, 1.1.0.4, synced 2026-11-20

(Renumbered 2026-11-27 to the game's body numbers: the texts quoted here say "Body Types 1 and 2" in
the paks up to 1.1.0.26. `docs/developer-handbook.md`, 2026-11-25 Game data entry.)

Stage H (`projects/dorothy/review/body-type-2-plan.md` §5 H). The user: "commit it, then go ahead
with stage H".

- **Tooltips**, under their existing handles: the corset, both boots and the bag now say
  "fitted for Body Types 1 and 3: humans, elves, half-elves, drow and tieflings". The module XML
  and the global LOCA carry the same text and handles.
- **Mod Manager description** (`bundle.json`, 247 characters), also the mod.io summary: "…For
  Body Types 1 and 3: humans, elves, half-elves, drow and tieflings. In the Tutorial Chest." The
  credit to The Wizard of Odd stays.
- **Listing** (`projects/dorothy/publishing/modio-listing.md`, HTML regenerated): tags add Body
  Type 2 and no Half-Orc; "Good to know" warns that half-orc women get the Body Type 3 fit but clip;
  an update note for 1.1; the release record gains mod.io ID 6541643 with 1.0.0.31.
- **Which Body Type 3 races were seen:** a drow and Karlach (a tiefling), on 1.1.0.3. Body Type 3
  humans, elves and half-elves name the same Human Strong Female body directly, as the drow does,
  so they're inferred until seen (listing review question 8).
- **Build:** `bundle.json` 1.1.0.4 (Version64 36169534507319300). 70 unit tests pass. Only text
  changed, so every mesh, texture and icon matches 1.1.0.3's.
- **Sync:** dry run, then applied once with BG3 and the Toolkit closed. Changed:
  `Localization/English/english.xml`, `GUI/metadata.lsf` and the usual 17 LSF files; 45 files
  match. The workspace `meta.lsx` has Version64 1.1.0.4, the new description and `PublishHandle`
  6541643. Backup: `projects/dorothy/toolkit-backup/20261120-231008/`.
- **mod.io status not read:** the `bg3_modio` status call sent no response for 30 minutes and was
  aborted. The listing's live-file and visibility columns say "not read".
- **Not yet:** Publish Local of 1.1.0.4 (the user), its audit and the profile entry; the tooltip
  text in game; the mod.io update, which waits for the user's request.

## Derethee Body Type 3, 1.1.0.0, synced 2026-11-20

The user: "go ahead with stage G" (`projects/dorothy/review/body-type-2-plan.md` §5 G, §16).

- **Build:** `bundle.json` 1.1.0.0 (Version64 36169534507319296), above the Toolkit's
  1.0.0.30. 64 files, 59.2 MB. Each item has a HUM_F and a HUM_FS visual; the two bodies
  share one texture set.
- **Sync:** applied once, with BG3 and the Toolkit closed.
  - New: the three `HUM_FS_ARM_*_Body.GR2` meshes. Changed: `GUI/metadata.lsf` and the
    usual 17 LSF files. The other 43 files match, the textures among them. Nothing removed.
  - `meta.lsx` takes Version64 1.1.0.0 from the build.
  - Backup: `projects/dorothy/toolkit-backup/20261120-215314/`.
- **Publish Local 1.1.0.1** (the user, 21:56): 63 files, ours minus the top-level `.loca`.
  It is the only Derethee pak in the Mods folder.
  - Only `GUI/metadata.lsf` and `meta.lsx` differ. `meta.lsx` has Version64 1.1.0.1
    (36169534507319297), MD5 `9019ae9c…`, `PublishHandle` 6541643 and the two `Script`
    entries.
  - The six meshes are there, HUM_F and HUM_FS for each item. The logo is byte-identical
    to the items image. The tooltips still name Body Type 1 only (stage H).
  - The profile entry was raised from 1.0.0.31 to 1.1.0.1, with the meta's MD5, and BG3
    and the Toolkit closed. 38 entries; the other 37 and every byte outside ours are
    unchanged. Backup: `projects/dorothy/dist/deployment-backups/20261120-215734/`.
- **In game, 1.1.0.1:** the user: "That's almost perfect. The only problem I'm seeing is,
  when the character runs, the stockings are clipping inside the popliteal region", "very
  slight clipping. I almost didn't notice it."
- **Fix, 1.1.0.2** (`projects/dorothy/review/body-type-2-plan.md` §17): the stockings'
  smoothing behind the knee on Body Type 3 goes from 12 passes to 4. In the game's own run
  frames the exposed skin halves, to within Body Type 1's range. Only the Body Type 3 clothes
  mesh changed. Synced to the Toolkit with BG3 and the Toolkit closed; backup
  `projects/dorothy/toolkit-backup/20261120-221920/`. The 1.1.0.1 pak is backed up in
  `projects/dorothy/dist/deployment-backups/20261120-221919-publish-local-1.1.0.1/`.
- **Publish Local 1.1.0.3** (the user, 22:21): 63 files; only `GUI/metadata.lsf` and
  `meta.lsx` differ from ours (Version64 1.1.0.3, MD5 `936621dd…`, `PublishHandle` 6541643,
  two `Script` entries). The Body Type 3 clothes GR2 differs from 1.1.0.1's, as intended.
  - Profile entry raised from 1.1.0.1 to 1.1.0.3, with BG3 and the Toolkit closed.
    Backup: `projects/dorothy/dist/deployment-backups/20261120-222224/`.
  - The game had rewritten the profile at 22:01, during the 1.1.0.1 test, down to 6 entries
    from 38: GustavX, Bounty Board, Derethee, More Hirelings 2 and its Companion Pack, and
    Tutorial Chest: Camped Out. The other 32 mods' paks are still installed. The user had
    trimmed it on purpose for a new test character. Left as found; the 38-entry profile is in
    `deployment-backups/20261120-215734/`.
- **In game, 1.1.0.3** (a new test character): the user: "I don't see anything wrong with it
  now. Even body type 1, I checked it and if there's any clipping it's not noticeable."
  Body Type 3's knee fix holds when running, and Body Type 1 is unchanged.
- **Races, 1.1.0.3** (the user):
  - Karlach looks fine. That confirms she reaches the Human Strong Female visual in game
    (Tiefling Karlach → Tiefling Female Strong → Human Strong Female).
  - A Body Type 3 drow looks fine.
  - Lae'zel shows the standard camp clothes: githyanki keep the parent's vanilla visual, as
    planned (out of scope).
  - A female half-orc shows severe clipping. She gets the Human Strong Female mesh through
    `DefaultParent`, but her body doesn't match it. The user isn't concerned; the listing
    leaves half-orcs out.
- **Then:** stage H's text, in "Derethee Body Type 3 text, 1.1.0.4" above. The mod.io update
  waits for the user's request.

## Derethee on mod.io, 1.0.0.31, published 2026-11-20

Found at the stage G sync: the user had pressed Publish after the 1.0.0.30 audit.

- The Toolkit's `meta.lsx` had Version64 1.0.0.31 and `PublishHandle` 6541643 (the mod.io
  ID). The Mods-folder pak is dated 15:00 and carries the same: 60 files, MD5
  `55c717f7…`, the same as 1.0.0.30's.
- **Audit:** every one of its 60 files is byte-identical to the Toolkit workspace as it stood
  before the 1.1.0.0 sync (the unchanged files in place, the replaced ones from the sync's
  backup). So the upload is the audited 1.0.0.30 content with the publish's `meta.lsx`. This
  is the local copy the Toolkit wrote; the file mod.io serves wasn't downloaded.
- The profile already named 1.0.0.31 with the handle (the game rewrote `modsettings.lsx`
  at 15:51).
- Backup of that pak and the profile, before Publish Local replaces the pak:
  `projects/dorothy/dist/deployment-backups/20261120-215437-modio-1.0.0.31/`.

## Derethee items thumbnail, 1.0.0.29, built 2026-11-20

The user: "I think I'd rather have `Derethee-items-explained-1920x1080.png` as the
thumbnail".

- **Art:** the items image moved from `art/promo` to `art/modio`, and the zoomed road
  scene went the other way. The new image is 1920 × 1080 RGB, 2.4 MB, with no text
  chunks (stripped earlier the same day). At 320 × 180 the title, Derethee and the three
  items read (`projects/dorothy/review/thumbnail-items-explained-320x180.png`).
- **Build:** `bundle.json` 1.0.0.29, one above the Toolkit's 1.0.0.28. 60 files; the
  packed `mod_publish_logo.png` is byte-identical to the source.
- **Sync:** applied once, with BG3 and the Toolkit closed.
  - Changed: the logo, the Toolkit thumbnail, `GUI/metadata.lsf` and the usual 17 LSF
    files (Divine's bytes).
  - `meta.lsx` has Version64 1.0.0.29 and keeps the MD5 field and two `Script`
    entries. Both logo copies match the source.
  - Backup: `projects/dorothy/toolkit-backup/20261120-145511/`.
  - A dry run afterwards finds all 60 files matching.
- **Publish Local 1.0.0.30** (the user, 14:56): 60 files, ours minus the top-level
  `.loca`. It is the only Derethee pak in the Mods folder.
  - Only `GUI/metadata.lsf` and `meta.lsx` differ. `meta.lsx` has Version64 1.0.0.30,
    MD5 `55c717f7…`, PublishHandle 0, the two `Script` entries and the summary as its
    description.
  - The logo is byte-identical to the items image. All four tooltips name the bodies,
    and none says HUM_F.
  - The profile entry was raised from 1.0.0.28 to 1.0.0.30, with the meta's MD5, and
    BG3 and the Toolkit closed. 38 entries; the other 37 are unchanged. Backup:
    `projects/dorothy/dist/deployment-backups/20261120-145837/`.
  - Audit gotcha: two icon paths in the extracted copy came to 260 characters or more,
    and Python's `rglob`/`is_file` skipped them silently, so a hash table built that way
    reported a file "missing". `find` and `sha256sum` saw all of them. Extract audits to
    a short path, or count with a tool that handles long paths.

## Derethee release text, 1.0.0.27, built 2026-11-20

Changes for the mod.io release (`projects/dorothy/publishing/modio-listing.md`). Synced;
nothing deployed.

- **Player-facing text** names the bodies in the game's own terms. "HUM_F" is gone.
  The user's words: "Summary should plainly state which bodies it's fitted for, but
  don't use internal keys."
  - The Mod Manager description (`bundle.json`) is now the mod.io summary: "…Fitted
    for Body Type 1 humans, elves, half-elves, drow and tieflings. In the Tutorial
    Chest." It is 246 characters and still credits The Wizard of Odd.
  - The tooltips of the three items and the bag end "fitted for Body Type 1 humans,
    elves, half-elves, drow and tieflings", under their existing handles. The module
    XML and the global LOCA source are identical.
  - Half-elf women reach the outfit by the same `DefaultParent` route that works for
    elves and tieflings (1.0.0.18). That was confirmed in game on 1.0.0.28 (below).
- **Image metadata:** at the user's request, the PNG text chunks were removed from the
  cover (`art/modio`), the items image (`art/promo`) and the bag icon's source. Each
  had held the prompt that made it. The chunks were rewritten without re-encoding, so
  pixels and ICC profiles are identical. Originals are in
  `projects/dorothy/dist/art-backups/20261120-143336/`. The packed logo is
  byte-identical to the stripped source and has no text chunk.
- **Existing saves:** the user reported that "existing saves had the bag in the
  tutorial chest", and the listing says so.
- **Pak:** 61 files, as in 1.0.0.25.
- **Sync:** applied once, with BG3 and the Toolkit closed.
  - Changed: `english.xml`, the logo, the Toolkit thumbnail, and 17 LSF files
    (Divine's bytes).
  - The merged `meta.lsx` has Version64 1.0.0.27 and the new description, and keeps
    the Toolkit's MD5 field and two `Script` entries.
  - Backup: `projects/dorothy/toolkit-backup/20261120-143514/`.
  - A dry run afterwards finds all 60 files matching.
- **Publish Local 1.0.0.28** (the user, 14:37): 60 files, ours minus the top-level
  `.loca`. It is the only Derethee pak in the Mods folder.
  - As before, only `GUI/metadata.lsf` (re-saved, the same eight entries) and
    `meta.lsx` differ. `meta.lsx` has Version64 1.0.0.28, MD5 `6290b6c7…`,
    PublishHandle 0 and the two `Script` entries, with the new description.
  - All four tooltips name the bodies, and none says HUM_F. The logo is
    byte-identical to the stripped source.
  - The profile entry was raised from 1.0.0.26 to 1.0.0.28, with the meta's MD5, and
    BG3 and the Toolkit closed. The game had rewritten the profile at 14:18 with 38
    entries; the other 37 are unchanged. Backup:
    `projects/dorothy/dist/deployment-backups/20261120-143801/`.
  - The workspace is at 1.0.0.28. The Toolkit's Publish may stamp 1.0.0.29.
- **Half-elf in game, 1.0.0.28:** "Shadowheart wore it fine and she is a high
  half-elf" (the user, 2026-11-20). Half-Elf Female has a `DefaultParent` of Human
  Female, so all five races the listing names have now been seen wearing it (drow
  through the elves' shared equipment race).

## Derethee in game, 1.0.0.26, 2026-11-20

The user tested the Toolkit's Publish Local 1.0.0.26, the pak installed in the Mods
folder, on its own.

- **Icons and logo:** after the checklist (the basket in the Tutorial Chest, the
  inventory grid and the tooltip; the Corset Ensemble's icon from the two-cell sheet;
  the zoomed logo in the mod manager), the user said: "Everything looks great."
- **Bodies:** "Yes elves, humans, and tiefling (female) shows correct. Non compatible
  body types appear to default to standard camp clothes".
  - This confirms the 1.0.0.18 expectations in game. Human, elf and tiefling females
    wear the Derethee mesh. Elf and drow females are one equipment race, so drow are
    covered too. Bodies outside the map show the parent's vanilla camp clothes rather
    than nothing.
  - Half-elf females (`DefaultParent` Human Female) weren't named here. Shadowheart
    wore it on 1.0.0.28 (above).
- **Dyes:** "Dyes work correctly" (the user, the same day).

## Derethee Bag icon, 1.0.0.25, built 2026-11-20

The user made an icon for the Derethee Bag from the basket subject line in
`projects/dorothy/icon-brief.md`: a wicker picnic basket, the outfit draped over its
rim, a red boot behind and a satin bow on the handle. It is
`projects/dorothy-outfit/art/container-icon/DeretheeBag.png`. Nothing was deployed or
synced.

- **Art:** 1024 px RGBA with transparent corners. At alpha 16 and above it fills 92%
  of the height and 81% of the width. It has 15,678 haze pixels (alpha 1–15), which the
  build clears. Its alpha matches the other three icons: 98% of the object sits at
  250–254. At 64 px it reads as a basket, unlike the Corset Ensemble's icon beside it.
- **Builder:**
  - The one PNG in `art/container-icon/` becomes `Item_LOOT_<Module>_Bag`, in the
    second cell of the item's sheet (now 128 × 64), with four loose icons of its own.
    The container template's `Icon` names it.
  - 68 unit tests and the smoke test pass. The smoke test decodes the two-cell sheet
    and reads the container template's `Icon` back from a real pak.
- **Pak:** 61 files: 1.0.0.23's 57 plus the bag's four loose icons. The corset's sheet
  and index changed; the bag's template is now `Item_LOOT_DeretheeCorset_Bag`.
- **Read back from the built files:** the index lists `Item_ARM_DeretheeCorset` at U
  0.5/128–63.5/128 and `Item_LOOT_DeretheeCorset_Bag` at 64.5/128–127.5/128.
  `projects/dorothy/review/icon-check-1.0.0.25.png` was decoded from the pak's DDS
  files. It shows no dark fringe and no bleed between the two cells.
- **Sync:** applied at the user's request, with the Toolkit and BG3 closed.
  - Four new files (the bag's loose icons).
  - Changed: the corset's sheet and index, the logo and `Projects/<Folder>/thumbnail.png`,
    plus 17 LSF files (Divine's bytes, and real changes in the bag template and
    `GUI/metadata.lsf`).
  - The merged `meta.lsx` has Version64 1.0.0.25 and keeps the Toolkit's two `Script`
    entries and its MD5 field.
  - The replaced files are backed up in `projects/dorothy/toolkit-backup/20261120-141245/`.
    A second apply a second later found nothing to copy and only backed up `meta.lsx`
    again (`20261120-141246/`).
  - A dry run afterwards finds all 60 files matching.
- **Publish Local 1.0.0.26** (the user, 14:14): 60 files, ours minus the top-level
  `.loca`.
  - As at 1.0.0.22 and 1.0.0.24, only `GUI/metadata.lsf` and `meta.lsx` differ from
    ours. `metadata.lsf` is re-saved with the same eight entries, the bag's two
    included. `meta.lsx` has Version64 1.0.0.26, MD5 `7f46dfe6…` and the two `Script`
    entries.
  - The bag's icons, the two-cell corset sheet and the logo are byte-identical to ours.
    The logo is the zoomed thumbnail.
  - The profile entry was raised from 1.0.0.24 to 1.0.0.26, with BG3 and the Toolkit
    closed. Its MD5 was set to the new meta's, as the game itself had written for
    1.0.0.24. The other 38 entries are unchanged, and the backup is in
    `projects/dorothy/dist/deployment-backups/20261120-141537/`.
  - The workspace is now at 1.0.0.26, so `bundle.json` must reach 1.0.0.26 or more
    before the next sync.
- **Publish logo replaced:** at the user's request, 1.0.0.25 ships
  `art/modio/Derethee-thumbnail-zoomed-1920x1080.png` instead of the first thumbnail.
  - It is a closer edit of the first: 1920 × 1080 RGB, 3.5 MB.
  - Derethee is larger, and the outfit still matches piece by piece.
  - The top of her hair is about 3% below the top edge. That is inside the outer 5% band
    that the brief estimated a page might crop. Her face, boots and the title are within
    the safe area.
  - The PNG carries an `iTXt` chunk named `Generation`, holding the image tool's edit
    prompt and the source file's repo path, with nothing personal in it. It ships
    unchanged.
  - The pak's `mod_publish_logo.png` is byte-identical to the source. The Toolkit dry
    run lists it and `Projects/<Folder>/thumbnail.png` as changed.
  - The first image moved to the untracked `art/promo/`; Git keeps it (d3d6cf5).
- **In game, still to check:**
  - the basket in the Tutorial Chest, the inventory grid and the tooltip
  - the corset's icon, which now comes from the left half of a two-cell sheet
  - the new logo in the mod manager

The user made the mod.io thumbnail from `projects/dorothy/thumbnail-brief.md`. It is
`projects/dorothy/art/modio/Derethee-thumbnail-1920x1080.png`: 1920 × 1080 RGB PNG,
3.5 MB, with an embedded colour profile.

- **Checked against the brief:**
  - The title and tagline are spelled right, and both read at 320 × 180.
  - The outfit matches the T-pose sheet piece by piece, including the six buttons.
  - The witch is the original design.
- **Builder:**
  - The one PNG in a project's `art/modio/` now ships as
    `Mods/<Folder>/mod_publish_logo.png`, and the sync copies it to
    `Projects/<Folder>/thumbnail.png`.
  - 64 unit tests and the smoke test pass.
- **Pak:** 1.0.0.23, 57 files: 1.0.0.21's 56 plus the logo, which is byte-identical
  to the source.
- **Sync:** the dry run listed two new files, the logo and the Toolkit thumbnail,
  plus the 17 LSF files that differ only in Divine's bytes. Applied at the user's
  request with the Toolkit closed.
  - A second dry run finds all 56 files matching.
  - The merged `meta.lsx` changed only in Version64 (1.0.0.23). It kept the
    Toolkit's two `Script` entries and its MD5 field.
  - The replaced files are backed up in `projects/dorothy/toolkit-backup/20261120-132537/`.
  - The installed pak is still the Toolkit's 1.0.0.22. The next Publish Local will
    make 1.0.0.24, with the logo.
- **Publish Local 1.0.0.24** (the user, 13:27): 56 files, ours minus the top-level
  `.loca`. Its `mod_publish_logo.png` is byte-identical to the source, and the
  Toolkit project now has `thumbnail.png`.
  - As at 1.0.0.22, only `GUI/metadata.lsf` (re-saved) and `meta.lsx` (Version64
    1.0.0.24, MD5 `3d5bece8…`) differ from ours.
  - The items are the same as in 1.0.0.22, so in-game results for that build hold.
  - The profile entry was raised from 1.0.0.22 to 1.0.0.24, with BG3 closed. The
    other 37 entries are unchanged, and the backup is in
    `projects/dorothy/dist/deployment-backups/20261120-133740/`.
  - The workspace is now at 1.0.0.24, so `bundle.json` must reach 1.0.0.24 or more
    before the next sync.

## Derethee Outfit Publish Local, 1.0.0.22, 2026-11-20

The user ran Publish Local in the Toolkit on the workspace synced from 1.0.0.21. It
wrote `DeretheeOutfit_ffa3237f-988c-1691-4933-2c61e5cf556a.pak` (53,399,400 bytes)
straight into the game's Mods folder. Nothing has been tested in game yet.

- **Listing:** 55 files, the same as ours except the top-level
  `Localization/English/<Folder>.loca`. That confirms Bagception's finding: Publish
  Local packs only `Mods/<Folder>/Localization`, which carries the strings.
- **Contents:** 53 files are byte-identical to ours. Two differ:
  - `Mods/<Folder>/GUI/metadata.lsf`: the Toolkit re-saved it, with the LSF flag
    `lsf_keys_adjacency`. Its entries are unchanged. It wrote the same file back
    into the workspace.
  - `Mods/<Folder>/meta.lsx`: Version64 1.0.0.22 (one build up), the pak's MD5, and
    two `Script` entries with a `HardcoreOnly` parameter (UUIDs `1953f77d-…` and
    `0d6510f5-…`). All 11 Toolkit-built mods under `reference/game/mods` carry the
    same two. The Toolkit wrote this back into the workspace too.
- **Next sync:** the workspace is now at 1.0.0.22, so the sync refuses a build
  below that. Raise `bundle.json` to 1.0.0.22 or later with the next change.
- **Installed state when checked:** the old `Dorothy.pak` (1.0.0.16) was still in
  the Mods folder and still enabled in `modsettings.lsx`. The new module was not in
  the profile yet.
- **Install for testing:** done at the user's request, with BG3, the Toolkit and any
  mod manager closed. Both paks' module UUIDs were checked first. Backups are in
  `projects/dorothy/dist/deployment-backups/20261120-122353/`.
  - `Dorothy.pak` was moved there, not deleted.
  - In `modsettings.lsx`, Dorothy's entry (`d1793dd9-…`) went out and Derethee
    Outfit 1.0.0.22 came in. The other 37 entries are unchanged and in order (38 in
    total). The profile has no `ModOrder` node.
  - The Mods folder now holds one Derethee pak, the Toolkit's, and no Dorothy pak.
  - Old saves holding Dorothy items will show them missing, as accepted at the rename.

## Derethee Outfit Toolkit identity, 1.0.0.21, built 2026-11-20

The user created the Toolkit project `DeretheeOutfit` on 2026-11-20. The Toolkit named
the module folder `DeretheeOutfit_ffa3237f-988c-1691-4933-2c61e5cf556a` and gave it
module UUID `ffa3237f-988c-1691-4933-2c61e5cf556a` (project UUID
`706504fe-f9ef-bc96-b044-dee147a3602b`). The bundle adopted both, as Bagception did,
because the Toolkit publishes under them. The earlier UUID
`d1793dd9-0bce-4a0f-90ff-b1c2a51172f1` is retired; never reuse it. Nothing was
deployed.

- **Builder:**
  - A module may be named `<Name>_<UUID>` when the suffix is its own UUID.
  - Its content folder takes the name alone: `Content/[PAK]_DeretheeOutfit`. That is
    the folder the Toolkit created in its workspace, and the form the Toolkit-built
    CHAR_ mods and QMDrss ship.
- **Pak:** `DeretheeOutfit_ffa3237f-988c-1691-4933-2c61e5cf556a.pak`, 1.0.0.21, 56 files.
- **Toolkit sync:** `python outfit.py toolkit dorothy` is new
  ([the workflow](windows-workflow.md#publish-through-the-larian-toolkit)). Its dry
  run listed 54 new files plus the merged `meta.lsx`. The workspace held only the
  Toolkit's two `meta.lsx` files and empty folders.
  - Applied 2026-11-20 at the user's request, with BG3 and the Toolkit closed. A
    second dry run finds all 54 files matching and no extras.
  - The merged `meta.lsx` differs from the Toolkit's only in name ("Derethee
    Outfit"), author, description and Version64 (1.0.0.21). The Toolkit's
    PublishVersion and GustavX MD5 are kept.
  - The Toolkit's original is in `projects/dorothy/toolkit-backup/20261120-115524/`.
- **Stats editor copy:** not written. The bg3-data MCP's dry run makes 3 Armor
  objects and 1 Object, and warns that it knows no editor type for `ValueOverride`.
- **Credit:** the outfit reproduces Derethee's from The Wizard of Odd's YouTube shorts
  (https://www.youtube.com/@wizzardofodd); the mod takes its name from that
  character. At the user's request the module description now credits the channel
  (247 characters, under the 250 that mod.io allows a summary).
  `projects/dorothy/README.md` holds the credit and a line for the mod.io page.
  - Rebuilt at 1.0.0.21, since that build was never installed or published. Only
    `meta.lsx` changed in content. All 17 LSF files differ in bytes, but convert to
    identical LSX: Divine doesn't write LSF byte-identically from run to run.
  - Re-synced once the user closed the Toolkit (it had refused while the Toolkit
    ran). The Toolkit had changed nothing while open. A second dry run finds all 54
    files matching, and the workspace's `meta.lsx` carries the credit.
- **Still to do:**
  1. Publish Local, then compare its pak with ours.
  2. Remove the installed `Dorothy.pak` (1.0.0.16, old UUID) and its profile entry,
     with a backup.
  3. Test in game: icons, the race fallback and all the renames are untested.

## Derethee Outfit folder for the Toolkit, 1.0.0.20, built 2026-11-20

The user will publish through a Larian Toolkit project named `DeretheeOutfit`, so that
the mod reads as an outfit. The Toolkit project's name is the mod's folder name, so
the mod was renamed again. Nothing was deployed.

- **Changed:**
  - The bundle `module` is now `DeretheeOutfit`, the folder of its paths and its pak.
  - The bundle `name`, shown in the in-game mod manager, is now "Derethee Outfit".
  - `DeretheeOutfit` was already the corset ensemble's member module, so that member
    became `DeretheeCorset`. This sets `ARM_DeretheeCorset`,
    `OBJ_DeretheeCorset_CampwearBag`, `Item_ARM_DeretheeCorset` and its asset folder.
- **Kept:**
  - Item names, every UUID and every localization handle.
  - The boots' modules, `DeretheeBoots` and `DeretheeRedBoots`.
- **Mesh:** the corset GLB was re-exported under the new name. Positions, UVs,
  weights, indices and bind matrices are identical; two tangents differ by 0.0001.
  The export check has no FAIL.
- **Pak:** `DeretheeOutfit.pak`, 1.0.0.20, 56 files. Every file was extracted, with
  LSF and LOCA converted to text. None contains `Public/Derethee/`,
  `ARM_DeretheeOutfit`, `DeretheeOutfit_Icons`, "Dorothy" or `DOR_`, in ASCII or
  UTF-16.
  - The icon wiring was re-checked for all three items: name, UUID, path and four
    loose icons each.
- **Saves:** items from the installed `Dorothy.pak` (1.0.0.16) break, as already
  accepted. No Derethee build had been installed, so this rename breaks nothing new.
- **Still to do:** the Toolkit will give the mod a new UUID. The bundle should adopt it.
  Deploy matches a renamed pak by UUID, so with a new UUID it won't retire the
  installed `Dorothy.pak` by itself; remove that pak and its profile entry, with a
  backup, before testing.

## Derethee custom icons, 1.0.0.19, built 2026-11-20

The builder now makes custom inventory icons
([the workflow](windows-workflow.md#custom-inventory-icons)), and Derethee 1.0.0.19
carries the user's three:
- `DeretheeCorsetEnsemble.png`
- `DeretheeLaceUpBoots.png`
- `DeretheeRedBoots.png`

They were generated from `projects/dorothy/icon-brief.md` and saved in each member's
`art/icon/`. Nothing was deployed.

- **Art:** each icon is 1024 px RGBA with transparent corners. Each also held
  14,000–20,000 near-invisible pixels (alpha 1–15) left by background removal; the
  build clears them. Nothing is cropped. At alpha 16 and above, the boots fill 93–94%
  of the square, and the corset ensemble fills 92% of its height but only 41% of
  its width.
- **Pak:** 56 files. The 34 of 1.0.0.18 are unchanged. The new files are seven per
  item (a 64 px sheet, its index, its TextureBank and four loose icons), plus one
  `Mods/Derethee/GUI/metadata.lsf` listing the six high-res loose icons.
- **Read back from the pak:**
  - Each template's `Icon` is `Item_ARM_<member>`. The bag keeps
    `Item_LOOT_GEN_Backpack_C_Posed_A`.
  - Each index's `MapKey` matches its template's `Icon`.
  - Each index's UUID matches its TextureBank `ID`, and the bank's `SourceFile` is
    the sheet's path in the pak.
- **Formats** (the toolchain smoke test):
  - The sheet and tooltip icons are DXT5 with the legacy header. The controller
    icons are BC7.
  - The controller icons' sizes equal vanilla's: 20,884 and 5,332 bytes.
  - The decoded sheet keeps the art's sRGB colours within 8 levels, so there is
    no gamma shift.
- **Review:** `projects/dorothy/review/icon-check-1.0.0.19.png` was decoded from the
  pak's own DDS files: the 64 px cells at actual size and at 3×, and the 380 px
  tooltips. It shows no dark fringe, no magenta blocks and clean edges.
- **Tests:** 56 unit tests and the toolchain smoke test pass.
- **In game, still to check:**
  - each item's icon in the inventory grid
  - the tooltip picture, and the controller UI if it's convenient
  - that one 64 px sheet per item (Bagception used one shared sheet) loads for
    all three

## Derethee with the parent race map, 1.0.0.18, built 2026-11-20

The race-map fix (2026-11-15, below) was merged into this branch, and Derethee was
rebuilt with it. Nothing was deployed.

- **Maps:** each item's root template now carries its parent's 14-race map:
  `ARM_Camp_Body` for the corset ensemble, `ARM_Camp_Shoes` for both boots.
  - Human Female points to the Derethee visual. The other 13 races keep the
    vanilla camp visuals.
  - Each item keeps the parent's four `ParentRace` entries: githyanki and
    dragonborn, male and female, map to none.
- **Bodies that should show the Derethee mesh:** `EquipmentRaces.lsx` gives
  Elf/Drow Female (one race), Half-Elf Female and Tiefling Female a `DefaultParent`
  of Human Female. None of them is in the three maps, so they should fall back to
  the HUM_F mesh. Untested in game.
- **Bodies that should show vanilla camp clothes instead:**
  - every male
  - Human Strong Female, and through it the half-orc, dragonborn and strong
    tiefling females
  - githyanki, dwarf, halfling and gnome females

  Before this merge, the templates listed only HUM_F, so these bodies relied on
  the game's untested fallback.
- **In game, still to check:**
  - an elf, half-elf or drow, and a tiefling female wearing the set (fit, and the
    tail through the shorts)
  - one unfitted body, such as a dwarf or a githyanki, showing the vanilla camp look
    rather than nothing
- 49 unit tests and the toolchain smoke test pass on the merged tree.

## Dorothy renamed to Derethee, 1.0.0.17, built 2026-11-20

The user asked to rename the mod from "Dorothy" to "Derethee". They chose to rename
everything in the pak, internal IDs included, and to keep the workshop's own names:
project slugs `dorothy*`, `tools/*_dorothy_*`, the `DOR_` pieces, the workbench.

- **Changed:**
  - Bundle `module` and `name` are now `Derethee`.
  - Member modules are `DeretheeOutfit`, `DeretheeBoots` and `DeretheeRedBoots`.
    These set the stats IDs (`ARM_Derethee*`, `OBJ_DeretheeOutfit_CampwearBag`, `TT_…`),
    the asset folders and the mesh names.
  - The items are now the Derethee Corset Ensemble, Derethee Lace-Up Boots and
    Derethee's Red Boots, in the Derethee Bag, with the bag's description to match.
- **Kept:** the module, template and item UUIDs, and the localization handles. The
  asset UUIDs come from the module UUID, so they are unchanged too.
- **Meshes:** all three GLBs were re-exported under the new names
  (`tools/export_dorothy.py`; the export scene is now `Export_<Module>`, not
  `DOR_Export_…`). Positions, UVs, weights, indices and bind matrices are
  identical to 1.0.0.16's. Only 1–2 tangents per item differ, by 0.0001
  (export rounding). The red boots' binary chunk is byte-identical. All exports
  pass `check_garment` with no FAIL.
- **Build:** `Derethee.pak`, version 1.0.0.17.
  - Every file was extracted, and its LSF, LSX and LOCA converted to text. No
    file contains "dorothy" (in ASCII or UTF-16) or "DOR_".
  - 45 unit tests pass, including a new deploy test.
- **Deploy:** gains `renamed_paks`. When the profile lists this UUID under
  another folder name, deploy checks the old pak's UUID, backs it up and
  removes it, so `Dorothy.pak` and `Derethee.pak` are never installed together.
- **Saves:** items made before 1.0.0.17 carry the old stats IDs and will
  probably break. The user accepted this; take new ones from a fresh bag.

## Dorothy's Red Boots, 1.0.0.16, deployed 2026-11-20

A second pair of boots for the Dorothy bundle, beside the lace-ups (which stay).
The references are `projects/dorothy-red-boots/art/source/reference/`: the
turnaround sheet and a photo, which the user called the better-quality image. The
user chose "Photo height, sheet's cherry red, call them Dorothy's Red Boots."

- **Plan (agreed):**
  - the third project in the bundle, delivered in the Dorothy Bag
  - camp shoes slot, no AC, HUM_F only
  - `CHAR_BASE_AlphaTest_2S`, masking `feet`
  - patent leather at roughness about 0.10 [mine]
  - dye: `Leather_Primary` on the upper and heel cover; `Leather_Secondary` (black) on the sole and top-lift
  - one 2048 set [mine]
  - ankle-articulated weights
- **Model** (`tools/create_dorothy_red_boots.py`):
  - The lace-ups' SDF and ring method. The shaft is a tube shaped from the frozen v2 stocking (`art/source/stocking-under-boots.json`).
  - Collar at z 0.30; a 6 cm block heel, flush with the sole and covered in the upper's red; length 27.15 cm.
  - 20,903 triangles: upper 11,983, sole and heel 8,920.
  - 0 crossings, 6.1 mm off the stocking.
  - **v1 had a hump on the instep** (the user circled it). The sheet's instep point stood ahead of HUM_F's shaft front, and the foot box's top was held up to it. v2 runs the vamp as one straight line back into the shaft. The generator now reports `hump_mm`, the height above the chord over ±10 mm along the centre line: 3.43 mm in v1, 0.13 mm in v2.
- **Skin** (`tools/skin_dorothy_red_boots.py`):
  - The lace-ups' weighting, except the front blend from foot to leg weights, which runs from 0.075 to 0.200 m instead of stopping at 0.097.
  - The vamp meets the shaft front in a concave corner at about z 0.135. With 0.097 the corner folded onto itself at ankle-up 20–30°; 0.12–0.18 still folded.
  - The pose check (`check_dorothy_boot_poses.py pieces=...`, 16 poses) found 0 leg or stocking points inside the boot and 0 self-crossings.
- **UVs** (`tools/uv_dorothy_red_boots.py`):
  - Seams: the collar fold and the centre back on the upper; part boundaries on the sole and heel.
  - The right boot is mirrored. Fill 60.9%; the upper at 4,199 texels/m.
  - Every gate value 0, and no folded UV triangles.
- **Textures** (`tools/texture_dorothy_red_boots.py`; all amounts [mine]):
  - **Patent** on the upper, the heel cover and the sole edge behind the heel breast: BM 0.78; roughness 0.10 (mean 0.102); a faint orange peel and slow waviness (0.28° mean NM tilt on plain patent).
  - **Creases:** three soft creases across the ball (4.2°), and four ripples at the ankle front (2.4°).
  - **Seams:** a centre-back groove with a stitch row 1.8 mm either side, and a collar topstitch 4 mm down. The references show no stitching.
  - **Lining:** BM 0.42, matt.
  - **Sole:** a black sole edge at roughness 0.38; outsole and top-lift from ambientCG Rubber004.
  - **Dye defaults:**
    - `Leather_Primary`: target, the sheet's red (0.365, 0.082, 0.09); linear default (0.206, 0.014, 0.016).
    - `Leather_Secondary`: target (0.04, 0.035, 0.035) [mine]; linear default (0.0146, 0.0128, 0.0128).
  - 0 stepped texels in the height field.
  - A 96 px see-through block (0.22%).
  - Review: `review/texture-stage6-review.png`, `texture-stage6-details.png` (`--panels=redboots-detail`) and `texture-stage6-vs-reference.png`.
- **Export:** `tools/export_dorothy.py --item redboots` writes `art/mesh/HUM_F.glb`: one mesh, 10,643 vertices, 20,903 triangles, 82 joints, with tangents.
  - `check_garment`: fail 0, and the lace-ups' same four warnings:
    - the mirrored UV share
    - edge length
    - 1,437 vertices inside the masked feet
    - 905 faces toward the body: the turned-in collar and the footbed
- **Build:**
  - The bundle is at 1.0.0.16. The pak adds `Assets/DorothyRedBoots/` (the GR2, and BM, NM, PM and MSK) and `DorothyRedBoots_{Materials,Textures,Visuals}.lsf`.
  - `ARM_DorothyRedBoots` uses `ARM_Camp_Shoes` and is in the bag's treasure table.
  - The bag's description names all three items.
  - 44 unit tests pass.
- **Deploy:** 2026-11-20 with BG3 closed. The mod folder's `Dorothy.pak` is byte-identical to the build (sha256 `9b47750d…`), and `modsettings.lsx` lists Dorothy at 1.0.0.16 among 38 entries.
- **In game** (the user, 2026-11-20): "yes that looks great". The fit, gloss and colour are accepted on HUM_F. Dye swaps weren't reported.
- **Open:**
  - The shaft's back leans about 1.5 cm more than the references, following HUM_F's calf.
  - The toe sits between the sheet's round toe and the photo's slimmer almond.
  - Other bodies are not fitted.

## Dorothy boot and belt leather, 1.0.0.15, deployed 2026-11-20

After 1.0.0.14 the user said the boots' structure is fine, but the leather is
too light and too shiny, and asked whether the belt would need to change to
match. It did: the belt is in the clothes item, with its own `Leather_Primary`
default and its own roughness in the clothes' PM. The two items had never
matched.

- **Measured:**

  | | colour target (sRGB) | leather roughness |
  |---|---|---|
  | boots, 1.0.0.4–1.0.0.14 | 0.40 / 0.24 / 0.13 (from the brown placeholder tiles) | 0.32 (leather_red_03) |
  | belt, 1.0.0.5–1.0.0.14 | 0.463 / 0.306 / 0.239 (the palette's mid-brown swatch) | 0.33 |
  | turnaround boots, median of 15.5k pixels over 8 views | 0.27 / 0.165 / 0.13 | satin highlights |
  | turnaround belt, 8 views | 0.28 / 0.20 / 0.18 | |
  | photo belt | 0.24 / 0.11 / 0.08 | |
  | vanilla leather PM G (`ELF_M_ARM_DrowLeather_A_Headwear_Tornleather`, `HUM_F_ARM_ChainShirt_A_Pants`) | | 0.885 mean; 0.93–0.95 |
  | Phantom of Ruins' black boots | | 0.35 (main leather), 0.49 |

  The old boot target was about twice as bright as the turnaround's boots
  (relative luminance 0.063 against 0.031), and the belt about 1.5× brighter
  than the boots. The palette swatch is not the belt's colour: the belt itself
  is about the boots' brown.
- **Preview:** `projects/dorothy-boots/review/leather-options-compare.png`,
  with the boots and belt textured as one set per row (`--panels=leather` in
  `render_dorothy_review.py`):
  - A: 1.0.0.14
  - B: the turnaround brown, roughness 0.60
  - C: the photo belt's brown, roughness 0.60
  - D: the turnaround brown, roughness 0.80

  The texture scripts gained `--leather-srgb`, `--leather-rough` and `--out`
  (and `--keep-bake` for the boots, whose cache was older than the workbench).
  A with no options reproduced the committed maps byte for byte. D read as
  suede or rubber. The user: "Go with B, build and deploy it".
- **The change:**
  - `Leather_Primary` target (0.27, 0.165, 0.13) in both items.
  - Base leather roughness 0.60 [mine] on the boots' upper and the belt. The
    belt's burnished chamfers are 0.05 lower, and the boots' creases, stitching
    and wear add on top as before.
  - Region means: boots 0.329 → 0.606, belt 0.31 → 0.58.
  - Dye defaults (linear): boots (0.3475, 0.1228, 0.0401) → (0.155, 0.0608,
    0.0401); belt (0.613, 0.2577, 0.1574) → (0.2003, 0.0785, 0.0518).
    Unclipped.
  - Only the two PMs changed; BM, NM and MSK are byte-identical. In the
    clothes' PM only the belt's texels (and their gutters) changed.
  - Laces, sole, stripe and metal are unchanged. The laces now come out close
    to the upper's colour.
- **Build:** the pak differs from 1.0.0.14's only in:
  - both items' PM;
  - `Leather_Primary` in both material banks;
  - `Version64` (1.0.0.15).

  The GR2s, BM, NM, MSK, templates, stats and localization are unchanged. Other
  LSF files differ in bytes only. 44 unit tests pass.
- **Deploy:** 2026-11-20 with BG3 closed. The mod folder's `Dorothy.pak` is
  byte-identical to `projects/dorothy/dist/Dorothy.pak` (sha256 `7b1106f0…`), and
  `modsettings.lsx` lists Dorothy at 1.0.0.15 among 38 entries.
- **To check in game:**
  1. Are the boots a darker brown that no longer glares, while still reading
     as leather?
  2. Do the belt and boots look like the same leather?
  3. Do the laces still stand out enough against the darker upper?
  4. Does `Leather_Primary` dye both items alike?
- **In game** (the user, 2026-11-20): "that looks great". The darker satin
  leather is accepted. The questions weren't answered one by one, and dye swaps
  weren't reported.

## Dorothy worn denim, 1.0.0.14, deployed 2026-11-20

After 1.0.0.13 the user wasn't "super happy" with the shorts' and vest's
texture. They asked about reusing Serenity's dress texture or the jean shorts in
Ayuro's Sugewa mod. Neither was copied:
- Serenity's maps are plain white cloth, not denim.
- Sugewa's are ported from another game: a "BLACK DESERT 2014" patch is baked in.
- Both are other authors' work, painted for their own UV layouts.

Instead the denim was rebuilt in our own maps to Sugewa's measured look
(`docs/third-party-mod-study.md`, "Worn denim"). The user chose "worn denim like
Sugewa's" and wanted a preview first.
- **The change** (`tools/texture_dorothy_outfit.py`, `DENIM`; method in the
  skill's `references/texturing.md`, "Denim that reads as worn"). All values
  are [mine]:
  - quieter cloth (the scan's slub at a third);
  - topstitching 1.2 mm thick at a 4 mm stitch, lighter, doubled on the
    waistband, fly and bound edges;
  - a groove and a raised welt at each seam, with the panels sinking 0.7 mm
    toward the seams;
  - a roped hem, patchy pale edges, a thigh and seat fade, and lighter fold
    crests.

  Only the tone and relief changed: no mesh, UV or dye-mask change, and the
  corset, lace, ribbons and belt are untouched.
- **Preview:** `projects/dorothy-outfit/review/denim-worn-stage6-compare.png`
  shows 1.0.0.13, wear ×1.0 and wear ×1.8, with the shorts and vest in ten
  views. `--panels=denim` was added to `render_dorothy_review.py`. The user:
  "Go with 1.8, build and deploy it". The ×1.8 sheet is
  `denim-worn-stage6-textured.png`.
- **Checks:**
  - **Colour bands** (`scripts/bm_bands.py`, robust spread relative to the mean):

    | | Sugewa | 1.0.0.13 shorts / vest | 1.0.0.14 shorts / vest |
    |---|---|---|---|
    | weave, finer than 0.5 mm | 2.0% | 1.6% / 3.0% | 1.2% / 1.9% |
    | grain, 0.5–2.5 mm | 0.8% | 2.1% / 3.2% | 1.6% / 2.6% |

    The grain is down by a fifth to a quarter, and still about twice Sugewa's.
    Our BM's AO and fold shading also fall in these masks.
  - **Relief:** the denim's NM mean tilt went from 5.3° to 6.3°. Shorts folds
    (over 3 mm) went from 4.3° to 4.6°, and the vest's from 3.0° to 3.7°.
    Sugewa's are 17.4° and 9.4°, mostly its sculpted shapes. The fold shapes the
    user approved at 1.0.0.7 were kept.
  - **Steps:** the height field before the stitching steps at 1 texel on the
    shorts and none on the vest. The thicker threads add steps on their own
    edges (shorts 122, belt loops 105, vest 273 in all), which are meant to be
    steep.
  - **Dye:** `Cloth_Primary`'s seen BM mean went from 0.727 to 0.748, and its
    default dye from (0.1265, 0.2852, 0.5995) to (0.1189, 0.2681, 0.5635)
    linear, unclipped. The other channels are unchanged.
  - 44 unit tests pass.
- **Build:** the pak differs from 1.0.0.13's only in:
  - the outfit's BM, NM and PM;
  - `Cloth_Primary` in the outfit's material bank;
  - `Version64` (1.0.0.14).

  The GR2, MSK, boots, templates, stats and localization are unchanged. Other
  LSF files differ in bytes only.
- **Deploy:** 2026-11-20 with BG3 closed. The mod folder's `Dorothy.pak` is
  byte-identical to `projects/dorothy/dist/Dorothy.pak`, and `modsettings.lsx`
  lists Dorothy at 1.0.0.14.
- **To check in game:**
  1. Do the shorts and vest read as worn denim rather than felt, at a normal
     camera distance and in a dialogue close-up?
  2. Does the topstitching show without looking drawn on?
  3. Are the pale edges, the thigh fade and the roped hem visible without
     looking dirty or blotchy?
  4. Does `Cloth_Primary` still dye cleanly?
- **In game** (the user, 2026-11-20): "That looks great." Worn denim accepted.
  The dye channels weren't reported one by one.

## Dorothy open vest fronts, 1.0.0.13, deployed 2026-11-19

After 1.0.0.12 the user asked for the vest to "naturally open a bit, like the
sides are naturally falling open from her breasts". Until then the fronts
followed the torso's contour below the bust.
- **The change** (`tools/create_dorothy_vest.py`, `OPEN` and `OPEN_SIM`):
  - Below z 1.40 each front is recut to hang from the bust: from each column's
    most forward point down, it moves 0.6 of the way to plumb and out by up to
    15 mm at the hem. Both fade out over the half of the panel nearest the side
    seam. The user chose these values from four shown
    (`projects/dorothy-outfit/review/vest-open-stage3.png`): "go with 0.6 / 15 mm
    and save it". Plumb (1.0) looked boxy.
  - Blender cloth then settles the recut panel for 150 frames, pinned above
    z 1.40, against one envelope collider: the outermost skin or under-layer along
    the chart's rays. Studs, folds and bows follow the settled shell. The right
    half is mirrored.
  - The hem corner moved 44 mm forward and 12 mm out. 269 vertices are free;
    the largest move is 45.4 mm. After settling, edge lengths are 0.998–1.004×
    the recut's.
  - Why a recut: each front's hem is 50 mm wide and joins the back by a 38 mm
    side seam. Dropped as it was, the inextensible cloth only swung the hem out
    14 mm, whatever the bending stiffness. Blender 4.5 ignored `rest_shape_key`.
    The garments themselves as colliders let the cloth through the corset, and an
    envelope facing inward threw it through. The method is in the skill's
    `references/modelling.md` ("Panels that hang off the body") and three rows of
    `references/failure-modes.md`.
- **Checks:**
  - The generator is deterministic (two runs agree to 0.0 mm). `OPEN = False`
    rebuilds 1.0.0.12's vest exactly. No crossings with any piece. The topology
    is unchanged: 53,748 triangles in the joined mesh.
  - **Skin and poses:** the vest, studs and bows were re-skinned with the
    existing recipe (`tools/skin_dorothy_outfit.py`). Every one of the 25 poses
    gives the same results as 1.0.0.12. The check was rerun on the saved, textured
    workbench: `projects/dorothy-outfit/review/outfit-stage4-check.json`, fail 0,
    warn 5. Posed renders: `vest-open-stage4-poses.png`. The rest-offset
    95th percentile went from 15.2 to 23.5 mm, because the fronts now stand off.
  - **UVs:** the cut changed edge lengths by 0.58–2.63×, so the atlas was
    re-laid out (`tools/uv_dorothy_outfit.py`). Fill is 58.2%, with no flips,
    zero-area faces or stretched islands. The gate reports one 0.7 px² overlap
    inside the unchanged belt tip's island (faces 871 and 873). It was already in
    1.0.0.12; the old raster missed it. Review:
    `vest-open-stage5-checker.png`, `vest-open-stage5-uv-layout.png`.
  - **Textures:** BM, NM, PM and MSK were rebaked (`tools/texture_dorothy_outfit.py`),
    with the AO and fold curves redone. The corset and lace frill now darken where
    the fronts hang away from them. The five dye base colours moved by under
    1.5%. `Cloth_Secondary` now clips by 0.7% in red, because more of the corset
    is in the fronts' shade (seen BM mean 0.903 → 0.898). That is under 1/255 in
    sRGB, and it was left as it is. Review: `vest-open-stage6-before-after.png`,
    `vest-open-stage6-textured.png`.
  - **Export:** no FAIL. The warnings are 1.0.0.12's.
- **Build:** the pak differs from 1.0.0.12's only in:
  - the outfit GR2: the body mesh goes from 35,090 to 35,134 vertices (UV seams)
    with the same 53,748 triangles, and the Ribbons mesh is unchanged at 420
    vertices and 640 triangles;
  - the outfit's BM, NM, PM and MSK (the atlas was repacked);
  - the five dye base colours in the material bank;
  - the visual bank's `BoundsMin`, by 0.4 mm;
  - `Version64` (1.0.0.13).

  The other LSF resources differ in bytes only; as LSX they are identical. The
  boots, templates, stats and localization are unchanged. 44 unit tests pass.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.13; the other 37 entries are
  kept.
- **Questions for the in-game test,** HUM_F, standing, walking, running, sitting,
  arms forward:
  1. Do the fronts read as falling open off the bust?
  2. Do they stay outside the corset and its lace when she moves and bends?
  3. Any new clipping at the armholes or the belt?
- **In game** (the user, 2026-11-19): "Yes this looks great." The three questions
  were not answered one by one. The open fronts are accepted.

## Dorothy skinned thigh tails, 1.0.0.12, deployed 2026-11-19

On 1.0.0.11 the user reported: "the L is still there" (see 1.0.0.11, below). So
the HUM_F body's leg capsules push the thigh tails' cloth out, and a part that
hugs the thigh can't be cloth. The user chose to ship the thigh tails skinned and
keep the shoulder tails as cloth ("go with option A"). Of the two shapes shown,
skinned in six poses (`projects/dorothy-outfit/review/thigh-skinned-shapes.png`),
they chose the one Blender's cloth settles: "go with the settled shape".
- **The change:**
  - The thigh tails stay in the joined skinned mesh. They move rigidly with their
    knot, on the stocking's weights under the knot's centre. These are the weights
    they have had in Blender since 1.0.0.8 (`tools/skin_dorothy_outfit.py`).
  - Only the shoulder tails are cloth now. `HUM_F_ARM_DorothyOutfit_Ribbons` has
    420 vertices, 140 of them free (`tools/export_dorothy.py`).
  - `tools/bake_dorothy_thigh_tails.py` shapes the thigh tails:
    1. It drops them with Blender cloth for 150 frames in the rest pose, pinned as
       before (the knot and the first 32 mm), against Dorothy's fitted leg capsules.
       The capsules come from `tools/fit_dorothy_colliders.py -- pad=3 limbs=legs`,
       written to the ignored workbench.
    2. It writes the settled positions back into the mesh.
    3. `tools/retarget_dorothy_tail_uvs.py` then re-spaces their UVs.
  - The tails moved up to 26.3 mm. None came closer to the stocking than the
    1.5 mm floor (mine), so none was pushed. The hanging part stands off the
    stocking by 2.5 mm at minimum, 16.5 mm median, 31.3 mm at the 95th percentile
    and 39.7 mm at most.
  - `art/cloth_collider.json` is now written with `limbs=arms`. Its spheres are
    those of 1.0.0.11.
- **Checks:**
  - **Poses:** the 25-pose test matches the scene before the bake in every pose.
    Kneel's 24 stocking/bow crossings (3.6 mm) were there before. The rest-offset
    95th percentile went from 15.2 to 15.6 mm.
  - **UV gate:** no overlaps, flips or zero-area faces. The ribbons' density
    spread is unchanged (p5–p95 0.97–1.03).
  - **Textures:** the AO was rebaked. The BM changed only on the tails' islands
    and on the stocking under each bow (the tails' shadow); elsewhere it differs
    by at most 10/255 (bake noise). The ribbon (`Accent_Color`) and
    `Cloth_Secondary` dye base colours are read from the BM, and they shift in the
    third decimal.
  - **Review sheet:** `projects/dorothy-outfit/review/ribbons-thighskin-stage6-textured.png`.
- **Build:** as LSX, the pak differs from 1.0.0.11's only in:
  - the outfit GR2: the body mesh gains the 420 thigh-tail vertices (53,748
    triangles), and the Ribbons mesh keeps the shoulder tails (640 triangles, down
    from 1,280);
  - the outfit's BM, NM and PM;
  - the two dye base colours in the material bank;
  - `Version64` (1.0.0.12).

  The visual bank with its collider region, the templates, stats and localization
  are unchanged. 44 unit tests pass.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.12; the other 37 entries are
  kept.
- **What to expect:** the thigh tails no longer swing; they move with the thigh.
  When the knee bends far (sit, crouch, kneel), a tail that hangs below the knee
  follows the thigh rather than gravity. The pose sheet shown before the choice has
  this.
- **Questions for the in-game test,** HUM_F, standing, walking, running, sitting:
  1. Do the thigh tails hang close down the leg, with no L?
  2. Do they look acceptable without swinging, and in sitting poses?
  3. Do the shoulder tails still swing and stay outside the arms?
- **In game** (the user, 2026-11-19): "Yup, that looks great. I see nothng wrong
  with it." The L is gone. The three questions were not answered one by one. The
  ribbon revision (1.0.0.8–1.0.0.12) ends here: thigh tails skinned in a
  cloth-settled shape, shoulder tails cloth with the outfit's own arm capsules.

## Dorothy collider test, 1.0.0.11, deployed 2026-11-19

The user on 1.0.0.10, in game, with a screenshot: "the shoulder ribbons stay outside
the arms now. However, the leg ribbons still jut out." And, on what looks wrong:
"the ribbon sticks out then drops down at nearly a 90 degree angle." In the
screenshot the front thigh tail leaves its knot sideways, roughly 2–4 cm, then hangs
plumb roughly 4–5 cm off the leg (scaled by eye from the figure). The outer tail
hangs closer.
- **Two causes fit, and this build tells them apart.**
  1. The HUM_F body's leg capsules (10–13 cm in radius on a 6–7 cm thigh) act on
     Dorothy's cloth as well as her own set. The preview with the body set gives
     the same L, in shape and size; with Dorothy's set alone the tails hang close
     (`projects/dorothy-outfit/review/thigh-L-cause.png`).
  2. Dorothy's own leg capsules sit somewhere else in game than in the preview.
     Her arm capsules evidently sit right.

  Vanilla points both ways. 207 HUM_F cloth visuals ship no set, so their cloth
  collides with the body's. But some garments that ship a set make the legs
  smaller than the body's (the Bandit pants), which only makes sense if a garment's
  set replaces the body's.
- **The change:** 1.0.0.11 is 1.0.0.10 with Dorothy's six leg spheres taken out of
  `art/cloth_collider.json`; the six arm spheres are unchanged.
  - If the L stays, the body's set acts on a mod's cloth. Then a part that hugs
    the thigh can't be cloth: any free part inside a body capsule is pushed out to
    its surface.
  - If the L goes, Dorothy's leg capsules caused it. With no leg colliders at all,
    the tails may then pass into the leg when she walks (the preview without
    colliders: 109 vertices, up to 53 mm).
- **Rejected on the way:** thigh tails pinned along the stocking, with only their
  last 30, 55 or 80 mm free (preview only). The user: "none of those look correct
  ... the current version looks the most correct". The pin they meant is where the
  ribbon comes out of the bow, which 1.0.0.9 already pins (32 mm).
- **Build:** as LSX, the pak is identical to 1.0.0.10's except for two things:
  - the collider region: 6 spheres and 4 links, down from 12 and 8;
  - `Version64` (1.0.0.11).

  The GR2s and DDS files are byte-identical, and the visual names the same collider
  resource.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.11; the other 37 entries are
  kept. To go back to 1.0.0.10, rewrite the set with
  `tools/fit_dorothy_colliders.py -- pad=3` and rebuild.
- **Questions for the in-game test,** HUM_F, standing and then walking:
  1. Does a thigh ribbon still stick out from the bow and drop at nearly 90°?
  2. If not, does it go into the leg when she walks or runs?
  3. Do the shoulder tails still stay outside the arms? (Expected: unchanged.)
- **In game** (the user, 2026-11-19): "the L is still there". Dorothy's own set
  has nothing near the thighs now. In the preview the body set gives the same L,
  in shape and size. So the HUM_F body's leg capsules act on a mod's cloth, and a
  visual's own set adds to the body's rather than replacing it: her own arm
  capsules worked in 1.0.0.10. Questions 2 and 3 were not reported. 1.0.0.12 ships
  the thigh tails skinned.

## Dorothy arm colliders, 1.0.0.10, deployed 2026-11-19

The user on 1.0.0.9, in game: "This is looking very good but the shoulder ribbons
will clip inside the arms when the character moves about." The game's cloth
collides with bone capsules, and the HUM_F body's set has none on the arms
(`windows-workflow.md`, cloth colliders). 1.0.0.10 gives the outfit's visual its
own set. Nothing else changed: the meshes, textures, boots and templates are those
of 1.0.0.9.
- **Why a snug set of its own:** the body set's leg capsules are 10–13 cm in
  radius. In the preview they push the thigh tails 4–5 cm out from the knot, into
  an upside-down L. 1.0.0.9's thigh tails drew no complaint in game, which I took
  to mean the body set doesn't act on a mod's cloth. That inference was unsafe:
  1.0.0.10 shows the L (see 1.0.0.11). Dorothy's set is snug on
  every limb a tail can meet, so it doesn't matter whether the game uses it in
  place of the body's set.
- **The set** (`art/cloth_collider.json`, written by
  `tools/fit_dorothy_colliders.py`): on each side, capsules shoulder → elbow →
  wrist and mid-thigh → knee → ankle. That is 12 spheres, each named after and
  attached to its bone, as vanilla does. Each segment's centre line and radius are
  least-squares circles through the HUM_F skin, because the bones run off-centre (the
  upper arm's is 20–28 mm under its outer skin, 45–50 mm from the inside). 3 mm is
  added to every radius. Radii: 53.9, 39.6 and 23.7 mm on the arm; 83.8, 58.4 and
  38.4 mm on the leg.
- **Preview** (`tools/preview_dorothy_cloth.py colliders=none,body,fitted`): the
  pose settles, walks two strides with the arms swinging 30°, raises the arms 62°
  to the side and lowers them, then raises them 50° forward with the elbows bent
  80°. Each cell is the free tail vertices more than 1 mm inside the body in the
  worst sampled frame, and the deepest.

  | Phase | No colliders | Fitted | Fitted, +3 mm |
  | --- | --- | --- | --- |
  | Shoulder tails, walking | 62, 23.7 mm (every frame) | 4, 2.2 mm | 1, 1.1 mm (1 of 32 frames) |
  | Shoulder tails, arms raised to the side and lowered | 138, 40.0 mm | 42, 4.0 mm | 1, 1.1 mm |
  | Shoulder tails, arms forward | 62, 15.0 mm | 10, 4.7 mm | 0 |
  | Thigh tails, walking | 109, 52.9 mm | 49, 12.8 mm | 35, 10.1 mm |
  | Thigh tails standing, off the stocking (median) | 20.2 mm | 20.2 mm | 20.2 mm |

  The vanilla body set leaves the shoulders as with no colliders. It keeps the
  thigh tails out of the leg, but 57 mm off the stocking. In the idle pose the free
  shoulder tails start at least 2.9 mm outside the +3 mm set, and the thigh tails
  7.0 mm, so the set doesn't move them at rest. The sheets are
  `projects/dorothy-outfit/review/colliders-preview-*.png`.
- **Builder:** `art/cloth_collider.json` becomes a `ClothColliderBank` region in
  the outfit's visual bank. Its resource is `<visual>_ClothCollider`, with an ID
  derived from the module UUID and the body, and the visual names it in
  `ClothColliderResourceID`. The builder refuses spheres for a body without cloth,
  links to unknown spheres, and bones the mesh's skeleton lacks. Three new unit
  tests; 44 pass. The smoke test passes.
- **Build:** as LSX, every resource in the 1.0.0.10 pak is identical to 1.0.0.9's
  except for two things:
  - the outfit visual bank: the collider region (12 spheres, 8 links) and the
    visual's `ClothColliderResourceID`;
  - `Version64` (1.0.0.10).

  The GR2s and DDS files are byte-identical.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.10; the other 37 entries are
  kept. Going back to 1.0.0.9 means deleting `art/cloth_collider.json` and
  rebuilding.
- **Numbers:** the user approved the 3 mm pad after the preview. The fit's
  mid-thigh point (40% down), the preview's movements and its 2 mm cloth margin are
  mine.
- **Questions for the in-game test,** HUM_F:
  1. Do the shoulder tails stay outside the arm when walking, running, fighting
     and casting? Where do they still go in?
  2. Do the tails still swing freely, or do they now look stuck to the arm?
  3. Do the thigh tails still hang as in 1.0.0.9: close down the leg, with no L?
  4. Any jitter where a tail rests on the arm?
- **In game** (the user, 2026-11-19, with a screenshot): "the shoulder ribbons stay
  outside the arms now. However, the leg ribbons still jut out." So the game
  honours a visual's own collider set, at least on the arms. The thigh tails stick
  out of their knot and drop. 1.0.0.11 (above) found the cause: the body's set.

## Dorothy ribbon droop, 1.0.0.9, deployed 2026-11-19

The user on 1.0.0.8, in game: "They animate quite well, but the leg ribbons stick
out slightly like an upside down "L" which looks awkard. they need to droop
naturally. also the shoudler ribbons are falling inside the shoulders. They need
to flow naturally over the shoulders." The cloth hangs each tail's free part
from where its pin ends, with nothing to stop it at the body. 1.0.0.8 pinned only
inside the knot (thigh: 5 mm, kicked 20° out; shoulder: 20 mm, on top of the
shoulder), so the free part fell from there. 1.0.0.9 lays the first part of each
tail on the body, pinned, and lets it go where a drop clears the body. Only the
tails changed; the boots are unchanged from 1.0.0.4.
- **Preview:** `tools/preview_dorothy_cloth.py` drops the tails under Blender's
  cloth, pinned and skinned as exported, with no colliders, and counts free
  vertices that settle more than 1 mm inside the body. Its idle arm angles are
  stand-ins; the game's are unknown. On 1.0.0.8 it reproduces the shoulders but
  shows the thigh "L" only faintly (Blender's cloth is probably softer than the
  game's), so the thigh fix rests on the authored shape having no outward corner.

  | Pose (free vertices inside the body, deepest) | 1.0.0.8 | 1.0.0.9 |
  | --- | --- | --- |
  | Shoulder, arms 76° below level | 232 of 280, 48.2 mm | 56 of 140, 6.4 mm |
  | Shoulder, arms 84° | 138, 47.8 mm | 0 (0.5 mm) |
  | Shoulder, arms 90° | 105, 45.9 mm | 0 |
  | Thigh, standing (tips off the skin, median) | 0 (25.2 mm) | 0 (20.2 mm) |
  | Thigh, walk, thigh forward | 88, 25.9 mm | 70, 26.3 mm |
- **Thigh tails** (`create_dorothy_stocking_bows.py`, `drape`): each lies on the
  stocking for 32 mm below the knot (the old settle length, ending 1.5 mm off),
  pinned. It then leaves along the stocking's own slope, with no kick, and turns
  toward plumb over 80 mm. As authored, the free part is 1.4–36.2 mm off the
  stocking (median 7.3), the tips 10.3 (front) and 24.6 mm (outer) off; 1.0.0.8's
  were 32 and 50.
- **Shoulder tails** (`create_dorothy_vest.py`, `drape`, `rise`): each drapes over
  the shoulder cap on 1.0.0.7's route for 85 mm, past the shoulder joint, pinned.
  The last 30 mm of that rise 8 mm off the arm, so the cloth starts its drop clear
  of an arm hanging slightly out from plumb. The free part carries on along the
  arm's line, leaned 4° off it: 7.6–32.2 mm off the skin (median 12.4). 65–80 mm of
  each tail is free (1.0.0.8: 130–145).
- **Cloth paint:** 380 free vertices, 460 pinned (1.0.0.8: 620 and 220).
- **Skin, UVs, textures:** as 1.0.0.8, rerun. Same topology, so the UV layout was
  kept face for face and the tail rows re-spaced. Pose check, 25 poses: identical to
  1.0.0.8. UV gate: 0 fail, no stretched islands, fill 58.7%. Re-baked: dye
  defaults moved by 0.002 or less, fold curves unchanged, one more single-texel
  height step each on the shorts and vest.
- **Export and build:** Ribbons mesh 840 vertices, 1,280 triangles, no FAIL on
  either mesh. The outfit visual bank is identical to 1.0.0.8's apart from the
  bounds. Divine's round trip keeps the Cloth flag and the paint (red 255 on 380,
  0 on 460). `Version64` decodes to 1.0.0.9; the module UUID is unchanged. 41 unit
  tests pass; the smoke test was not rerun (no conversion or package change).
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.9; the other 37 entries are
  kept. Going back to 1.0.0.8 means rebuilding from the workbench backup
  `dorothy-pre-droop.blend`.
- **Numbers:** the pin lengths, the 80 mm turn, the 8 mm rise and the 4° lean are
  mine, chosen from the preview, and await the in-game look.
- **In game** (the user, 2026-11-19): "This is looking very good but the shoulder
  ribbons will clip inside the arms when the character moves about." The thigh
  tails drew no complaint.
- **Why the arms** (found afterwards in the local game data, not yet tested): the
  game's cloth collides with bone capsules, and the HUM_F body's set has none on
  the arms (`windows-workflow.md`, cloth colliders). So the arm can pass through a
  shoulder tail whenever it moves into it.
- **Questions for the in-game test,** HUM_F:
  1. Do the thigh tails hang down from the leg, with no "L" at the knot?
  2. Do the shoulder tails show over the shoulder and down the outside of the arm,
     standing and walking? Where do they still go into the arm?
  3. Is there still enough swing, especially at the shoulders?

## Dorothy cloth ribbons, 1.0.0.8, deployed 2026-11-19

On 1.0.0.7 the user said the bows' tails were "plastered to the legs and arms" and
should float free. They pointed to the Deathstalker outfit in Tasha's Cauldron
Outfits, studied in `third-party-mod-study.md`, and chose cloth physics over rigid
free-hanging tails. The fallback, if the cloth fails in game, is rigid tails on
these same weights. The boots are unchanged from 1.0.0.4.
- **Mesh:** each tail leaves its knot and hangs off the surface
  (`meshlib.hang_ribbon`, `HANG` in the two create scripts).
  - Thigh tails: 6.2–59.7 mm off the stocking (median 24.3). Shoulder tails:
    3.7–24.1 mm off the skin (median 13.2), at least 13.6 mm off the vest.
  - The V-notched tips no longer fold: the notch now tapers in over the last
    2 × notch of the tail. Since 1.0.0.5 the notch had reached past the row
    before it.
  - Same topology, so the 1.0.0.7 UV layout was kept face for face. The tails'
    rows were then re-spaced along their islands
    (`tools/retarget_dorothy_tail_uvs.py`).
  - 15 pieces, 54,388 triangles, as 1.0.0.7.
- **Skin:**
  - Thigh tails take their knot's weights (left: Hip_L_Twist_02 0.617,
    Twist_01 0.221, Hip_L 0.162), so a tail moves as one piece with its bow.
  - Shoulder tails keep 1.0.0.7's method: the nearer of the arm and the vest,
    smoothed along the tail.
  - Only the tails' weights changed.
- **Checks:**
  - Pose check, 25 poses, against 1.0.0.7: crouch thigh-bow × stocking crossings
    26 → 0, kneel 68 → 24. The 24 left are the bow's band at the back of the
    thigh, where the calf folds into it; none are tails. Every other pose is
    identical, and no bow crosses the body in any pose.
  - UV gate: 0 fail. Stretched islands went from one to none: 1.0.0.7's thigh
    tail tip, at 3.02, is gone.
- **Textures:** re-baked for the new AO. The dye defaults moved by 0.0035 or
  less, and the fold curves are unchanged.
- **Export:** the tails (DOR_Region 4 of both bows) leave the joined mesh for a
  second skinned mesh, `HUM_F_ARM_DorothyOutfit_Ribbons`: 840 vertices, 1,280
  triangles, on the same material.
  - It is flagged Cloth, and its `COLOR_0` (only that mesh has one) is red 1 on
    620 free vertices and 0 on 220 pinned in the knots. Green and blue are 0,
    alpha 1.
  - `check_garment` reports no FAIL on either mesh. The cloth check finds all 8
    tails pinned.
  - Divine keeps both meshes, the Cloth flag and the paint through GLB → GR2 →
    glTF and DAE.
- **Build:** `outfit.py build dorothy` succeeds.
  - The outfit visual lists `HUM_F_ARM_DorothyOutfit_Body.…_Body.0` and
    `….HUM_F_ARM_DorothyOutfit_Ribbons.1`, and maps the second in a
    `ClothProxyMapping`. This is the Deathstalker's form.
  - The physics template is inherited from `ARM_Camp_Body`, the same parent as
    the Deathstalker's.
  - `Version64` decodes to 1.0.0.8. The module UUID, the three root-template
    UUIDs and the `outfit.json` files are unchanged.
  - 41 unit tests and the smoke test pass.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.8; the other 37 entries are
  kept. The deploy keeps only the first-ever backups (`*.pre-outfits`), so going
  back to 1.0.0.7 means rebuilding from commit 0b013e0.
- **Open risk:** no body colliders were found in the local vanilla data, so the
  free tails may swing through the leg or arm. Corrected later: the colliders are
  in the body banks, not the armour bank searched then, and HUM_F's covers the legs
  and torso but not the arms (Dorothy 1.0.0.9).
- **In game** (the user, 2026-11-19): "They animate quite well", but the thigh
  tails stick out like an upside-down "L" and the shoulder tails fall inside the
  shoulders. Fixed for 1.0.0.9 (above).
- **Questions for the in-game test,** HUM_F (as asked):
  1. Do the tails hang and swing, walking, running and turning? Or are they
     rigid, stretched or missing?
  2. Do they pass through the leg or arm, and how badly?
  3. Do they settle after movement stops, or jitter?
  4. Do sitting, crouching and kneeling let the thigh tails fall rather than
     stick out?
  5. Any gap or seam where a tail leaves its knot?

## Dorothy shorts v4, 1.0.0.7, deployed 2026-11-19

On 1.0.0.6 the user said the shorts "still have an odd look" and pointed to
Skirbie's Dolphin Shorts as the model. They approved the v4 shorts on a preview copy
and asked for the vest and stockings to be fixed too, then a build. The method is in
outfit-art-workflow.md ("The shorts again (v4...)") and the skill's
`references/folds.md` §5. The boots are unchanged from 1.0.0.4.
- **Mesh:** the shorts are the 1.0.0.5 shell again (`MESH_FOLDS = False`), 8,168
  triangles, with 1.0.0.5's skin smoothing. The other pieces keep 1.0.0.6's mesh
  folds (vest armholes, gathered frill and corset lace, the welt's pull at the
  garter clip). 15 pieces, 54,388 triangles; 1.0.0.6 had 59,124, the 4,736 more
  being the shorts' fold mesh.
- **Textures:**
  - Shorts: soft compression folds 48 mm apart, drag folds fanning from the crotch,
    and wrinkles everywhere. Against the Dolphin's NM (`nm_bands.py`): front fold
    tilt 8.6° mean, 15.2° p90, 51% over 8°, heights −2.3 to +2.6 mm (Dolphin
    8.3°, 15.9°, 44%, −2.4 to +2.1); back 2.9° mean, 5.9° p90, −0.8 to +0.9 mm
    (Dolphin 3.2°, 6.5°, −0.65 to +0.76).
  - Stockings and vest: v3's creases with the same spacing, depth, bias and tone,
    now drawn from the two nearest curves. Fold-only tilt on the same texels:
    stockings 12.6° → 12.7°, vest 12.0° → 11.6°.
  - Height steps (`texlib.height_steps`) in the fold regions: one stray texel
    each. On the shorts it comes from the drag fan or the wrinkles, and on the
    stockings from a crease (1.0.0.6: 148). On the vest it's a seam's, there
    with every fold layer off (1.0.0.6: 788).
  - No undyed texels, no dye default clipped.
- **Export:** the GLB has 29,980 vertices. 0 folded UV triangles, and
  `check_garment` in the export scene reports no FAIL. The WARNs are the same
  kinds as 1.0.0.5 and 1.0.0.6: UV overlap (mirrored halves), 2,028 triangles
  wound against their side, edge length, 2,637 faces facing the body.
- **Build:** `outfit.py build projects/dorothy` succeeds.
  - BM, NM, PM and MSK are 4096×4096 with 13 mips: BM is BC3 sRGB, NM DXT5, PM and
    MSK DXT1.
  - The three root-template UUIDs are unchanged.
  - `Version64` decodes to 1.0.0.7.
  - The `outfit.json` files are unchanged.
  - 37 unit tests pass.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.7; the other 37 entries are
  kept (one more than at 1.0.0.6, added outside the deploy).
- **In game, 2026-11-19:** the user said "the shorts look good now" and found them
  "far more natural than before". The plain shell with Dolphin-style NM folds is
  proven on HUM_F. The stockings, the vest and motion weren't commented on.
- **Known from the pose checks:** the shorts' clipping is identical to 1.0.0.5's in
  every pose (the 1.0.0.6 fold mesh's extra crossings at the hip crease are gone).
- **Questions for the in-game test,** HUM_F:
  1. Do the shorts now read like soft cloth: broad folds from the crotch toward
     the hips, nothing like contour lines at the hip crease?
  2. Are the back's folds faint enough, and does the seat still look smooth?
  3. Any thin hard lines anywhere on the shorts, stockings or vest?
  4. Do the stocking knee creases and vest armhole creases look as they did in
     1.0.0.6, or fainter?
  5. Do the folds hold up in motion: no swimming or shimmer walking and running?

## Dorothy fold pass, 1.0.0.6, deployed 2026-11-19

On 1.0.0.5 the user said "the design is far too smooth" and asked for creases where
the body bends. They chose folds in both the geometry and the textures. The clothes
were rebuilt through stages 3–7, with the user approving each stage. The method is
in outfit-art-workflow.md ("Folds where the body bends", and "The fold pass" under
skinning), and in the skill's `references/folds.md`. The boots are unchanged from
1.0.0.4.
- **Mesh:**
  - shorts folds at the hip crease and under the seat
  - vest armhole folds
  - the frill and corset lace gathered in flutes
  - the stocking welt pulled up 10 mm at the garter clip, with the garter riding it

  15 pieces, 59,124 triangles, up from 54,388.
- **Textures:** NM creases on the shorts, stocking knit and vest. The fold zones'
  mean tilt is 14.5°, 13.5° and 14.4°, against about 15° on the vanilla pants and 3°
  before. The garter clip's pull shows as ridges in the knit and as stretched holes
  in the welt. The texture report is clean: no undyed texels and no dye default
  clipped. The default colours moved by less than 1%.
- **Export:** the GLB has 37,958 vertices with 16-bit indices. 0 folded UV
  triangles, and `check_garment` in the export scene reports no FAIL. The WARNs are
  the same kinds as 1.0.0.5:
  - UV overlap: the mirrored halves share UVs
  - 2,028 one-off triangles wound against their side
  - edge length
  - 2,637 faces facing the body
- **Build:** `outfit.py build projects/dorothy` succeeds.
  - BM, NM, PM and MSK are 4096×4096 with 13 mips: BM is BC3 sRGB, NM DXT5, PM and
    MSK DXT1.
  - The three root-template UUIDs are unchanged.
  - `Version64` decodes to 1.0.0.6.
  - The `outfit.json` files are unchanged.
  - 37 unit tests pass.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.6; the other 36 entries are kept.
- **Known from the pose checks, accepted by the user:**
  - Sit, crouch and kneel cross more at the front hip crease than 1.0.0.5: sit
    260 → 442 self-crossings, 3.7 → 4.6 mm deep.
  - In sit and crouch the garter straps come within 0.4 mm of the body more often.
  - The fly placket crosses 5 times in leg-back and leg-side.
- **Questions for the in-game test,** HUM_F:
  1. Do the creases read at normal camera distance: the hip crease, under the seat,
     behind the knees and round the vest's armholes? Are they still too faint, or
     now too strong?
  2. Do they hold up in motion, with no swimming, stretching or shimmer when
     walking and running?
  3. Sitting and crouching: does the body or the garter strap show through the
     shorts' front hip crease more than in 1.0.0.5?
  4. Do the frill and corset lace read as gathered, and does the welt peak at the
     garter clip with pull lines below it?
  5. In close-ups, do the denim weave, stitching and embroidery still read over
     the folds?

## Dorothy clothes v2 textured (stages 6–9), 1.0.0.5, deployed 2026-11-18

The clothes were remodelled, skinned, unwrapped and textured to the references
(`projects/dorothy-outfit/review/stage1-redo-plan.md`; outfit-art-workflow.md,
"Dorothy clothes UVs" and "Dorothy clothes textures"). The boots are unchanged from
1.0.0.4.
- **Export:** 15 pieces, 54,388 triangles. The GLB has 35,738 vertices with 16-bit
  indices. 0 folded UV triangles, and `check_garment` in the export scene reports no
  FAIL. The WARNs are expected:
  - UV overlap: the mirrored halves share UVs
  - 2,032 one-off triangles wound against their side
  - edge length
  - 2,633 faces facing the body, as in the stage-3 piece checks
- **Build:** `outfit.py build projects/dorothy` succeeds. The clothes' BM, NM, PM and
  MSK are 4096×4096 with 13 mips: BM is BC3 sRGB with alpha, NM is DXT5, PM and MSK
  are DXT1. The material is `CHAR_BASE_AlphaTest_2S`, binds `MSKColor`, and holds
  five dye defaults: `Cloth_Primary` (denim), `Cloth_Secondary` (whites),
  `Accent_Color` (ribbons and embroidery), `Leather_Primary` (belt) and
  `Metal_Primary` (hardware). The three root-template UUIDs are unchanged.
- **Deploy:** deployed with BG3 closed. The installed pak's hash matches the build,
  and `modsettings.lsx` has one Dorothy entry at 1.0.0.5; the other 36 entries are kept.
- **Questions for the in-game test,** HUM_F:
  1. Are the clothes visible when worn, with no black, stretched or smeared patches,
     and the two halves matching at the centre seams?
  2. Do the lace eyelets, the scalloped edges and the stocking welt show as real
     holes? Is anything cut out that shouldn't be, or does anything that should be
     clear show as a solid sheet?
  3. Are the default colours blue denim, warm white, a brown belt, silver hardware
     and blue ribbons with darker blue embroidery?
  4. Does each of the five channels change on its own when dyed? Does the embroidery
     follow Accent_Color?
  5. Fit while walking, running, sitting and in combat, and the knees and shins
     hidden under the stockings.
  6. Is the detail (denim weave, stitching, embroidery, lace) still visible at
     normal camera distance?
- **In-game result (2026-11-18):** the user checked 1.0.0.5 in game and reported
  "everything looks pretty good", naming no problems. The six questions were not
  answered one by one. So this confirms, at the user's level of inspection:
  - the 4096 clothes set renders on HUM_F
  - the cut-out material, with alpha from this repo's BM
  - the default colours
  - the overall fit

  Not confirmed one by one: each dye channel changing on its own (above all
  `Accent_Color` on the embroidery), the cut-off threshold on soft alpha edges, and
  close-ups in a dialogue camera.

## Dorothy boots textured (stage 6), 1.0.0.4, deployed 2026-11-18

The boots now have real UVs (stage 5) and one 4096 texture set (stage 6), as
described in outfit-art-workflow.md ("Dorothy boots textures").
- **Export:** 40,801 triangles, unchanged. There are 0 UV triangles wound against
  their boot, and `check_garment` in the export scene reports no FAIL. The WARNs
  are expected:
  - UV overlap: the right boot shares the left boot's UVs
  - edge length
  - vertices inside the masked feet
  - the turned-in collar facing the body
- **Build:** `outfit.py build dorothy` succeeds. The boots' BM, NM, PM and MSK are
  4096×4096 with 13 mips:
  - BM: BC3 sRGB
  - NM: DXT5
  - PM and MSK: DXT1

  The material binds `MSKColor`, and its preset bank holds four dye defaults:
  `Leather_Primary` (upper, facings, lining), `Leather_Secondary` (sole, laces),
  `Leather_Tertiary` (sole stripe) and `Metal_Primary` (hardware).
- **Deploy:** the bundle was bumped to 1.0.0.4, rebuilt and deployed with BG3 closed.
  The installed pak's hash matches the build, and `modsettings.lsx` has one Dorothy
  entry at 1.0.0.4. The clothes are unchanged.
- **Questions for the in-game test,** HUM_F:
  1. Do the boots show the leather grain, stitching, rope bead, stripe and lug
     texture, with no black, stretched or smeared patches on either boot?
  2. Is the default colour brown leather, a darker sole and laces, a grey stripe and
     brass hardware?
  3. Does each of the four channels change on its own when dyed?
  4. Does the leather look polished or wet?
  5. Is the detail still visible at normal camera distance, not just close up?
- **Builder fix:** the cut-out check sampled the colour under clear alpha at a fixed
  stride. At 4096 that stride lands on the same 16 columns in every row, so it missed
  the boots' 160 px clear block and crashed. It now hops between clear texels; there
  is a unit test.
- **Not yet seen in game:**
  - 4096 textures from this repo
  - any MSK channel other than `Cloth_Secondary`
  - whether the dye defaults reproduce the review colours
  - how the glossy leather (mean roughness 0.33) reads under the game's lighting
  - dye swaps on the leather and metal channels
- **In-game result (2026-11-18):** the user said "the boots look great" and named no
  problems. That shows the 4096 set rendering, and the default colours and leather
  read acceptably to the user. The questions weren't answered one by one, and dye
  swaps per channel remain unchecked.

## Dorothy photo-matched boots, 1.0.0.3, deployed 2026-11-17

The boots were rebuilt to a combat-boot photo
(`projects/dorothy-boots/art/source/reference/combat-boot-style.webp`):
- a lugged platform sole with a welt band
- hooks on the top two rows
- side and heel straps, rivets and a pull tab

They were skinned and exported as one mesh with placeholder art: one flat colour per
piece, with no UVs or textures yet. The clothes are unchanged from 1.0.0.2.
- **Mesh:** 40,801 triangles. `check_garment` in the export scene reports no FAIL.
  The WARNs are placeholder UVs, edge length, vertices inside the masked feet, and the
  turned-in collar facing the body.
- **Blender pose tests,** 17 poses: no boot point is inside, or crosses, the visible
  leg or the stocking. The upper and the lace facings or heel strap cross at the
  instep crease and behind the ankle in deep ankle bends (outfit-art-workflow.md,
  "A platform boot shifts every height").
- **Build:** the pak has both items' visual, material and texture banks. Module
  version 1.0.0.3.
- **Questions for the in-game test,** HUM_F:
  1. Is the boot visible, at the right height, with the foot fully hidden?
  2. Does the stocking cuff stay inside the shaft, with no skin gap between the
     stocking and the collar when walking, running, sitting and in combat?
  3. Are the facings and heel strap clean in walk and run? The pose tests flag them
     only in deep bends.
  4. Does the open arch under the platform show anything it shouldn't?
- **User report, 2026-11-18:** "those boots look fantastic in game". No problems
  reported. The four questions above weren't answered one by one.

## Dorothy mask test, 2026-11-16

**Result:** the stocking foot shows under the Dorothy boots, so `Pants` did not
hide the G = 20 vertices. The likely cause is the shader:
- Vanilla trousers that boots hide use VertCut shaders. `HUM_F_ARM_Barbarian_A_Pants`
  uses `CHAR_BASE_AlphaTest_2S_VertCut_VT`.
- 88 of the 95 HUM_F Body visuals with `SupportsVertexColorMask` True (counting
  those whose material is in the armour bank) use a VertCut shader.
- Dorothy's clothes use `CHAR_BASE_AlphaTest_2S`, which isn't one.
- The only VertCut shaders without virtual textures are `CHAR_BASE_VertCut` and
  `CHAR_BASE_SSS_VertCut`, both one-sided and without cut-out alpha.

Questions 2–4 below have no report yet.

**Fix, built as 1.0.0.2 on 2026-11-17 (not yet deployed or seen in game):** the
stockings are footless, and the boots keep their block heel and open arch. This
follows the Phantom of Ruins boots (third-party-mod-study.md): legwear ends inside
the boot's shaft, so nothing worn is under the boot and nothing needs hiding.
- The stocking's tube ends at z 0.088 with a 12 mm ankle cuff and a rolled lower
  edge. That is 7 mm below the lowest shins vertex, inside the boots' shaft.
- The clothes mask the underwear set, `knees` and `shins`. The feet show without
  boots. The boots mask `feet` only. No mesh carries COLOR_0, and the clothes no
  longer set `SupportsVertexColorMask`.
- Pose tests, boots on: no boot point is inside the bare leg or the stocking, and
  nothing crosses either, in 18 poses. Clothes alone: the cuff's fold stays at
  least 2.4 mm below the hidden shins' edge along the shin in every pose, so no gap
  opens. In ankle bends of 20° or more, the foot touches the roll's underside and
  the turned-in lip, never the outer wall.
- Superseded on the way, neither deployed: a wedge sole like Serenity's built from
  ground to insole line, and before that a fill closing the arch under the block
  heel. Both enclosed the stocking foot. The user didn't want the separate heel to
  look filled, then chose the footless stocking and the block heel instead.

Deployed the `Dorothy` bundle 1.0.0.1 to test hiding garments with vertex
colours before UVs and textures. The art is a placeholder. `tools/export_dorothy.py`
squeezes each piece's UVs into its own flat-coloured tile and writes flat BM/NM/PM
maps. Both items use `CHAR_BASE_AlphaTest_2S`.

- **Clothes (`DorothyOutfit`):**
  - `SupportsVertexColorMask` True, through the new `vertex_color_mask` field in
    `art/material.json`.
  - COLOR_0 is black, except on the stocking vertices below z 0.117, which carry
    G = 20, the code vanilla trousers use under boots.
  - Masks the underwear set, `knees`, `shins` and `feet`.
- **Boots (`DorothyBoots`):** mask `feet` and `Pants`.
- **Checked before deploying:**
  - The built visual banks carry these flags and slots.
  - Divine's read-back of the clothes GR2 has COLOR_0 with 2,002 vertices at
    G = 20, the rest black and alpha 1.
- **Questions for the in-game test:**
  1. Does `Pants` hide G = 20 vertices with this non-VertCut, two-sided cut-out
     shader? With the Dorothy boots on, the stocking foot below the collar should
     vanish, so nothing pokes through the open shank or the heel.
  2. Does the same happen under vanilla boots, which also mask `Pants`?
  3. Without boots, does the whole stocking foot show?
  4. Are the body's knees, shins and feet and the underwear hidden under the
     clothes, with the bare thigh band and midriff still showing?

## Parent race map in generated root templates, 2026-11-15

Generated root templates for outfits with custom meshes now copy the parent's
complete `Equipment > Visuals` race map and its `ParentRace` entries. Before, they
listed only the fitted bodies. Toolkit mods and vanilla templates carry the full map,
so the old builder relied on an unverified per-race fallback to the parent. See
[the workflow](windows-workflow.md#race-map-in-the-generated-root-template).

- `python outfit.py reference --root-templates` is new. Its output was byte-identical
  to the existing `reference/game/RootTemplates.lsx`: 15,188 templates from
  Shared.pak's `_merged.lsf`.
- All nine preset parents resolve to their own map: 10–16 races, with HUM_F
  replaced and every other entry copied. SharedDev, Gustav, GustavDev, Honour and
  GustavX redefine none of them, and HotFix9/10 contain no root templates.
- 39 unit tests pass. A synthetic RootTemplates fixture covers four things:
  - order and multi-visual entries are kept, and only fitted entries change
  - the walk up `ParentTemplateId` finds the nearest map
  - appended races, and a fitted race's ParentRace redirect being dropped
  - a missing extract, missing parent, cycle, duplicate, malformed GUID or chain
    without a map each fails clearly, and `src/` is left untouched
- `python tools/smoke_test.py` passes. It now reads the packed root template back
  from compiled LSF: 14 races from `ARM_Camp_Body`, HUM_F/HUM_M replaced and four
  ParentRace entries kept.
- A source-only build of the Primal Furs bundle in a scratch worktree matches its
  previous output in every file except the outfit's root template. That template
  gained the 13 unfitted camp-body races and four ParentRace entries, and lost
  nothing: 157 lines added, none removed. Module, template, visual, material and
  texture UUIDs and localization handles are unchanged. Boots have no mesh yet and
  still inherit the parent whole.

Nothing was deployed and the game profile was not touched. Still to check in game:
an unfitted race wearing a HUM_F-only outfit should show the parent's vanilla look,
not nothing. Try a dwarf, a human male (HUM_M), and a githyanki in camp clothes,
whose ParentRace disables the human fallback.

## Y2K Street Outfit: cargo jeans and sneakers 1.0.0.2 (2026-11-24)

Camp shoes item (`ARM_Camp_Shoes`), HUM_F: jeans and sneakers as two skinned meshes in one GR2 (63,483 and 45,807 vertices, 16-bit
indices; 198,484 triangles, no LODs), one 4096 set on `CHAR_BASE_AlphaTest_2S`. Deployed with BG3 closed; the pak matched the build.

- The user, in game: "dude, that looks freaking AMAZING" and "what you have generated looks absolutely perfect".
- So a non-cloth second mesh draws in game as Derethee's cloth mesh does, and an item of 198,484 triangles draws.
- Not confirmed one by one: run, sprint, sit and crouch; each dye channel; skin at the hem; other races.
- Earlier, test build 1.0.0.1: trousers draw from the camp shoes slot, and the slot's masks hide the legs.

## Y2K Street Outfit: the tee, and the badge, 1.0.0.4 (2026-11-24)

The cropped tee joins the bundle: camp body item (`ARM_Camp_Body`), HUM_F, one skinned mesh of 20,632 vertices (39,520 triangles, no LODs), one 4096 set,
whole, unmirrored UVs, `CHAR_BASE_AlphaTest_2S`, one dye channel (`Cloth_Secondary`, the sneakers' soles' channel), masks Underwear_Bra and Nipple Covers. The build also
carries the Natural 20 badge on the jeans (1.0.0.3, never deployed on its own). Deployed with BG3 closed; the installed pak matches the build.

- The user, in game, given the list below: "I don't see a damn thing wrong with any of it. Looks great." Then, retracted the same day: "I think the tee's texture looks a little on the rough side." The tee's surface is open again; the jeans, sneakers and badge stand.
- The list: the tee's fit and movement, skin or underwear showing, close-up in a dialogue; the dye on tee and soles together; the badge's reading direction; which of `game-brightness.png` A or B their game matches.
- Not answered separately: the brightness A/B (so `texconv`'s linear BM stays as it is), single poses, other races.
- So folds read off a reference sheet by shape-from-shading (plan §23) hold up in game, and an unmirrored top with a whole-garment normal map has no visible seam.

## Y2K Street Outfit: sunglasses and chain test build 1.0.0.6 (2026-11-24)

A crude Underwear-slot item (`--kind underwear`, HUM_F) of frame, chain and lenses, the lenses on a second material copied from the
vanilla monocle's (`glass_suffix`). Deployed with BG3 closed.

- The user, in game: "I honsetly could not see a difference between the two lens. The glasses, structurally, look good. but they are sitting off the character's face", and of the chain "it looks good, but I can see some kinks".
- So an item with two materials loads and draws, and an Underwear item shows with the camp body and camp shoes items. (This line also said the glasses follow the head. That was an inference, and wrong: see 1.0.0.7.)
- Asked again: "The lenses were transparent, but dark". So `glass_suffix` draws see-through glass in game. The painted difference between the two lenses (0.65 flat, 0.90 to 0.30) does not show at normal camera distance.

## Y2K Street Outfit: the real sunglasses and chain, 1.0.0.7 (2026-11-24, deployed: chain passed, glasses not attached)

Plan `projects/y2k/review/stage1-plan.md` sections 27-31. One Underwear-slot item, HUM_F, three meshes (frame, chain, lenses), 25,396 triangles; lenses on the glass material at alpha 0.80.
The installed pak matches the build; one entry for the module, at 1.0.0.7; 39 other entries kept.

- To check: the lens colour and the eyes through it, a shadow of the lens on the face, the fit on the nose and ears, the chain in motion (kinks, skin contact), the metals, one dye on the item, the item alone and with the tee and jeans.

- The user, in game: "the chain looks great though. no problems there". So the rope chain, with weights averaged along its line, moves without kinks, and the three-mesh GR2 draws.
- The glasses: "they are floating and do not move with animations". A mesh on one bone came out of Divine without weights and without the Rigid flag, so the game left it at the rest pose. Fixed in build 1.0.0.8 (below).

## Y2K Street Outfit: 1.0.0.8, glasses bound to the head, the tee's jersey larger (2026-11-24, deployed: glasses and chain passed, tee too rough)

Plan sections 32-33. Frame and chain are one mesh; the lenses have a second bone on one hidden vertex, so both meshes are skinned (flags 16, read with LSLib). The tee: jersey at three times the scan, flatter folds, no fine crinkle, roughness 0.92.
The installed pak matches the build; one entry for the module, at 1.0.0.8; 39 other entries kept.

- To check: the glasses follow the head and sit on the nose and ears; the lens colour and the eyes through it, a shadow of the lens on the face; the metals; one dye on the item; the tee's surface at normal distance and close up.

- The user, in game: "The glasses and chain are perfect. Well done. I'm still not liking the tee texture. It's too rough looking".
- So a frame and chain as one skinned mesh and a lens mesh with one hidden second-bone vertex follow the head, and the see-through lenses, the metals and the fit pass. Single items of the list (the dye, the lens's shadow, a dialogue) were not answered one by one.
- The tee's grain is the cotton scan's uneven yarn (plan section 34).

## Y2K Street Outfit: 1.0.0.9, the tee's knit drawn instead of scanned (2026-11-24, deployed, passed in game)

Plan section 34, option A: a drawn jersey (wales 1.3 mm, tilt 3.5 degrees, every stitch alike), folds blurred by 1.6 mm, no scan. Only the tee's BM, NM, PM and default colour changed.
The installed pak matches the build; one entry for the module, at 1.0.0.9; 39 other entries kept.

- The user, in game: "I think A looks good. If we could add just a touch of roughness that might be perfect but this is good enough if you don't think it's worth tweaking further".
- So a knit drawn with every stitch alike reads as cloth where the scan read as leather, at roughness 0.92, and folds recovered from a picture are kept after a 1.6 mm blur.

## Y2K Street Outfit: 1.0.0.10 and 1.0.0.11, the tee's knit a touch stronger (2026-11-24, 1.0.0.11 passed in game)

Plan section 35, A+: wales 1.6 mm at 4.0 degrees (1.0.0.9: 1.3 mm at 3.5). Only the tee's BM and NM changed. The installed pak matches the build; one entry for the module, at 1.0.0.10; 39 other entries kept.

- 1.0.0.11, A++: wales 1.6 mm at 5.0 degrees, on the user's "Let's try A++". Only the tee's NM changed. The installed pak matches the build; one entry for the module, at 1.0.0.11; 39 other entries kept.

- The user, in game: "keep A++ and move on to the release work" (1.0.0.11). Nothing was said about 1.0.0.10. The outfit's look is accepted on the user's HUM_F character; other races and dyes were not answered one by one.

## Y2K Street Outfit: 1.0.0.12, icons and the purse (2026-11-24, deployed, passed in game)

Plan section 37. Four custom icons and a container, "Y2K Street Purse", which replaces the three loose items in the Tutorial Chest. Meshes, materials and textures are unchanged from 1.0.0.11.

- In game 2026-11-25 (in 1.0.0.14 and 1.0.0.16): "yes that looks perfect" (the handbag), "all icons look right in game".
- Asked to check: the four icons in the inventory, tooltip and controller views; the purse's name and text; opening it gives the three items.
- The installed pak matches the build; one entry for the module, at 1.0.0.12; 39 other entries kept.

## Y2K Street Outfit: 1.0.0.13, slimmer jeans (2026-11-25, deployed, passed in game)

Plan section 39. The jeans' legs are warped slimmer (one leg 826 to 644 mm round the calf, straight from the thigh down) on the user's pick, mock-up B. Topology, UVs, weights and textures unchanged; against 1.0.0.12 the pak differs in the jeans' mesh, its bounds and the version.

- Deployed 2026-11-25 with BG3 closed: the installed pak matches the build, one `modsettings.lsx` entry at 1.0.0.13, 39 other entries.
- In game 2026-11-25 (seen in 1.0.0.14): "yes that looks perfect, the jean revision too".
- Asked to check: the outline standing and walking, the hem's stack over the sneakers, the cargo pockets at the back of the knee when she runs, the weave on the calf.

## Y2K Street Outfit: 1.0.0.14, "Y2K Street Handbag" and its own slot frame (2026-11-25, deployed, passed in game)

Plan section 40. The container's name and text, and a dusty pink frame in place of the game's green one: the bag has no rarity now, and the builder draws the frame into its slot icons (`loot.json` `icon_frame`). Meshes, materials and textures unchanged.

- Deployed 2026-11-25 with BG3 closed: the installed pak matches the build, one `modsettings.lsx` entry at 1.0.0.14, 39 other entries.
- In game 2026-11-25: "yes that looks perfect".
- Asked to check: the bag's name and text, the pink frame in the inventory and in the Tutorial Chest, the tooltip without a frame, a bag already in a save.

## Y2K Street Outfit: 1.0.0.15, no rarity on the items (2026-11-25, deployed, passed in game)

Plan section 41. The tee, jeans and accessories go from Uncommon to Common (`rarity` in each `outfit.json`), so their slots have no green frame. Against 1.0.0.14 the pak differs in those three lines of `Armor.txt` and the version.

- Deployed 2026-11-25 with BG3 closed: the installed pak matches the build, one `modsettings.lsx` entry at 1.0.0.15, 39 other entries.
- In game 2026-11-25: "all icons look right in game".
- Asked to check: no coloured frame on the three icons (inventory, equipment slots, the open handbag), names in the plain colour with no "Uncommon".

## Derethee 1.1.0.25 and Aerobics 1.0.0.24: no rarity, pink bag frame, trimmed tooltips (2026-11-25, Publish Local 1.1.0.26 and 1.0.0.25, icons passed in game)

The six items' `outfit.json` say Common, and the builder gives no container a rarity, so both outfits' icons lose the green frame at their next update. Checked: the generated stats (85 tests pass). The user then asked for it now: "take care of the Aerobics Instructor and Derethee rarity highlighting issues. I want these all to be consistent with the new Y2K Outfit".

- **Bags:** the handbag's dusty pink frame (`icon_frame` `#CE84A2`) on the Derethee Bag and the Aerobics Instructor Bag.
- **Built** 1.1.0.25 and 1.0.0.24 with the builder as the Y2K work left it. Against the installed Publish Local paks (1.1.0.23, 1.0.0.23) only these differ: four texts, three lines of `Armor.txt`, one of `Object.txt`, the bag's sheet cell and two controller icons, the version, and what Publish Local always changes. Every GR2, texture, bank, template and race map is the same.
- **Synced** 2026-11-25 with BG3 and the Toolkit closed; a second dry run finds nothing to change; mod.io handles 6541643 and 6549683 kept; `Data/Editor/Mods` holds no stats copy of either. Backups `projects/aerobics/toolkit-backup/20261125-085649`, `projects/dorothy/toolkit-backup/20261125-085650`.

Their eight tooltip texts (six items, two bags) are cut to what the item is, under the same handles.

- **Publish Local** by the user 2026-11-25: Derethee 1.1.0.26 (MD5 1e77f9ad…) and Aerobics 1.0.0.25 (MD5 c06328c6…), audited against the builds: no top-level `.loca`, a re-saved `GUI/metadata.lsf` and `meta.lsx`; the other 71 and 58 files the same.
- **Profile** raised for both with BG3 and the Toolkit closed (four lines; 41 entries as before). Backups `projects/dorothy/dist/deployment-backups/20261125-090335`, `projects/aerobics/dist/deployment-backups/20261125-090335`.
- In game 2026-11-25: "all icons look right in game". The tooltip texts weren't mentioned.
- Asked to check: the tooltips; no coloured frame on the items, the pink frame on the bags; names in the plain colour with no "Uncommon".

## Y2K Street Outfit: 1.0.0.16, tooltips say only what the item is (2026-11-25, deployed; icons passed in game, tooltip texts not mentioned)

Plan section 42. The four tooltip texts lose body types and slots (the user's rule). Against 1.0.0.15 the pak differs in those texts and the version.

- Deployed 2026-11-25 with BG3 closed: the installed pak matches the build, one `modsettings.lsx` entry at 1.0.0.16, 39 other entries.
- To check in game: the four tooltips.

## Y2K Street Outfit: thumbnail, 1.0.0.21 (2026-11-25, Publish Local 1.0.0.22 installed)

- **What:** `art/modio/Y2KStreetOutfit-items-1920x1080.png` (1920 x 1080, 2,368,827 bytes, MD5 50f7dad7ab9cf90c1a6e6467bb3da6b9, sRGB, no metadata), the standard format (example character beside each named item), ships as `Mods/<Folder>/mod_publish_logo.png` and goes to `Projects/<Folder>/thumbnail.png`.
- **Read back from the pak:** the logo is byte for byte the source; against 1.0.0.19 the other 63 files have the same content, apart from the version. 87 unit tests pass.
- **Synced** with BG3 and the Toolkit closed: 63 files match on the second dry run, backup `projects/y2k/toolkit-backup/20261125-105418`.
- **Publish Local 1.0.0.22** by the user 2026-11-25 (52,407,942 bytes, MD5 7b1871d34f82832558f83e89f007916f), audited against the build: 63 files, ours less the top-level `.loca`; `GUI/metadata.lsf` re-saved with the same content, and `meta.lsx`; the other 61 the same, the logo among them. The meta has the two `Script` entries, `PublishHandle` 0 and the previous pak's `FileSize` (50,030,049), as always.
- **Profile entry raised** (MD5 and Version64 of the one Y2K entry) with BG3 and the Toolkit closed; the other 39 unchanged. Backup: `projects/y2k/dist/deployment-backups/20261125-110046`.
- **Races:** the user looked at elf, half-elf, drow, tiefling and human females in game: "I have looked at elf, half-elf, and drow. I need to check tiefling", then "tieflig and human check out find for Y2k" (2026-11-25; 1.0.0.22 is the installed build). The tiefling was asked to be checked for the tail with the jeans, the glasses beside the horns, and the Underwear-slot item showing; the answer covers them together, without naming each.
- **Dyes:** every piece takes dyes except the lenses: "yes what you stated about the dyes is correct" (the user, 2026-11-25, asked whether they had been tried in game).
- **Not seen yet:** the image on mod.io and in the Mod Manager; the user has not said how it looks in the Toolkit. Record: `projects/y2k/review/stage1-plan.md` §46.

## Y2K Street Outfit: distance versions, 1.0.0.19 (2026-11-25, Publish Local 1.0.0.20 passed in game)

- **What:** each item's GR2 holds its close-up meshes as before and three further levels from 6, 12 and 25 m, in the vanilla form (`windows-workflow.md`, "Distance versions"). Whole outfit: 263,400, 71,067, 35,312 and 22,092 triangles.
- **Read back from the pak:** all 20 `Objects` entries with the right level and material, the lens levels on the glass material; LOD, LODDistance (6, 12, 25, 0) and mesh order kept by Divine. Against the last build only the three GR2s, the three visual banks and the version differ; every other file has the same content.
- **In game:** "everything looks right in game" (the user, 2026-11-25), checked against the switches at 6, 12 and 25 m standing and running, the close-up look, and the handbag, icons and tooltips on fresh Tutorial Chest items. So a visual with LOD meshes, glass ones included, loads, draws at every distance and shows no jump.
- **Not proven:** that the game switches levels on a mod's visual, and where with its own camera. Versions that blend well and versions that are ignored look the same; a build with each version in its own colour would tell.
- **Publish Local 1.0.0.20** by the user 2026-11-25 (50,030,049 bytes, MD5 58ef974184966e54234b722c2cbd5ae9), audited against the build: 62 files, ours less the top-level `.loca`; `GUI/metadata.lsf` re-saved with the same 32 entries, and `meta.lsx`; the other 60 the same. The meta has the two `Script` entries and no TargetModes.
- **Profile entry raised** (MD5 and Version64 of the one Y2K entry) with BG3 and the Toolkit closed; the other 39 unchanged. Backup: `projects/y2k/dist/deployment-backups/20261125-102925`.
- 87 unit tests and the smoke test pass. Record: `projects/y2k/review/stage1-plan.md` §45.

## Y2K Street Outfit: Toolkit identity, 1.0.0.17 (2026-11-25, passed in game as 1.0.0.20)

Plan section 44. The user created the Toolkit project `Y2KStreetOutfit` on 2026-11-25. The Toolkit named the module folder
`Y2KStreetOutfit_44f8fd07-4883-d39c-5fd3-44f6b93a9ab1` and gave it module UUID `44f8fd07-4883-d39c-5fd3-44f6b93a9ab1` (project UUID
`d1316f4e-94d4-a294-4c75-21278f2ba14a`). The bundle adopted both, as the other outfits did. The earlier UUID,
`7176ccbc-04b7-4256-81b7-f9ced1fb0b32`, is retired; never reuse it.

- **Build 1.0.0.17:** 63 files, the banks in `Content/[PAK]_Y2KStreetOutfit`. With the name and the ID normalised, 62 files equal the installed 1.0.0.16's and `meta.lsx` differs in the version and the description. No file names the old folder or UUID. 85 unit tests pass.
- **Description:** 251 characters, over the mod.io summary's 250, found during the sync. "streetwear" became "street" (247), and the build was repeated at 1.0.0.17, which was never installed or published.
- **Retired:** the 1.0.0.16 pak is in `projects/y2k/dist/retired/`.
- **Toolkit sync:** 61 new files and the merged `meta.lsx`, applied with BG3 and the Toolkit closed, then again for the description (17 re-encoded LSF files and `meta.lsx`). A last dry run finds all 61 matching. Against the Toolkit's own `meta.lsx` only the name, author, description and Version64 changed; its PublishVersion and GustavX MD5 are kept. Backups: `projects/y2k/toolkit-backup/20261125-091103` (the Toolkit's original) and `20261125-091152`.
- **Publish Local 1.0.0.18** by the user 2026-11-25 (47,290,271 bytes, MD5 843aa351e6b01b12c1b3f15c6e976bd5), audited against the build: 62 files, ours less the top-level `.loca`; a re-saved `GUI/metadata.lsf` and `meta.lsx`; the other 60 the same. The meta has the two `Script` entries and no TargetModes.
- **Installed for testing** with BG3 and the Toolkit closed. `Y2KStreetOutfit.pak` (1.0.0.16) and its `.pak.pre-outfits` copy were moved, not deleted, to `projects/y2k/dist/deployment-backups/20261125-091430/`, with the profile as it was. In `modsettings.lsx` the old entry was replaced in place (folder, UUID, MD5, version); the other 40 are unchanged, 41 in total, and the file parses. The Mods folder holds one Y2K pak. Saves holding the old module's items will show them missing.
- **To check in game,** with fresh items from the Tutorial Chest: the mod loads, the handbag and all three items work as before, the see-through lenses, the icons and the tooltips.
- **No thumbnail yet:** `projects/y2k/art/modio/` is empty. Publish Local doesn't need one; Publish does.
- **Stats editor copy:** not written, as for the others.

## Sock Hop rough test: 1.0.0.1 (2026-11-25; skirt B1 and the lower leg passed), 1.0.0.2 (more clipping, B4 distorted), 1.0.0.3 (yellow passed but for its rear), 1.0.0.4 (a bustle), 1.0.0.5 (passed: "everything looks great right now") 1.0.0.6 (damping force 5 and 15: barely a difference seen) 1.0.0.7 (blue at 50: no difference seen) 1.0.0.8 (blue at the game's stiffest pair: stiffer, picked) 1.0.0.9 (blue 500 / 500) and 1.0.0.10 (blue's damping .10: "B9 Blue is it")

Block-outs, not art (`tools/create_sock_hop_test.py`): how a full flared skirt should move, and how a heeled shoe with a new lower leg
looks. 1.0.0.1 held five skirts (A and C skinned, B1 simulated directly, B2 and B3 dense on a coarse proxy) and a pair of heels.

- **Deployed 2026-11-25** with BG3 closed: the installed pak matches the build, 40 to 41 mods, the old entries and their order unchanged. 93
  unit tests and the smoke test pass. Not committed.
- **In game (the user, on an elf):** "I like Test B1 the most. Movement looks perfect and natural. I noticed when kneelig there is some
  clipping of the leg through the side. Lower leg looks great."
  - So `ClothParams` on a directly simulated mesh (spring 100, stiffness frequency 100, damping 0.015, linear stiffness 5) and a
    `skin_suffix` mesh work in game. A, B2, B3 and C, the heels' walk, the hands and sitting weren't mentioned, so they haven't passed.
- **The clipping:** the screenshot is the sneak pose, and the patch is the raised leg's outer buttock. The vanilla cloth colliders leave it
  8 mm bare there, and more in deeper crouches (handbook, 2026-11-25). Rendered beside the screenshot, the bare skin is in the same place.
- **1.0.0.2** (702,946 bytes, MD5 a4b4698c5788262b56af6b001f118361) adds one capsule a side, fitted to cover the hips by 3 mm or more
  in all 17 animations tried (the tool and its data are deleted since). It keeps B1 with that fix and adds B4, a
  dense skirt (5,289 vertices, 10,240 triangles) moved by B1's own mesh and settings. The other four skirts are gone. Read back from the
  built GR2s: B1 969 vertices and 896 particles; B4's table has 4,773 rows on 896 particles.
- **1.0.0.2 deployed 2026-11-25** on the user's word with BG3 closed: the installed pak matches the build; 41 mods before and after, and in
  `modsettings.lsx` only the Sock Hop entry's version changed.
- **1.0.0.2 in game (the user, with a screenshot of the green skirt):** "The physics of the yellow dress look perfect, but there is now more
  clipping when running and sneak walking. When regular running the model's thigh and butt cheeks are clipping through occasionally. The
  green dress is distorted looking".
  - The clipping: the cause isn't known. The calibrated solver doesn't reproduce it (handbook, 2026-11-25); the added capsules are out.
  - The green skirt: the table's rows were in vertex order; the game reads them by its own order (handbook, 2026-11-25).
- **The user's suggestion** after the first 1.0.0.3 build: "You can look at other dresses in the eternal queen mod or even the wavemother dress in
  Vanilla as a reference? These have flowing movements." Found: the skin's own weights, graded paint, no colliders of their own (handbook, 2026-11-25). D and E follow them.
- **1.0.0.3 built 2026-11-25** (`dist/SockHopOutfit.pak`, 1,583,856 bytes, SHA-256 1f6f449ed66813e7...). Yellow B1 and green B4 keep their weights, paint and settings. Blue D
  and red E are dense skirts (5,289 vertices) on a proxy of 969, 784 particles, with the skin's weights and paint graded z 1.10-0.86: D has Robe_D's settings (spring 50, stiffness
  frequency 200, damping 0.04), E the Wavemother's (25, 200, 0.025). The capsules are gone: 10 spheres, arms and hands. All four skirts hide `Thighs` and bring a thigh skin piece (414 vertices, 648 triangles) and white bloomers (779
  vertices, 1,222 triangles) whose weights lean on the thigh. Under the game's colliders over 17 animations: the thigh piece 18 mm or more; the bloomers 7 mm
  or more at z 0.74-1.06 except in the ground sit (-3 mm at a few vertices in front), and 5 mm or more at the waist. B4's table is in the game's order.
- **Read back from the 1.0.0.3 pak:** Version64 is 1.0.0.3; every row's first particle is the nearest one to the vertex the row is for
  (4,773 rows and 896 particles on B4; 3,612 and 784 on D and E); the `_Skin` meshes carry the body's skin material; the skirts' mask is `Thighs`. 94 unit tests and the smoke
  test pass. Posed renders (rest, run, sneak, jump, ground sit) show the bloomers whole and no skin through them.
- **1.0.0.3 deployed 2026-11-25** on the user's word with BG3 closed: the installed pak matches the build; 41 mods before and after, and in
  `modsettings.lsx` only the Sock Hop entry's version changed.
- **1.0.0.3 in game (the user, with a screenshot of yellow's rear ringed):** "all show clipping to some degree except for Yellow. Yellow looks about
  right, although it looks a bit raised/sticking out in the rear. But Yellow I can see no noticable clipping". Not mentioned: where the others clip,
  green's smoothness, the thigh skin's colour and joins, the heels, the hands.
  - The rear: the skirt is free from z 1.16, where its own shape lies up to 65 mm inside the body set's 16 cm ball at `Spine1_M` (handbook, 2026-11-25).
    The solver's standing render has the same shelf in the same place, 59 mm out.
- **1.0.0.4 built 2026-11-25** (`dist/SockHopOutfit.pak`, 838,860 bytes, SHA-256 699ddf07a694f783...). Yellow B1 with the rear pinned
  down to z 1.048 (65 particles); the pinned part and the belt take the skin's weights, and the pinned part stands 9 mm off the skin. Green B5 (84 columns, 1,445
  vertices) and blue B6 (112, 1,921) are the same skirt at finer meshes, simulated as drawn too, without proxies. B4, D and E are gone
  (project `sock-hop-test-e` deleted; `sock-hop-dress` and `sock-hop-test-d` keep their UUIDs and carry B5 and B6).
- **Checked before the game:** skinned over 17 animations, no skin through the pinned part and no skirt through the belt (1.0.0.3's weights: 4 mm in the
  sneak, and six skirt vertices through the belt). In the solver the rear's push-out is 10 mm standing and 15 or less in the loops but the sneak walk (21), from 59-62; yellow's
  hem swings 54 mm in the walk and 90 in the run, from 49 and 90. Read back from the pak: Version64 1.0.0.4, 10 spheres on each skirt, mask `Thighs`, spring
  100, the `_Skin` meshes on the body's skin material, no proxy tables. 94 unit tests and the smoke test pass; no image metadata.
- **1.0.0.4 deployed 2026-11-25** on the user's word with BG3 closed: the installed pak matches the build; 41 mods before and after, and in
  `modsettings.lsx` only the Sock Hop entry's version changed.
- **1.0.0.4 in game (the user, with a level side screenshot of yellow):** "I can't tell much of a difference between the 3. but they all have the same problem. see the
  clip above, it's jutting out sharply. the dress should flow smoothly down from the waste [waist]. the way it looks it makes it appear as if the character is
  wearing a bustle or something". Not mentioned: clipping, the thigh skin, the heels, the hands; so not passed.
  - Cause: the game moves two rings of vertices beyond the paint and its colliders push them (handbook, 2026-11-25). Matched to the screenshot: the cloth leaves the body at
    z 1.122 at the rear, two rows above the paint.
- **1.0.0.5 built 2026-11-25** (`dist/SockHopOutfit.pak`, 682,912 bytes, SHA-256 569211ec1675dd80...). Two skirts, each 84 columns, 1,932 vertices: held by
  skinning to z 1.002 at the rear, 1.087 in front, 1.147 at the sides, with folds from the belt. Yellow B1: red at once. Green B7: red growing over 25 cm (136 values read back from the
  GR2). Blue (`sock-hop-test-d`) is out of the bundle and moved out of the repo.
- **Checked before the game:** in the solver the cloth stands straight from the belt in the idle, the walk, the run and the sneak; the rings are pushed 0 mm in the idle, walk and run (1.0.0.4: 22), hem swing 55 mm walk and 85
  run (54 and 89). No skin through the held part and no skirt through the belt in 17 animations. Crumple: edges bent over 60 degrees in the run 5.1% (1.0.0.4's yellow 4.5%, blue 6.4%). The sneak
  walk still folds under the held part's rear edge. Read back: Version64 1.0.0.5, 10 spheres on each skirt, mask `Thighs`, spring 100, no proxies. 94 unit tests and the smoke test pass.
- **1.0.0.5 deployed 2026-11-25** on the user's word with BG3 closed: the installed pak matches the build; 41 mods before and after, and in
  `modsettings.lsx` only the Sock Hop entry's version changed.
- **1.0.0.5 in game (the user):** "it's difficult to see a difference. everything looks great right now. the only critique I might add, and I could be wrong, but
  these types of dresses are made of a bit heavier material I thought and probably shouldn't be so fluid, perhaps a bit stiffer? If that's a single setting then let's try it
  but I woudln't spend a lot of time on it. what we have now looks pretty good"; then "heavier probably wasn't the right word. more like stiffer material". So the shape, the movement and the clipping
  passed in general; not mentioned one by one: the thigh skin, the knee and bloomer joins, the heels, the hands.
- **1.0.0.6 built and deployed 2026-11-25** ("let's try it", BG3 closed; `dist/SockHopOutfit.pak`, 913,160 bytes, SHA-256 a8984fe9be50eb93...): the same skirt three times, yellow as in 1.0.0.5 and two
  stiffer, differing only in `AnimDriveDampingForce`: yellow 0, green 5, blue 15 (`sock-hop-test-d` back in the bundle). Read back; 94 unit tests pass; the installed pak matches
  the build; in `modsettings.lsx` only the Sock Hop entry's version changed (41 mods).
- **1.0.0.6 in game (the user):** "once again I barely see any difference or any at all. set blue to '50' so I can see if this is doing anything at all".
- **1.0.0.7 built and deployed 2026-11-25** on that word with BG3 closed (`dist/SockHopOutfit.pak`, 913,157 bytes, SHA-256 e9ec3b84cd4ff4e1...): blue at 50, nothing else changed (yellow 0, green 5);
  read back from the pak; the installed pak matches the build; in `modsettings.lsx` only the Sock Hop entry's version changed (41 mods).
- **1.0.0.7 in game (the user):** "even at 50 there's no noticeable difference. what is the range of values this accepts?" (handbook, 2026-11-25).
- **1.0.0.8 built and deployed 2026-11-25** ("yes, build and install it, the game is closed"; `dist/SockHopOutfit.pak`, 913,096 bytes, SHA-256 02063385e7db8955...): blue at `AnimDriveSpringForce` 500 and
  `AnimDriveDampingForce` 200 (the Flaming Fist robe's), nothing else changed (yellow 100 / 0, green 100 / 5); read back; the installed pak matches the build; in `modsettings.lsx` only the Sock Hop
  entry's version changed (41 mods). To see: whether blue is nearly rigid, so whether the game uses our `ClothParams` at all.
- **1.0.0.8 in game (the user):** "Yeah blue is definitely stiffer and more like how I'm imagining in my head. but it still has a little too much "wiggle". so not sure if there are one other property for this? However, I say
  let's go with blue and move on. we'll return to this later if I want to perfect it"; then "tell you what can you set the damping to 500 too?". So blue is the cloth, and it passed as it stands.
- **1.0.0.9 built and deployed 2026-11-25** on that word with BG3 closed (`dist/SockHopOutfit.pak`, 913,093 bytes, SHA-256 7c25b3a8ab28ae4b...): blue at spring 500 and damping force 500, nothing else changed; read back; the
  installed pak matches the build; in `modsettings.lsx` only the Sock Hop entry's version changed (41 mods).
- **1.0.0.9:** the user asked for the other damping instead of reporting on it: "yeah lets try that other damping setting. maybe try .10 so the effect is notcieable?"
- **1.0.0.10 built and deployed 2026-11-25** on that word with BG3 closed (`dist/SockHopOutfit.pak`, 913,158 bytes, SHA-256 e007d3eae51085bb...): blue's `Damping` .10 (from .015; the game's garments 0.015-0.04, one at 0.15), spring and damping
  force 500 / 500, nothing else changed; read back; the installed pak matches the build; in `modsettings.lsx` only the Sock Hop entry's version changed (41 mods).
- **1.0.0.10 in game (the user):** "yup, B9 Blue is it. that's what I'm thinking in my  head". So the skirt's cloth is spring 500, damping force 500, damping .10 on B1's shape (held to where it clears
  the colliders, folds from the belt). Still not reported one by one: the thigh skin's colour, the joins at the knee and the bloomers, the heels, the hands.
- **Skin pieces in game (the user, 2026-11-25):** "the skin color matches. the only thing weird I've seen is there was a magical effect painted the character's body and it was noticeably
  absent from the new leg part. not sure if that's a setting or just the way it is". Which effect isn't known yet. The statuses that tint a character (WET, CHILLED, FROZEN, SHOCKED,
  STUNNED, PETRIFIED, INVISIBLE, DEACTIVATED) set `MaterialApplyBody` and `MaterialApplyArmor` both Yes, so they should reach an item's skin piece; an effect drawn on the body alone wouldn't.
- **1.0.0.5's checks in game:** the side and rear standing, walking, running and sneaking; whether yellow is still clean and moves as it did; whether green differs at all; the line where the
  held part ends; the sneak walk; the thigh skin's colour and the joins at the knee and the bloomers' leg edge; the heels standing and walking; the hands against the skirt.

## Sock Hop dress: 1.0.0.11 and 1.0.0.12 in game, 1.0.0.13 built (2026-11-25)

The real dress (top, collar, belt, skirt with the petticoat inside, bloomers, thigh skin piece) with the rough test's heels, and the
same dress at softer springs as test items. Handbook entries of 2026-11-25 under Cloth and Skin pieces hold the reasoning.
- **1.0.0.11 in game (the user):** "Overall it looks pretty good. but there is some odd artifacting with the dress now. Plus her hand is
  now clipping inside the dress when standing still. Comparison dress is doing the same but I dont recall it doing that before. You can
  also see some artifacting in the upper legs too." The screenshots: faceted dark streaks over the skirt's swinging part, polygon
  patches on the thighs.
- **1.0.0.12** (petticoat's swinging part 3 mm inside; skin pieces lifted 1 mm; test dresses at springs 300 and 200) **in game (the
  user):** "The '200' setting is better, but the hands still clip inside it. I suspect if we want to fix this we will have to not have
  the dress be so wide? [...] Also the dress has a noticeable circle (I highlighted in red) running along the top. And the legs still
  have that visual distortion." The streaks were gone; the ring runs round the skirt at the held edge.
- **Read back from 1.0.0.12's GR2:** the thigh piece's UVs lay a median 0.65 from the body's (a provisional projection), the heels'
  leg piece's matched; the last held row of the skirt still shared its places with the petticoat's.
- **1.0.0.13 built 2026-11-25, deployed on the user's "Yes install" with BG3 closed** (`projects/sock-hop/dist/SockHopOutfit.pak`, 59,375,016 bytes, SHA-256 374eaeb2f94beb0a...):
  the thigh piece carries the body's UVs (read back: same UV at every vertex, tangents within 0.6 degrees at p90, handedness equal);
  the lift is gone from both skin pieces (the heels' GLB is the rough test's again); the petticoat lies 3 mm inside the skirt
  everywhere out from under the belt (read back: the two layers share places only at y 1.2025-1.248, none beside a swinging vertex);
  wrist colliders 23.7 -> 30 mm and finger colliders 20 -> 28 mm on all three dresses; test dresses at springs 100 and 200 beside the
  dress at 500. Export: 0 FAIL, 0 crossings.
  The installed pak matches the build; in `modsettings.lsx` only the Sock Hop entry's version changed (41 mods).
- **1.0.0.13 in game (the user):** "Ring is gone and leg texture is fixed. I think setting the spring to 100 is about as good as it's
  going to get and we'll just leave it there for now. One thing I'm noticing is that I think the petticoat is ever so slightly
  clipping through the dress when running. You can see a vertical line of white popping in and out as the character run".
- **1.0.0.14 built 2026-11-25, deployed on the user's "Yes" with BG3 closed** (`projects/sock-hop/dist/SockHopOutfit.pak`, 39,732,462 bytes, SHA-256 1ecdb7fa8eb10d95...):
  the dress at spring 100; a proxy, `Skirt_Proxy` (the skirt's outside, 1,260 particles), moves the drawn skirt and petticoat
  (read back: ClothParams and the mapping on the proxy, the proxy left out of Objects, 2,550 rows of one particle each, every
  petticoat vertex on the same particle as the skirt's 3 mm outside it). The bag: the dress, "Test dress, as 1.0.0.13" (sock-hop-test-d,
  unchanged art, to compare) and the heels; the spring-200 dress is out of the bundle.
  The installed pak matches the build; in `modsettings.lsx` only the Sock Hop entry's version changed (41 mods).
- **1.0.0.14 in game (the user, with a screenshot):** "That looks better. you can still see some clipping under harsh movements like
  jumping. but this is good enough unless you're confident this is an easy fix. But, the leg texture issue is back but in a different
  form. looks like a white grid now". The thigh skin's data equals 1.0.0.13's byte for byte; only its place moved (2 -> 3) behind
  the proxy, which the visual leaves out of Objects. The thighs drew gray with white lines, most likely the dress's material on the
  body's UVs.
- **1.0.0.15 built 2026-11-25, deployed on the user's "Go ahead" with BG3 closed** (`projects/sock-hop/dist/SockHopOutfit.pak`, 39,732,459 bytes, SHA-256 dd8b62a66ac37801...):
  the proxy last (Body .0, Skirt .1, Skin .2 on the skin material, Skirt_Proxy .3), its table unchanged (2,550 rows, one particle
  each). The builder refuses a drawn mesh after a proxy; 94 unit tests pass.
  The installed pak matches the build; in `modsettings.lsx` only the Sock Hop entry's version changed (41 mods).
- **1.0.0.15 in game (the user, 2026-11-25):** "I think you got it. everything looks good as far as what we've been working on. dyes work too by the way." So the thigh skin (the body's UVs, before
  the proxy), the petticoat moved by the skirt's proxy and the dye channels passed on the user's HUM_F character, with the skirt at
  spring 100. The clipping in jumps stays, accepted ("good enough", 1.0.0.14). Not reported one by one: other bodies, the hands in
  the walk, the test heels (to be replaced by the real shoes).

## Sock Hop dress: a fur collar and an angora top, 1.0.0.16 built (2026-11-26)

- **Asked (the user on 1.0.0.15, 2026-11-25):** "I think the collar texture looks like plaster and the main shirt is probbaly too
  smooth. Is there a way to a make them look 'fuzzy'?" They took the recommendation (long-pile fur and fur cards on the collar,
  angora on the top) and, from two rendered sets of cards, "let's try lighter fur" (2026-11-26).
- **Textures** (`tools/texture_sock_hop_dress.py`): the collar's teddy scan gives way to drawn long-pile tufts lying round the
  roll (`FUR`, `texlib.fur_tufts`; NM tilt 17.3 deg); the top's jersey to a 2.3 mm knit under stray hairs (`ANGORA`,
  `texlib.fibre_haze`; 4.1 deg). Rendered only; the game's view not yet seen.
- **Fur cards** (`tools/create_sock_hop_collar_fur.py`, review/collar-fur.json): 1,439 tent-shaped tufts on the collar, 14,390
  triangles and vertices, their own mesh `_Fur`, the dress's material (CHAR_BASE_AlphaTest), strands cut out of a 128 px sprite
  block at the atlas's top right. 337 of 1,776 tufts were left out where they crossed the top (281), the collar (25), the body
  (2), came within 0.5 mm of the top (24) or crossed another (5). No crossings at rest; check_garment: no FAIL on any mesh. In the
  GLB the cards keep the collar's normals (median 2.5 deg off the nearest collar vertex's, 27 deg off their own faces). Drawn
  triangles: 58,300 (43,900 in 1.0.0.15), at every distance: an item with a cloth mesh gets no distance versions.
- **Build** (`projects/sock-hop/dist/SockHopOutfit.pak`, 42,751,366 bytes, SHA-256 ac573a592174ed2e...): the visual's Objects
  are Body .0, Skirt .1, Skin .2 (the skin material), Fur .3, then Skirt_Proxy .4 (ClothParams and ClothProxyMapping, 2,550 rows,
  one particle each, unchanged). 94 unit tests pass. Deployed 2026-11-26 on the user's "install it" with BG3 closed:
  the installed pak matches the build; in `modsettings.lsx` only the Sock Hop entry's version changed (41 mods).
- **1.0.0.16 in game (the user, 2026-11-26):** "yes that looks perfect now. good job", after the questions on the collar's outline, the collar at a distance,
  the top and the white dye. So the fur collar (texture and cards) and the angora top passed on the user's HUM_F character. Not
  reported one by one: other bodies, the fur cards in motion.
- **1.0.0.16 in the run (the user, 2026-11-26):** "the only thing that slightly bugs me is when running you can clearly see where the
  dress is stationary and where it transitions to being fluid", which they placed where 1.0.0.12's ring was. That is the held edge
  (`tools/create_sock_hop_skirt.py`: held to z 1.087 in front, 1.002 at the rear, 1.147 at the sides, red from 20 mm under it): the
  skirt is skinned to the pelvis above it and simulated below it, and its paint goes from 0 to 1 in one row. The user on the held
  part: "I also suspect this structure is necessary for the dress to fan out like it does otherwise it would drop". Not changed yet.
- **1.0.0.17 built 2026-11-26** on the user's "yes do that" (`dist/SockHopOutfit.pak`, 45,846,889 bytes, SHA-256 c8bb87842bdad6a3...), an
  A/B in the bag: the dress (A) as 1.0.0.16, and "Test dress B" (`sock-hop-test-d`, in place of the 1.0.0.13 dress, its UUIDs and handles
  kept), the same dress with only its proxy's red graded (`tools/export_sock_hop.py --graded=sock-hop-test-d:12`): 0.25 at the first free
  row, 1 at 12 cm under it [mine], so half at about z 0.97 and wholly from 0.85 (the game's skirt proxies: free from 1.08, half at 1.0,
  wholly from 0.87). The drawn skirts keep 0 or 1. Read back from the GR2s: B's proxy carries 80 values, the lowest 0.247, A's 0 or 1;
  both have 1,260 particles and the same 2,550-row table. check_garment warns, not fails, on graded paint on a proxy now. 94 unit
  tests pass. Deployed 2026-11-26 on the user's "install it" with BG3 closed: the installed pak matches the build; in
  `modsettings.lsx` only the Sock Hop entry's version changed (41 mods).
- **1.0.0.17 in game (the user, 2026-11-26):** "yes Test Dress B is much better. its less noticeable." So the graded proxy softens the line at the held edge in the run; "less
  noticeable", not gone. The dress takes B's paint (`tools/export_sock_hop.py` `GRADE`, the proxy's paint byte for byte B's);
  not rebuilt yet. Not mentioned: stiffness of B's upper skirt, other moves.
- **1.0.0.18 built 2026-11-26** on the user's "let's try that another comparison" (a longer fade; `dist/SockHopOutfit.pak`,
  68,661,807 bytes, SHA-256 ebccfcc64ac1bfcd...): the dress at 12 cm (1.0.0.17's B), "Test dress B" (`sock-hop-test-d`) at 20 cm (about
  the game's skirts' length) and "Test dress C" (`sock-hop-test-b1`, back in the bag, its UUIDs and handles kept) at 30 cm (to about the
  rear hem, as the Wavemother's and the Queen's) [mine]: `--graded=sock-hop-test-d:20,sock-hop-test-b1:30`. Free vertices under 1 on
  the proxy: 435, 707 and 971 of 1,092. Read back from the GR2s: 80, 98 and 107 paint values, each from 0.247; the same 1,260 particles
  and 2,550-row table on all three. 94 unit tests pass. Deployed 2026-11-26 with BG3 closed (the user: "stop asking for
  permission to install. just install it after you're done."): the installed pak matches the build; in `modsettings.lsx` only the
  Sock Hop entry's version changed (41 mods).
- **1.0.0.18 in game (the user, 2026-11-26):** "let's go with C and move on": the 30 cm fade. Not compared in words: the line, the hem's swing.
- **1.0.0.19 built and deployed 2026-11-26** (`dist/SockHopOutfit.pak`, 23,032,751 bytes, SHA-256 a82f28c6f66799e5...): the dress
  with C's paint (`GRADE` 0.30; its proxy's COLOR_0 byte for byte C's; read back: 107 values from 0.247, 1,260 particles, the
  same table) and the test heels; the test dresses B and C are out of the bag and the bundle (their projects kept). 94 unit tests
  pass. Deployed with BG3 closed: the installed pak matches the build; in `modsettings.lsx` only the Sock Hop entry's version changed.

## Sock Hop shoes: the real Mary Janes and socks, 1.0.0.20 built and deployed (2026-11-27)

The rough test's heels (1.0.0.1-1.0.0.19) give way to the modelled shoes and socks, one stage at a time on the user's word:
r14 kept over r15's higher platform ("I think I like r14 a bit more"), then "proceed" at the weights, the UVs and the textures.

- **Model** (`tools/create_sock_hop_shoes.py`, `review/stage3-shoes.json`): a black patent Mary Jane on a 2.8 cm platform with a
  block heel, one strap buckled on the outer side, over a white ankle sock with a ribbed fold-down cuff and a lace ruffle, on
  the rough test's reshaped lower leg. 53,870 triangles both feet, the leg 2,604 more. No crossings at rest.
- **Weights** (`tools/skin_sock_hop_shoes.py`, `review/stage4-poses.json`): every piece on the leg piece's weights below z .25
  (Knee 0.8, Ankle 0.2), so nothing on one foot crosses anything else on it in 566 poses; the sole meets the floor within 0.3 cm
  of the test heels' in every loop.
- **UVs** (`tools/uv_sock_hop_shoes.py`, `review/stage5-uv.json`): one 2048 atlas, the feet sharing it; patent, sole and knit
  3,553 texels/m, lace 5,329 (area-based; the gathered ruffle's own is about 4,470 along its hem); gate all 0.
- **Textures** (`tools/texture_sock_hop_shoes.py`, `review/stage6-texture-report.json`): patent BM 0.45, roughness 0.10 (Dorothy's
  red boots'), mean NM tilt 0.32 deg; a satin sole (0.28-0.32); the buckle's pale gold from the close-up's highlights; a jersey
  sock, a 1x1 rib cuff (102 wales, the close-up's 4.7 mm ribs) and an eyelet lace ruffle (30 scallops, its holes cut out, 10.6%
  of its texels). No height steps. Dyes: Leather_Primary (patent, the dress belt's default) and Cloth_Tertiary (sock and lace,
  the dress's white) shared with the dress; Leather_Secondary the sole, Metal_Primary the buckle [channels mine].
- **Export** (`tools/export_sock_hop_shoes.py`): Body (31,826 vertices) and Skin (the leg, 1,436, COLOR_0 black, identical to the
  test heels' leg); check_garment no FAIL on either; no crossings at rest. Distance versions (`tools/make_lods.py`,
  `art/lods.json` as the Y2K jeans', the leg kept whole at every level [mine]): 10,498, 5,922 and 4,285 body triangles from 6,
  12 and 25 m; at 25 m 1% of the texture slides up to 53 mm (0.3 px there). The shoes' item is now "Sock Hop Mary Janes".
- **Build** (`dist/SockHopOutfit.pak`, 27,221,559 bytes, SHA-256 7a98cb81caa5af82...): the dress as 1.0.0.19 and the shoes; the
  shoes' BM is BC3 (alpha for the lace). 94 unit tests pass. Deployed 2026-11-27 with BG3 closed: the installed pak matches the
  build; in `modsettings.lsx` only the Sock Hop entry's version changed (41 mods).
- **In game** (user, 2026-11-27): "Visually it looks great, but I feel the toe area should extend out a bit more. It kind of
  looks like she has the feet of a child." Measured: the sole ended 3.4 cm short of the bare foot's toe (next section).

## Sock Hop shoes: the toe 35 mm longer, 1.0.0.21 built and deployed (2026-11-27)

The game's bare HUM_F foot, standing flat, ends at y +146 mm in the shoe's frame; 1.0.0.20's sole ended at +112 (upper +108),
2 cm shorter than r10's because r12 moved the back forward and kept the tip (handbook, 2026-11-27). `create_sock_hop_shoes.py
--toe=<mm>` stretches the forefoot from y 0 to the tip; +15, +25 and +35 were shown, and the user: "the `+35 mm` looks the most
natural to me" (the sole's tip at the bare foot's). Then "go ahead and I'll check if I notice anything odd looking".

- **Model**: sole 27.25 cm long (23.75 before), the throat 1.65 cm forward; heel, arch, strap and buckle unchanged. 56,774
  triangles both feet (+2,904). No crossings at rest.
- **Weights and poses** (`review/stage4-poses.json`): as before, nothing on one foot crosses anything else on it; crossings with
  the body unchanged (+17 pairs of 115,000). The one cost: the shoe is rigid on the shin, so the longer toe goes deeper into
  the ground where a loop leans the shin forward. Deepest sink in frames where the bare foot stands, before / now: sneak 47 / 64
  mm, run 32 / 48, sprint 27 / 43, jump 71 / 99, walk 15 / 23 (the bare foot 11, 11, 21, 45, 22). Told to the user before the
  build; to look at in game.
- **UVs** (`review/stage5-uv.json`): the same layout on the longer shoe; patent, sole and knit 3,424 texels/m (-3.6%), lace
  5,136; gate all 0; the strap's two end caps stretched as before.
- **Textures** (`review/stage6-texture-report.json`): the same maps on the new layout. The lace draws 2 height steps (0 before):
  two single texels at the mesh band's height (up 16.6 mm), where the gathered ruffle is squeezed most in 3D. Kept: 0.2 mm each.
- **Export**: Body 33,458 vertices, 56,774 triangles; Skin unchanged (1,436); check_garment no FAIL. Distance versions 10,914,
  6,187 and 4,515 body triangles from 6, 12 and 25 m; at 25 m 1% of the texture slides up to 78 mm.
- **Build** (`projects/sock-hop/dist/SockHopOutfit.pak`, 27,338,165 bytes, SHA-256 82f2928911e95c33...): the dress as 1.0.0.20.
  94 unit tests pass; image metadata 0. Deployed 2026-11-27 with BG3 closed: the installed pak matches the build; only the Sock
  Hop entry's version changed (41 mods).
- **In game** (user, 2026-11-27): "The shoes look great and I approve them." The shoes pass on HUM_F.

## Sock Hop dress: the leg through the skirt in the sneak, A/B/C in 1.0.0.23 (2026-11-27)

The user on 1.0.0.21, with a screenshot of the sneak (a white patch through the skirt's front, about mid-thigh): "a returning
problem while sneaking the leg is clipping through the dress ... I think our prior adjustments to the dress affected this".
Sneak wasn't reported on 1.0.0.11-1.0.0.19. What fits [measured, the cause not proven]: in the sneak the bloomers stand up to
14 mm through the front of the skirt's skinned shape, z .84-.91 at rest (stage 4: sneak 13.7, sprint 22.1, pick up 25.5, assist
23.7 mm; the rough test's approved yellow had 27-47). Below the held edge the game simulates the skirt, so on 1.0.0.16 (paint
at once) that cloth was wholly free; the 30 cm grade picked on 1.0.0.18 leaves the proxy's red there at 0.66-0.87. The grade
made the held edge less noticeable in the run, so it does hold the cloth nearer its skinned shape, which the thigh passes.

- **1.0.0.23** (built and deployed 2026-11-27; 1.0.0.22 the same without the test dresses in the bag): the bag holds the
  dress (unchanged: re-exported, every attribute of its GR2 the same as 1.0.0.21's but normals within 1.3e-4), the shoes,
  "Test dress B" (`sock-hop-test-d`, the proxy graded over 12 cm in front and 30 behind, by each column's angle from straight
  ahead: 12 to 60 deg, 30 from 120 [mine]; red 1.00 at the clip) and "Test dress C" (`sock-hop-test-b1`, paint at once as
  1.0.0.16). `tools/export_sock_hop.py --graded=sock-hop-test-d:12/30,sock-hop-test-b1:0`. Read back from the GR2s: 107, 107
  and 2 proxy red values, the lowest above 0 0.247, 0.247 and 1.0. 94 unit tests pass; image metadata 0.
  `projects/sock-hop/dist/SockHopOutfit.pak`, 72,967,086 bytes, SHA-256 1854951c1a257e8c...; deployed with BG3 closed, the
  installed pak matches the build, only the Sock Hop entry's version changed (41 mods).
- How to read it: B clean and the dress not, the grade is the cause and B keeps the run's softer edge behind; only C clean,
  the front wants paint at once; all three clip, the cause is elsewhere (the proxy, 1.0.0.14, or the skirt's weights).
- **In game** (user, 2026-11-27): "Let's go with `Test Dress B`. There is still some slight clipping but its good enouhg.
  regular running movement looks natural. so we'll have to accept this". So the shorter front grade reduces the sneak's clip
  without bringing back the run's edge; some clipping stays, accepted.
- **1.0.0.24** (built and deployed 2026-11-27): the dress takes B's paint (`tools/export_sock_hop.py` `GRADE = (0.12, 0.30)`);
  read back from the GR2, its proxy's COLOR_0 and positions equal Test dress B's, and every other mesh equals 1.0.0.23's dress
  (within 2e-4). The bag holds the dress and the shoes again (`loot.json`, `bundle.json`); the test dress projects stay on
  disk, unbuilt, until release. `projects/sock-hop/dist/SockHopOutfit.pak`, 27,338,098 bytes, SHA-256 17e606eaae95efe7...;
  94 unit tests pass; image metadata 0. Deployed with BG3 closed: the installed pak matches the build; only the Sock Hop
  entry's version changed (41 mods).

## Sock Hop dress: the neck scarf, 1.0.0.25 to 1.0.0.27; passed in game (2026-11-27)

The scarf is part of the dress (SH_DressItem; handbook 2026-11-27). Its own mesh in the dress's GR2, Scarf, after Fur.

- **1.0.0.25** (built and deployed): each ribbon end one sheet, with a back on the same places at export (the dress's shader
  is one-sided). **In game** (user): "The scarf looks like a thin piece of paper here. It needs to have thickness and volume
  ... The scarf needs to have some bulk to it", and the earlier "lying flat against the neck" was the same fault.
- **1.0.0.26** (built and deployed): the band 7 mm thick (3 before) with a 1.5 mm bulge, the knot 20 mm deep, each end a
  closed piece 7 mm across its middle, 3 at its edges, 3.5 through the slit, 2 at the tip [mine]; no backs at export. No
  crossings at rest; ends unwrapped angle-based, UV gate all 0; scarf 9,232 triangles (dress drawn about 67,500). Bending
  poses: the ends sink into the fur up to 7.5 mm (corpse), 5.6 (praying), 5.0 (landing); the collar 4.1 (corpse). **In
  game** (user): "I think the scarf thickness looks good now, but the material itself is too smooth".
- **1.0.0.27** (built and deployed): Poly Haven `crepe_satin` at twice its size, tilt 2.5 deg, roughness 0.48-0.64 from its
  map, creases along the band (0.5 mm) [mine]; the band's mean NM tilt 0.47 -> 3.4 deg, the ends 3.5-3.9; no height steps
  (`review/stage6-texture-report.json` "scarf"; `review/stage6-scarf-v3-band-before-after.png`). **In game** (user): "Yes I
  think that looks good. I approve of the scarf." The scarf passes on HUM_F.

## Sock Hop shoes: the toe back to +25 mm, 1.0.0.28 built and deployed (2026-11-27)

The shoes had passed at +35 (1.0.0.21). The user then: "I would like to go back on the shoe decison and go from the 35mm to
25mm". `tools/create_sock_hop_shoes.py` defaults to `--toe=25` and every stage was rerun on it.

- **Model**: sole 26.25 cm (27.25 at +35), 55,980 triangles both feet; no crossings at rest. Weights as before (80% shin,
  20% foot). The sink into the ground where a loop leans the shin, measured at +25 when the options were shown (handbook
  2026-11-27): sneak 55 mm, run 43, jump 91 (at +35: 64, 48, 99).
- **UVs** gate all 0, patent, sole and knit 3,424 texels/m, lace 5,136; the strap's end caps stretched as before.
  **Textures**: no height steps. **Export**: Body 32,998 vertices, 55,980 triangles; Skin unchanged; check_garment no FAIL; no
  crossings. Distance versions 10,852, 6,181 and 4,425 body triangles from 6, 12 and 25 m; at 25 m 1% of the texture slides
  up to 119 mm (about 0.7 px there).
- **Build** (`projects/sock-hop/dist/SockHopOutfit.pak`, 28,293,490 bytes, SHA-256 dcfb3a6681d4ea24...): the dress as
  1.0.0.27. 94 unit tests pass; image metadata 0. Deployed with BG3 closed: the installed pak matches the build; only the Sock
  Hop entry's version changed (41 mods). Awaiting the in-game check.

## Sock Hop Outfit: Toolkit identity, 1.0.0.31 built and synced (2026-11-27)

The user created the Toolkit project `SockHopOutfit` on 2026-11-27. The Toolkit named the module folder
`SockHopOutfit_63b941e6-13a6-107c-8507-9b6b92e5cce0` and gave it module UUID `63b941e6-13a6-107c-8507-9b6b92e5cce0`. The bundle
adopted both, as the other outfits did. The earlier UUID, `ad3e1e82-224a-4507-8d5c-feac3528c84e`, is retired; never reuse it.

- **Build 1.0.0.31** (`projects/sock-hop/dist/SockHopOutfit_63b941e6-13a6-107c-8507-9b6b92e5cce0.pak`, 28,638,315 bytes,
  SHA-256 243b08d7912049b8...): 44 files, the banks in `Content/[PAK]_SockHopOutfit`; `meta.lsx` names the new folder and
  "Sock Hop Outfit". No file in `src/` or the build record names the old folder or UUID. The description is 244 characters.
  Content as 1.0.0.30 (no Python changed).
- **Retired:** the 1.0.0.30 build pak is in `projects/sock-hop/dist/retired/`. The installed `SockHopOutfit.pak` and its
  `.pak.pre-outfits` copy were moved, not deleted, with BG3 and the Toolkit closed, to
  `projects/sock-hop/dist/deployment-backups/20261127-153746/`, with the profile as it was. The Mods folder holds no Sock Hop
  pak until Publish Local. The profile still lists the old entry; it is replaced in place once the Publish Local pak exists.
- **Toolkit sync:** 42 new files and the Toolkit's `meta.lsx` with the build's name, author, description and Version64
  (36028797018963999, 1.0.0.31), applied with BG3 and the Toolkit closed. A second dry run finds all 42 matching. Backup:
  `projects/sock-hop/toolkit-backup/20261127-153752`.
- **Thumbnail:** generated by the user from `projects/sock-hop/thumbnail-brief.md` and checked
  (`projects/sock-hop/review/thumbnail-validation.md`). 1.0.0.31 was rebuilt with it before Publish Local, since it had never
  been installed or published: 45 files, 31,032,910 bytes, SHA-256 c331bfb6649b60b9...; `mod_publish_logo.png` is
  byte-identical to `art/modio`. Synced again with BG3 and the Toolkit closed: 12 re-encoded LSF files and the logo, then a dry
  run finds all 44 matching; the project's `thumbnail.png` is byte-identical to the image. Backup
  `projects/sock-hop/toolkit-backup/20261127-155200`.
- **Publish Local 1.0.0.32** by the user 2026-11-27 (`SockHopOutfit_63b941e6-13a6-107c-8507-9b6b92e5cce0.pak` in the Mods
  folder, 30,689,011 bytes, file MD5 2f506e34c0310c71..., meta MD5 c5a0daa0e1ddadbfdf921cb5178ee446), audited against the
  build by SHA-256 of every extracted file: 44 files, ours less the top-level `.loca`; a re-saved `GUI/metadata.lsf` and
  `meta.lsx`; the other 42 the same, `mod_publish_logo.png` included. The meta has Version64 36028797018964000 (1.0.0.32),
  the two `Script` entries, no TargetModes, FileSize 0 and PublishHandle 0. The six strings in `english.xml` are the final
  text of 1.0.0.30.
- **Profile raised** with BG3 and the Toolkit closed: the retired entry was replaced in place (folder, UUID, Version64, MD5);
  the other 40 entries are byte-identical, 41 in total, the file parses and keeps its CRLF. Backup:
  `projects/sock-hop/dist/deployment-backups/20261127-155542/`. The Mods folder holds one Sock Hop pak. Saves holding the old
  module's items will show them missing.
- **To check in game,** with fresh items from the Tutorial Chest: the mod loads, the purse and both items work as in 1.0.0.30,
  the icons, the tooltips and the Mod Manager card with its logo.

- **1.0.0.32 in game (the user, 2026-11-27):** "everything checks out". The races and dyes the page names are review
  questions 1 and 2 of `projects/sock-hop/publishing/modio-listing.md`; the listing is drafted there, not published.

## Sock Hop dress: hands on humans and half-elves, test dresses B and C (2026-11-27)

The user on 1.0.0.32, on Shadowheart (a half-elf): "a tiny bit of clipping of that inner skirt lining (I think) from the rear
when she runs ... I am not noticing this on pure elf models"; then on a regular half-elf: "a regular half-elf experieces the
same. and their hands are noticeably clipping inside the dress, so we're back to that issue". And: "is there any option to
flip on that tells the game to hide underwear when wearing camp clothes items? Some underwear is clipping through".

- **Why only now:** half-elves and humans move with `HUM_F_Rig`'s loops, elves with their own; every earlier check was on the
  user's elf (`docs/developer-handbook.md`, 2026-11-27, Skinning). Rear-left, against rest [measured]: run human 24 mm, elf 10;
  walk human 41, elf 1.
- **Hands** [measured, `temp/sh/hands.py`]: the human run brings the hand colliders 38-41 mm into the skirt's shape in 30-33%
  of frames, at up to 62-75 mm a frame; the elf's barely touches (0-4%, 20-33 mm a frame). The human walk enters at 88-95 mm
  a frame, the elf's at 50-67. Idle hands sit 55-110 mm inside on both, entering at 3-6 mm a frame, and the user's
  screenshot (`projects/sock-hop/reference/front.png`) shows them outside the skirt. So speed, not depth, sets the human loops
  apart; the cause in game is not proven.
- **Underwear:** the dress masked only `Thighs`. `projects/sock-hop-dress/art/material.json` now also lists `Underwear_Bra`,
  `Nipple Covers`, `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts` and `ModestyLeaf`, as the other outfits do.
  The installed 1.0.0.32 doesn't have it yet; both test dresses do.
- **Test dresses** (each its own mod, straight into the Tutorial Chest, beside the installed 1.0.0.32; `loot.json` "direct";
  the mesh re-exported from the workbench with `--variants=sock-hop-test-d:100,sock-hop-test-b1:100`, the dress's paint,
  maps and cloth settings):
  - **Test dress B: bigger hands** (`sock-hop-test-d`, 1.0.0.33): wrist 30 -> 40, hand 34 -> 46, fingers 28 -> 36 mm [mine].
    `SockHopTestD.pak`, 23,840,127 bytes, SHA-256 74e7c34ad699d575...
  - **Test dress C: fast collision** (`sock-hop-test-b1`, 1.0.0.33): the dress's colliders, `EnableCCD` True (Larian's 452
    cloth sets all have False, so it is unproven). `SockHopTestB1.pak`, 23,840,259 bytes, SHA-256
    df512eaaab7b7b0a...
  - Read back from the built visuals: both list the seven masks; B's radii 0.04/0.046/0.036, C's 0.03/0.034/0.028; `EnableCCD`
    False on B, True on C. 94 unit tests pass; image metadata 0. Deployed with BG3 and the Toolkit closed; both installed
    paks match their builds; the profile gained the two entries.
- How to read it, on a half-elf or human, running then standing: B clean, the colliders were too small for the human
  hands; C clean, the hands tunnelled through the cloth; both clean, take whichever looks better at rest; neither, narrow the
  skirt at the hands' height (the user's earlier idea) or soften its drive. Underwear hidden on both, the masks work. The
  rear-left lining is judged on both too: CCD also acts on the body's leg colliders.
- **In game on B and C (the user, 2026-11-27):** "The "bigger hands" version is an improvement. still not perfect. but I
  wonder how "big" can you make them?"; "the rear clipping is still there ... both versions are the same for this"; and "if
  the hand push far enough into the dress then it gets pushed out ... the dress gets pushed out because the hand is now inside
  of that area". So bigger spheres help, continuous collision shows nothing, and neither touches the rear.
- **Why the hand flips the dress:** a collider pushes each cloth particle out of itself the shortest way, and nothing pushes
  back on the hand. Once the hand's centre passes the cloth, the shortest way is the far side, and the cloth jumps over the
  hand. None of the cloth parameters makes the cloth a one-sided wall.
- **Room for the hand spheres** [measured, `temp/sh/room.py`]: each sphere centre's least distance outside the body's own
  `HUM_F_NKD_Body_ClothCollider` capsules (hips 0.13, thighs 0.10-0.12 m) over the idle, walk and run, human and elf: wrist
  56 mm, hand 66 mm, fingers 15-23 mm (median 35-38). A sphere bigger than that overlaps the leg capsule and pinches the
  cloth between them; B's fingers (36 mm) already do at rest.
- **Where the hands meet the skirt** [measured, `temp/sh/hands.py`]: in the human run only on its sides, 0.98-1.09 m up,
  where the proxy is mostly held: red median 0.13 for the right hand, 0.66 for the left (the held band at the sides reaches
  down to 0.99-1.13 m). In the walk 0.65-0.89, standing 0.91-1.00. Held cloth can't move out of the hand's way.
- **The rear:** nothing of the dress comes out through the skirt's skinned shape at the rear in the human run (rear-left
  -1.6 mm, rear-right +2.4 mm at belt height, held), and the hands never reach the rear in the run. So the rear-left mark
  comes from the simulation, not from the skinning; it needs a picture of it in game.
- **Test dresses B2 and C2** (1.0.0.34 each, installed 2026-11-27; the mesh re-exported):
  - **B2: bigger hands** (`sock-hop-test-d`): wrist 48, hand 58, fingers 36 mm [mine], inside the room above but for the
    fingers, kept at B's. The dress's grade. `SockHopTestD.pak`, SHA-256 5a43086472d51d8d...
  - **C2: bigger hands, freer sides** (`sock-hop-test-b1`): B2's colliders and the front's 12 cm grade carried round to
    110 deg, the rear's 30 cm from 150 (`--graded=sock-hop-test-b1:12/30@110/150`, new; [mine]). Proxy red median 0.914
    against the dress's 0.765. Where the run's left hand meets the skirt, red goes from 0.66 to 0.89; the right hand's
    stays 0.15, in the fitted hip part, which is skinned like a tight garment. `SockHopTestB1.pak`, SHA-256
    096d44de284723e6...
  - Read back: radii 0.048/0.058/0.036 on both, `EnableCCD` False, the seven masks. 94 unit tests pass; image metadata 0.
    Deployed with BG3 and the Toolkit closed; both installed paks match their builds.
- How to read it: B2 better than B, size was the limit; C2 better than B2, the hold at the sides was; C2's sides showing a
  crease at the held edge in the run, the hold was doing its job there (1.0.0.17-1.0.0.18).
- **B2 picked (the user, 2026-11-27):** "Let's go with B2. it isn't perfect but evetually the dress kind of "snaps" into the
  correct form. It's good enough". `projects/sock-hop-dress/art/cloth_collider.json` now has B2's wrist 48, hand 58, fingers
  36 mm; with the underwear masks, the bundle was raised to 1.0.0.33 and built
  (`SockHopOutfit_63b941e6-13a6-107c-8507-9b6b92e5cce0.pak`, 31,033,037 bytes, SHA-256 1aad18878a77369f...; the built
  visual reads back the radii, the seven masks and `EnableCCD` False). Not synced to the Toolkit: held for test dress D,
  below, so one Publish Local covers both.
- **The rear-left mark on video** (the user's capture of Shadowheart running, 2026-11-27, 2560 x 1440 at 27.9 fps; the user
  circled it in a still): a white patch about 10 x 20 px on her left at the back, a third of the way down from the belt,
  for two or three frames at a time (frames 90-91, 128-130, 149-150: 3.23, 4.59, 5.34 s). White is the petticoat's colour.
- **Cause, as far as measured** [`temp/sh/rearband.py`]: the body's own thigh capsules against the rear's simulated cloth
  (proxy red 0.25-0.66 there: the 30 cm rear grade), deepest past the skirt's skinned shape over each loop, her left, by
  height 0.74-0.82 / 0.82-0.90 / 0.90-0.98 m: human run -10 / -6 / +13 mm, elf run -30 / -13 / +7; human walk +4 / +4 /
  +19, elf walk -38 / -20 / +4. In the human loops the left thigh's capsule pushes the held rear out where the hold pulls it
  back, at the mark's height. Not proven in game.
- **Test dress D: bigger hands, fuller back** (`sock-hop-test-b1`, 1.0.0.35, installed 2026-11-27 beside B2): B2 with the
  skirt's back eased out 15 mm [mine] below the seat, both layers and the proxy together, horizontally from the skirt's
  axis, whole within 45 deg of straight behind and gone by 90, fading in from z 1.03 to 0.95 m (`tools/export_sock_hop.py
  --eased=sock-hop-test-b1:15`, new; 1,250 vertices; no crossings at rest). Same bands, her left: human run -22 / -20 / +1,
  human walk -8 / -8 / +7; every human band now at least as clear as the elf's were. `SockHopTestB1.pak`, SHA-256
  0555c4eeaceceab4...; 94 unit tests pass; image metadata 0; the installed pak matches the build.
- How to read it: D without the flash and the back looking right, take D into the dress; D flashing too, the cause is
  elsewhere and the rear stays as B2; D's back looking bulky (as 1.0.0.4's "bustle"), a smaller ease.
- **D in game (the user, 2026-11-27):** "Aesthestically, I kinda like D with the fuller back, but it doesn't solve the
  issue. that white flash still appears. I checked elf and they look fine". So the thigh capsules aren't the cause (or not
  the whole of it). The user asked whether we could supply our own rump, as the shoes supply the lower legs: the dress
  already masks `Thighs` and draws its own bloomers and thigh skin there, the flash is white rather than skin, and the
  body's capsules can't be replaced.
- **Next reading:** the skirt and its petticoat are drawn one-sided (`CHAR_BASE_AlphaTest`), the petticoat wound inward.
  White can show from outside only where a petticoat triangle faces the camera with no skirt triangle in front of it:
  where a bit of the simulated cloth flips for a frame, the skirt's face turns away and is culled, and its petticoat twin,
  moved by the same particles, turns towards the camera. A square-ish flash fits one flipped quad. Why it flips on the
  human loops only is not known.
- **Builder:** `art/material.json` `two_sided_suffix` (new; `docs/windows-workflow.md`): the meshes whose names end in it
  draw on a copy of the item's material on `CHAR_BASE_AlphaTest_2S`. Two unit tests (96 pass); `tools/smoke_test.py` passes.
- **Test dress E: two-sided skirt, fuller back** (`sock-hop-test-b1`, 1.0.0.36, installed 2026-11-27 in place of D): D
  with `"two_sided_suffix": "_Skirt"`. Read back: Skirt on `..._Body_TwoSided_Material` (`CHAR_BASE_AlphaTest_2S`), the
  same nine parameters and maps as the item's material; Body, Fur and Scarf on the item's material; Skin on the body's.
  `SockHopTestB1.pak`, SHA-256 50e77463bc0ca29d...; image metadata 0; the installed pak matches the build.
- How to read it: E without the flash, the flip was it, and the skirt goes two-sided in the dress (with the fuller back or
  without, the user's choice); E flashing too, the white isn't the petticoat seen through a flip. Also look at E's dyes on
  the skirt: its copy of the material must take them as the rest of the dress does.
- **E in game (the user, 2026-11-27):** "That actually made it worse and the effect is showing up everywhere. Look, I think
  the problem is the petticoat itself. because you're effectively trying to render two fabrics almost on top of each
  other, correct?" Yes: two-sided, the Skirt mesh's petticoat faces (in the same mesh) drew outward too, 1.5-8.3 mm (median
  3.0) behind the skirt's, and the depth buffer can't keep two surfaces that close apart at a distance (z-fighting). The
  first flash is most likely the same thing in a small place: where the human run bends the cloth hardest, a few petticoat
  triangles turn outward and fight the skirt for a frame. The petticoat's lace is not the hem seen from outside: the skirt's
  own outside carries the lace for its last 28 mm (`tools/texture_sock_hop_dress.py`, LACE), so the hem looks the same
  without the petticoat.
- **The user's plan (2026-11-27):** "add the tiny white stripe along the bottom of the skirt to simulate the existence of the
  petticoat, and give her some bikini white underwear copied from the standard game so she has some undergarments." The
  stripe is the outside's lace band, already there; drawn two-sided, it shows inside the hem too. The underwear: the dress
  already has white bloomers to mid-thigh (stage 3); asked whether to keep them or swap them for the game's bikini cut.
- **Test dresses F and G** (installed 2026-11-27): `tools/export_sock_hop.py --unlined=sock-hop-test-b1,sock-hop-test-d:15`
  (new) leaves the petticoat out (its 2,436 faces and 2,520 vertices; the skirt keeps 2,520, 2,550 in the GLB, 4,872
  triangles) and adds `"two_sided_suffix": "_Skirt"` to the variant's material.json; `:15` also eases the back out 15 mm,
  as D (624 vertices). No crossings at rest; check_garment no FAIL. Built: Skirt on `CHAR_BASE_AlphaTest_2S`, the rest on
  the item's material.
  - F, "Test dress F: no petticoat" (`sock-hop-test-b1`, 1.0.0.37): `SockHopTestB1.pak`, SHA-256 1afc43b586b251ad...
  - G, "Test dress G: no petticoat, fuller back" (`sock-hop-test-d`, 1.0.0.35): `SockHopTestD.pak`, SHA-256
    d974986b5d8cc990...
  - The installed paks match the builds; the profile holds each once (Version64 36028797018964005 and ...003).
- How to read them: no flash on F, the petticoat was it, and the dress drops it (G's back is then only a matter of taste);
  look up under the hem for the lace inside, and dye the skirt to see that its material copy takes the dyes.
- **F and G in game (the user, 2026-11-27):** "The removal of the petticoat made no difference. In fact I think it's the
  white bloomers that are the problem." Measured [`temp/sh/seat.py`, linear skinning of the GLB over the game's loops]: in
  the human run the bloomers come up to 2.4 mm through the skirt's held shape (proxy red 0) at her left buttock (rest
  (+0.108, 1.016, +0.118) m, 42 deg from straight behind), in 14% of the frames, 3 vertices at once: the square-ish flash.
  The elf run keeps them 1.8 mm inside; the human walk +0.3 mm (2%), the sneak +1.0 (her right). The earlier rear check
  (`temp/sh/room.py`) had found the same +2.4 mm but labelled +x her right (+x is her left) and passed it as belt height.
  The bloomers stand 0.5 mm off the skin there (`tools/create_sock_hop_bloomers.py`), so pulling them in would bring her skin
  through; their weights lean half on the thigh over z .87-1.06 (stage 4), which carries them back in the human run's
  longer hip swing. D's and G's ease started at z 1.03 and moved this spot only about 1 mm.
- **Test dresses H and I** (installed 2026-11-27): the skirt's back eased out 6 mm [mine] from z 1.15 down, whole from 1.07
  (`--eased=sock-hop-test-d:6@1.15/1.07`, `--unlined=sock-hop-test-b1:6@1.15/1.07`; `@<top>/<full>` new); no crossings at
  rest, check_garment no FAIL. In every HUM_F loop on hand (22) no bloomer vertex in the held seat comes nearer the skirt
  than 1 mm; the run's worst spot is now -2.7 mm (was +2.4), walk -5.6, sprint -5.0, sneak -4.0. The large pokes left are
  low on the sides (z .80-.91, red .43-.85, free cloth the leg colliders hold out), the same on the dress as on H.
  - H, "Test dress H: roomier seat" (`sock-hop-test-d`, 1.0.0.36): the dress with its petticoat. `SockHopTestD.pak`,
    SHA-256 1539bb103410f9df...
  - I, "Test dress I: roomier seat, no petticoat" (`sock-hop-test-b1`, 1.0.0.38): F's skirt, eased. `SockHopTestB1.pak`,
    SHA-256 844894aad23c4c87...
  - The installed paks match the builds; the profile holds each once (Version64 ...004 and ...006).
- How to read them: no flash on H, the seat's room was it, and the dress takes the ease; I shows the skirt without its
  petticoat, for the look inside.
- **H and I in game (the user, 2026-11-27):** "the roomier seat fixed the problem. The petticoat isn't an issue so keep
  it." The ease (6 mm from z 1.15, whole from 1.07) is now the dress's own in `tools/export_sock_hop.py` (REAR_EASE,
  EASE_TOP, EASE_FULL); not yet built into the dress.
- **The crouch clip** (the user's screenshot, a crouch, 2026-11-27): white at her upper thigh and hip, through the skirt's
  side: the bloomers. The user asked to swap them for a skimpy bikini. Measured [`temp/sh/front.py`; the body's own skin and
  weights from the workbench, `temp/sh/dump_body.py`]: the bare skin under the bloomers comes through the skirt's skinned
  shape by about as much, in the same places: sneak, her left side z .80-.88, bloomers +56 mm, skin +55; pick-up +92 / +87;
  inspecting a corpse +92 / +86. Most of that is free cloth (red 1), where the thigh colliders decide. In partly held cloth
  the skin with its own weights comes through further than the bloomers: inspecting a corpse, her left rear z .88-.96,
  bloomers +11 mm, skin +35; side +10 / +41. So a bikini over bare skin turns the white skin-coloured, no smaller, and
  worse behind in crouches. The bloomers are on `Cloth_Tertiary` with the lace (`tools/texture_sock_hop_dress.py`); on the
  skirt's `Cloth_Secondary` a poke would take the skirt's colour, dyes included. Asked the user which: "Black bloomers".
- **Black bloomers** (2026-11-27): `tools/texture_sock_hop_dress.py` gives them the felt's tone (0.55) on `Cloth_Secondary`,
  cotton's height and roughness kept; the dress's maps rerun (133 s; BM and MSK change, NM and PM don't; the solved black
  0.0246 -> 0.0247 in material.json). Read back from the maps at the bloomers' UVs: MSK as the skirt's black, BM 0.52.
  Metadata stripped.
- **Test dress J: black bloomers** (`sock-hop-test-b1`, 1.0.0.39, installed 2026-11-27 in place of I): the dress as it now
  stands, with its petticoat, the seat ease and black bloomers (`--variants=sock-hop-test-b1:100`). No crossings at rest.
  `SockHopTestB1.pak`, SHA-256 2d5308d958209889...; matches the installed pak; the profile holds it once (Version64
  36028797018964007). H (white bloomers, same seat) stays installed beside it, to compare in the same crouch.
- **Matte scarf** (the user, 2026-11-27, before J was judged): "can you make the scarf less shiny? I feel like it should not
  be reflecting light like it does." Its roughness was mine, 0.55 (0.48-0.64 with the crepe satin's spread); now 0.85
  [mine], near the bloomers' cotton (0.88): 0.78-0.94 (`tools/texture_sock_hop_dress.py`, SCARF rough, `--scarf_rough`;
  clipped at 0.98). Maps rerun (110 s; PM changes).
- **Test dress K: black bloomers, matte scarf** (`sock-hop-test-b1`, 1.0.0.40, installed 2026-11-27 in place of J): J with
  the matte scarf. `SockHopTestB1.pak`, SHA-256 caf7a501c5afde9b...; matches the installed pak; the profile holds it once
  (Version64 36028797018964008).
- **K in game (the user, 2026-11-27):** "scarf is perfect now. The black bloomers helped but there is still something white
  occasionally popping through" (a screenshot: a small white patch with a dark mark at her side, just under the belt, in a
  crouch). Not the badge (on the belt's back) and not a fold: in linear skinning no outer skirt triangle turns against its
  normals in the sneak, the pick-up, inspecting a corpse or either run (`temp/sh/fold.py`), so it is unexplained (the
  simulation, most likely). The user: "Its not consistent. Let's move on. I don't want to waste any more time on this."
  Accepted as it stands.
- **Release build 1.0.0.34** (`projects/sock-hop/bundle.json`, 2026-11-27): B2's hands, the underwear masks, the 6 mm seat,
  black bloomers, the matte scarf, the petticoat kept. Against 1.0.0.33 (both extracted): the dress's GR2 and its BM, MSK
  and PM change; its materials only by the solved black (0.0246 -> 0.0247); the shoes', icons' and root templates' LSF
  files differ in bytes only (identical as LSX); 28 files match. The dress's skirt, body and proxy are H's to the bit.
  Toolkit dry run lists the same files, meta Version64 36028797018964002; not applied (the game was running).
- **Dyes on K (the user, 2026-11-27):** "Dyes work too": the skirt with its black bloomers and the scarf.

## Sock Hop Outfit: tieflings' bare legs, 1.0.0.34 rebuilt and deployed (2026-11-27)

- **Report (the user, 2026-11-27):** "tieflings are a problem because their legs are different."
- **Cause, measured:** Tiefling Female reaches the HUM_F fit (DefaultParent; neither parent lists her), so the dress's thigh
  piece and the shoes' lower legs drew her legs with the human body's skin material (`5e46e917`). Her body,
  `TIF_F_NKD_Body_A`, has its own (`b3b205a0-3570-c06c-65a9-df9b95afc435`, CHAR_Skin_Body, its own virtual texture). Her legs
  aren't the cause: LOD0 against HUM_F's, within 1-5 mm on the leg (median 0.2-1.0 mm by band), the same hide regions
  triangle for triangle, and the same UVs at the thigh piece's vertices. Feet (toes up to 22.6 mm longer) and seat (tail)
  differ, both covered. Evidence: `docs/developer-handbook.md`, "A bare-skin piece needs the tiefling body's own material".
- **The Queen set (the user pointed at it):** each item with bare skin has a TIF_F visual: the same meshes, the skin on the
  tiefling material; its gloves and headwear leave tieflings on the human fit.
- **Fix:** the builder's skin twin (`SKIN_TWINS`, `docs/windows-workflow.md`, "skin_suffix"); unit tests 98 OK. Release
  1.0.0.34 rebuilt: `TIF_F_ARM_SockHopDress_Body` and `TIF_F_ARM_SockHopShoes_Body` on the HUM_F GR2s, skin objects on the
  tiefling material (every LOD of the shoes), everything else as HUM_F's; both root templates map Tiefling Female to them
  with a zero ParentRace entry. Against the earlier 1.0.0.34: visuals and root templates change; materials, textures,
  icons and GUI metadata differ in bytes only (identical as LSX); the logo is the new Shadowheart thumbnail
  (`projects/sock-hop/art/modio/SockHopOutfit-items-1920x1080.png`, already free of metadata).
- **Deployed:** `SockHopOutfit_63b941e6-13a6-107c-8507-9b6b92e5cce0.pak`, SHA-256 222852fd874f240d...; matches the
  installed pak; profile Version64 36028797018964002.
- **In game (the user, 2026-11-27):** "tiefling legs look good now, go ahead with the sync." Passed.
- **Toolkit sync applied** (2026-11-27 19:37): 12 files changed (the visuals, materials, textures, icons, root templates
  and GUI metadata), 32 already matched, meta Version64 36028797018964002; a fresh dry run then matched all 44. An earlier
  apply at 19:16 had carried the first 1.0.0.34 with the new thumbnail but no tiefling visuals; nothing was published from
  it. Backups in `projects/sock-hop/toolkit-backup/`.
- **Test dresses removed:** SockHopTestB1 (K) and SockHopTestD (H) left the profile (16 lines, the rest byte for byte,
  backup `modsettings.lsx.before-test-removal-20261127-193758`) and their paks moved to each project's
  `dist/retired/20261127-193758/`.
- **Publish Local 1.0.0.35** by the user 2026-11-27 (`SockHopOutfit_63b941e6-13a6-107c-8507-9b6b92e5cce0.pak`, 30,801,204
  bytes, written 19:42, file MD5 8f812d5de41747c4..., meta MD5 ab4220510bf8f97d1708da6251aeb6ba), audited against the build
  by SHA-256 of every extracted file: 44 files, ours less the top-level `.loca`; a re-saved `GUI/metadata.lsf` and
  `meta.lsx`; the other 42 the same, the tiefling visuals and `mod_publish_logo.png` (byte-identical to `art/modio`, the
  Shadowheart thumbnail) included. The meta has Version64 36028797018964003 (1.0.0.35), two `Script` entries, no
  TargetModes, FileSize 30689011 (the previous pak's) and PublishHandle 0. The six English strings are the final text.
- **Profile raised** with BG3 and the Toolkit closed: Version64 36028797018964002 -> 36028797018964003, MD5 set; the other 20
  entries byte-identical, the file parses and keeps its CRLF. Backup `projects/sock-hop/dist/deployment-backups/20261127-194450/`.
  The Mods folder holds one Sock Hop pak (and deploy's older `.pre-outfits` copy).

## Sock Hop Outfit: the thumbnail redone, Publish Local 1.0.0.38 (2026-11-27)

The user redid the mod.io thumbnail ("the image model made so many edits to it that it looked like a heavily compressed
JPEG image"); the other session's record is in `projects/sock-hop/review/thumbnail-validation.md`.

- **Build and sync:** the bundle at 1.0.0.37 (Version64 36028797018964005), built and synced with BG3 and the Toolkit
  closed (20:53; backup `projects/sock-hop/toolkit-backup/20261127-205348`). The other session had synced twice before
  (20:49, 20:51); this sync made the workspace match the build in `dist/` again: a fresh dry run matched all 44 files.
  The workspace's `mod_publish_logo.png` and `Projects/<Folder>/thumbnail.png` are byte-identical to
  `art/modio/SockHopOutfit-items-1920x1080.png`.
- **Publish Local 1.0.0.38** by the user (20:56:18, 30,783,860 bytes, file MD5 `c1b7c8213ef91a44...`, meta MD5
  `e4e17ebd7685fe31c8f462b98bac426b`), audited against the build by SHA-256 of every extracted file: 44 files, ours less
  the top-level `.loca`; a re-saved `GUI/metadata.lsf` and `meta.lsx`; the other 42 the same, the logo included. The
  meta has Version64 36028797018964006 (1.0.0.38) and keeps PublishHandle 6558386.
- **Profile raised** with BG3 and the Toolkit closed: Version64 36028797018964004 -> 36028797018964006, MD5 set,
  PublishHandle kept; the other 41 entries unchanged. The profile had been rewritten at 20:14 with LF endings (350
  lines, 42 entries; it was CRLF before), so the raise kept LF. Backup of the pak and profile:
  `projects/sock-hop/dist/deployment-backups/20261127-205822-publish-local-1.0.0.38/`.
- **mod.io page logo:** the user uploaded the new image on the website (2026-11-27: "just updated the mod.io thumbnail
  image"); not read back from mod.io here.
- **Live publish held** by the user ("I'm holding off publishing live"). The live file stays 1.0.0.36, with the old card
  in its pak; Publish Local 1.0.0.38 is what the profile loads. Not yet looked at in game: the Mod Manager card.

## Mosh Pit Outfit: rebuilt from nothing, 1.0.0.5 to 1.0.0.7; passed in game (2026-11-29)

The whole outfit was rebuilt on 2026-11-29 with the object-first method (`docs/reference-pack-workflow.md`); the first
build (1.0.0.4) is shelved and its approvals no longer stand. Body Type 1 (`HUM_F`), three items: Crop Top and Cutoffs
(camp clothes), Wraps and Glove (underwear slot), Buckle Boots (camp shoes).

- **1.0.0.5.** Materials from four swatches, wear painted over flat renders and read back, emblem pictures, cast buckles,
  real rips in the back pockets (`tools/texture_mosh_pit.py`, `tools/export_mosh_pit.py`). The user: "this looks damn near
  perfect"; only the frayed edges, drawn by script, looked "a bit odd".
- **1.0.0.6.** Frayed edges from a painted strip (`--fray=painted`). The user: "The shorts look great. But the vest piece,
  I think, looks the same as before", then "The problem is they are hair-like. If possible maybe make them less frequent?"
- **1.0.0.7.** The top's edges from a second strip with a few thick tufts. The user: "I think this all looks great. I tried
  the outfit on half-elf, human, elf, and tiefling and see nothing wrong."

What that covers: the look and fit of all three items on those four races. Not reported on, and so not known: single dye
channels, the sit pose (the offline pose test had the shorts' front and pocket bags crossing at the hip crease), deep
bends, and how the distance versions look. Body masks are the first build's: the top hides the underwear regions, the
boots the feet, the wraps nothing. Drow share the mesh and were not named. No tiefling skin twin was needed: the items
hold no skin piece.

- **1.0.0.8 and 1.0.0.9 (not yet seen in game).** 1.0.0.8: the item icons and the bag ("Mosh Pit Milk Crate").
  1.0.0.9: the maker's badge pressed into the belt's back, black on black, on her right of the centre belt loop (the
  user: "put the maker's badge on the belt on the backside. as always, make it discreet"). Its patch of the belt (48
  faces, 80 x 42 mm) was moved to free room at 10 texels a mm (`tools/uv_mosh_pit.py --badge`; every other UV unchanged
  by hash; fill 52.1 to 53.6 %); press 0.17 mm, roughness +0.14, 0.20 darker, the Sock Hop belt's values
  (`tools/texture_mosh_pit.py`, "the maker's badge"; `projects/mosh-pit/review/stage6-badge.png`). Export gates clean,
  distance versions rebuilt. To check in game: that it reads the right way round and is faint enough.
- **1.0.0.10 (built, not installed: the game was running).** The mod.io thumbnail is in the pak as
  `mod_publish_logo.png` (`projects/mosh-pit/thumbnail-brief.md`). 1.0.0.9 stays installed.

## Mosh Pit Outfit: Toolkit identity, 1.0.0.11 built and synced (2026-11-29)

The user created the Toolkit project `MoshPitOutfit` on 2026-11-29. The Toolkit named the module folder
`MoshPitOutfit_ef779f6c-cc7d-2d00-1e77-6b936d59ee29` and gave it module UUID `ef779f6c-cc7d-2d00-1e77-6b936d59ee29`. The
bundle adopted both, as the other outfits did. The earlier UUID, `38389d91-8c27-4103-86a9-c68936c1d90d`, is retired; never
reuse it. Item template UUIDs and handles are unchanged.

- **Build 1.0.0.11** (`projects/mosh-pit/dist/MoshPitOutfit_ef779f6c-cc7d-2d00-1e77-6b936d59ee29.pak`, 84,557,701 bytes):
  61 files, the banks in `Content/[PAK]_MoshPitOutfit`, the thumbnail as `mod_publish_logo.png`. Content as 1.0.0.10, with
  the summary's last sentence now "In a crate in the Tutorial Chest." (250 characters).
- **Retired:** the 1.0.0.10 build pak is in `projects/mosh-pit/dist/retired/`. The installed `MoshPitOutfit.pak` and its
  `.pak.pre-outfits` copy were moved, not deleted, with BG3 and the Toolkit closed, to
  `projects/mosh-pit/dist/deployment-backups/` (the folder dated 2026-11-29 19:25), with the profile as it was. The Mods
  folder holds no Mosh Pit pak until Publish Local. The profile still lists the old entry; it is replaced in place once
  the Publish Local pak exists.
- **Toolkit sync:** 60 new files and the Toolkit's `meta.lsx` with the build's name, author, description and Version64
  (36028797018963979, 1.0.0.11), applied with BG3 and the Toolkit closed. A second dry run finds nothing new or changed.
  The project's `thumbnail.png` is byte-identical to `art/modio`. Backup: `projects/mosh-pit/toolkit-backup/20261129-192533`.
- **Next:** the user's Publish Local (it will write 1.0.0.12), then the audit of its pak and the profile entry. Saves
  holding the old module's items will show them missing; take fresh ones from the Tutorial Chest.
- **Publish Local 1.0.0.12** by the user 2026-11-29 (`MoshPitOutfit_ef779f6c-cc7d-2d00-1e77-6b936d59ee29.pak` in the Mods
  folder, 83,223,638 bytes, file MD5 69ff77c86960940d..., meta MD5 984654d2abd862a4b4bb84d4d9ce9d63), audited against the
  build by SHA-256 of every extracted file: 60 files, ours less the top-level `.loca`; a re-saved `GUI/metadata.lsf` and
  `meta.lsx`; the other 58 the same, `mod_publish_logo.png` included (byte-identical to `art/modio`). The meta has
  Version64 36028797018963980 (1.0.0.12), the two `Script` entries, FileSize 0 and PublishHandle 0. The eight strings in
  `english.xml` are the items' and the crate's names and tooltips as authored. A copy of the pak is in
  `projects/mosh-pit/dist/publish-local/`.
- **Profile raised** with BG3 and the Toolkit closed: the retired entry was replaced in place (folder, UUID, Version64,
  MD5), four lines changed, 246 lines before and after, CRLF kept, the file parses. Backup:
  `projects/mosh-pit/dist/deployment-backups/20261129-192749/`. The Mods folder holds one Mosh Pit pak.
- **To check in game,** with fresh items from the Tutorial Chest: the mod loads, the crate and the three items work as in
  1.0.0.10, the badge on the belt's back and its reading direction, dyes, and the Mod Manager card. The next build must
  be above 1.0.0.12.
- **1.0.0.12 in game (the user, 2026-11-29):** "I checked the badge -- looks good. dyes work." The Mod Manager card
  shows only once the mod is on mod.io, so it is not seen yet.
- **Published live 2026-11-29 as 1.0.0.13, mod.io ID 6563990** (the user: "I published live"). The uploaded pak in the
  Mods folder (83,223,637 bytes, file MD5 b25881d967e6382c...) audited against the build by SHA-256 of every extracted
  file: 60 files, the same three allowed differences as Publish Local 1.0.0.12, the logo byte-identical to `art/modio`.
  Its meta has Version64 36028797018963981 and PublishHandle 6563990; the workspace's `meta.lsx` has the same. Profile
  entry raised to that version and handle with BG3 and the Toolkit closed (two lines changed, line count and CRLF kept;
  backup in `projects/mosh-pit/dist/deployment-backups/`). The pak is backed up in `projects/mosh-pit/dist/published/`.
  The manifest is at 1.0.0.13 to match; the next build must be above it. The page itself was not read here.

## Hello Owlie Outfit: Toolkit identity, 1.0.0.23 built and synced (2026-11-30)

The user created the Toolkit project `HelloOwlieOutfit` on 2026-11-30. The Toolkit named the module folder
`HelloOwlieOutfit_fb33c543-42b2-8be2-36df-d7caa02761d6` and gave it module UUID `fb33c543-42b2-8be2-36df-d7caa02761d6`.
The bundle adopted both. The earlier UUID, `16c7a2f1-901d-47a0-8759-f9e90aa9ea90`, is retired; never reuse it. Item
template UUIDs and handles are unchanged.

- **Build 1.0.0.23** (`projects/hello-owlie/dist/HelloOwlieOutfit_fb33c543-42b2-8be2-36df-d7caa02761d6.pak`,
  101,254,538 bytes): 65 files, Version64 36028797018963991. Content as 1.0.0.22 with the thumbnail as
  `mod_publish_logo.png` (byte-identical to `art/modio`), the new summary (246 characters) and the jacket item's
  tooltip saying "quilted" where it said "padded". The eight strings read from the pak's `english.xml`.
- **Retired:** the 1.0.0.22 build pak is in `projects/hello-owlie/dist/retired/`. The installed `HelloOwlieOutfit.pak`
  and its `.pak.pre-outfits` copy were moved, not deleted, with BG3 and the Toolkit closed, to `projects/hello-owlie/dist/deployment-backups/20261130-183323-retire/`, with the
  profile as it was. The Mods folder holds no Hello Owlie pak until Publish Local. The profile still lists the old
  entry; it is replaced in place once the Publish Local pak exists.
- **Toolkit sync:** applied with BG3 and the Toolkit closed; a second dry run finds nothing new or changed. The
  Toolkit's `meta.lsx` has the build's name, author, description and Version64; the project's `thumbnail.png` is
  byte-identical to `art/modio`. Backup: `projects/hello-owlie/toolkit-backup/20261130-183322`.
- **Next:** the user's Publish Local (it will write 1.0.0.24), then the audit of its pak and the profile entry. Saves
  holding the old module's items will show them missing; take fresh ones from the Tutorial Chest. To check in game:
  the maker's badge on the belt's back, dyes, the jacket's tooltip.
- **Publish Local 1.0.0.24** by the user 2026-11-30 (`HelloOwlieOutfit_fb33c543-42b2-8be2-36df-d7caa02761d6.pak` in the
  Mods folder, 100,045,347 bytes, meta MD5 d764a39273c8b84a295b6137f2418c08), audited against the build by SHA-256 of
  every extracted file: 64 files, ours less the top-level `.loca`; a re-saved `GUI/metadata.lsf` and `meta.lsx`; the
  other 62 the same, `mod_publish_logo.png` included (byte-identical to `art/modio`). The meta has Version64
  36028797018963992 (1.0.0.24), the two `Script` entries and PublishHandle 0. `english.xml` holds the eight strings as
  authored. A copy of the pak is in `projects/hello-owlie/dist/publish-local/`.
- **Profile raised** with BG3 and the Toolkit closed: the retired entry was replaced in place (folder, MD5, UUID,
  Version64), four lines changed, 183 lines and 21 entries before and after, LF kept, the file parses. Backup:
  `projects/hello-owlie/dist/deployment-backups/20261130-183841/`. The Mods folder holds one Hello Owlie pak.
- **To check in game,** with a fresh gift bag from the Tutorial Chest: the mod loads, the bag and the three items work
  as in 1.0.0.22, the badge on the belt's back, dyes, the jacket item's tooltip. The next build must be above 1.0.0.24.
- **1.0.0.24 in game (the user, 2026-11-30):** "Looks good". Nothing more specific was said about the badge, the dyes
  or the tooltip.
- **Published live 2026-11-30 as 1.0.0.25, mod.io ID 6565762** (the user: "I published live"). The uploaded pak in the
  Mods folder (100,045,347 bytes, file MD5 34efdf9b076c7c7a...) audited against the build by SHA-256 of every extracted
  file: 64 files, the same three allowed differences as Publish Local 1.0.0.24, the logo byte-identical to `art/modio`.
  Its meta has Version64 36028797018963993 and PublishHandle 6565762; the workspace's `meta.lsx` has the same. The pak
  is backed up in `projects/hello-owlie/dist/published/`. The manifest is at 1.0.0.25 to match; the next build must be
  above it. The page itself was not read here.
- **Profile entry raised** with BG3 and the Toolkit closed, after the user closed the Toolkit: Version64
  36028797018963993 and PublishHandle 6565762, two lines changed, line count, endings and the other entries kept, the
  file parses. Backup: `projects/hello-owlie/dist/deployment-backups/20261130-192148/`.

## Mosh Pit Outfit on Body Type 3, 1.0.0.14 to 1.0.0.16 (2026-12-01)

Tested by the user on Karlach (a strong tiefling), with the Outfit Pack enabled beside the single mod.

- **1.0.0.14** (HUM_FS refit, `tools/refit_mosh_pit.py`): Karlach drew the vanilla camp clothes. The Outfit Pack
  1.0.0.8 loaded after the mod with the same item templates, Body Type 1 only. With the pack rebuilt (1.0.0.9):
  "This is almost perfect", but "her back is clipping a bit through the vest at the bottom area".
- **1.0.0.15** (the top cleared over `TIF_FS_NKD_Body_A`, the strong tiefling's own body; pack 1.0.0.10): "the shirt
  looks perfect now"; the leg wraps "look fine"; "the arm wraps and gloves have some clipping in places, as if they
  are a bit too small".
- **1.0.0.16** (arm pieces and glove cleared over the tiefling body; pack 1.0.0.11): "I think that looks good. I
  don't see anything wrong".

Then, on 1.0.0.16, the user: "I checked all various large body types (female) and they all check out good." Which
races that covers wasn't listed (half-orc women reach this mesh through DefaultParent). Not looked at: a Body
Type 1 character after the change. The claw tips at the glove's fingertips, visible in a render, were not remarked on.

**Publish Local, 2026-12-01.** The user ran Publish Local on both. Audited with `tools/audit_publish_local.py`
(every file by SHA-256): Mosh Pit 1.0.0.17 (MD5 495ee95e…, PublishHandle 6563990, 63 files) and the Outfit Pack
1.0.0.12 (MD5 6c639777…, 460 files) differ from the builds only in `meta.lsx`, `GUI/metadata.lsf` and the top-level
`.loca`; logos identical. Profile entries raised to those versions and MD5s (4 lines changed, 22 entries and CRLF
kept; backups in each project's `dist/deployment-backups/`). Not published live.

**Mosh Pit published live, 2026-12-01** (the user: "I published Mosh Pit Outfit live. The Pack I have not published
yet"). The uploaded pak in the Mods folder (89,081,375 bytes, SHA-256 2ac7ff77b74d98b…) is 1.0.0.18, Version64
36028797018963986, PublishHandle 6563990, 63 files; `tools/audit_publish_local.py mosh-pit` passes with the same three
allowed differences, logo identical. Backed up as `projects/mosh-pit/dist/published/MoshPitOutfit-1.0.0.18-modio-6563990.pak`.
The manifest is at 1.0.0.18 to match; the next build must be above it. The profile had no Mosh Pit entry at the time
(`modsettings.lsx` rewritten 17:58, the Toolkit open), so none was raised. The page was not read here. The Outfit Pack
stays at Publish Local 1.0.0.12, not on mod.io.

## Harlequin Outfit: Body Type 1, in game and Publish Local 1.0.0.15 (2026-12-01)

Three items in the Harlequin Pouch: the Harlequin Motley (camp clothes), the Harlequin Heels and Stockings (camp shoes)
and the Harlequin Glove (Underwear slot), for `HUM_F`. Not on mod.io yet.

| Build | What the user saw |
|---|---|
| 1.0.0.1 | Motley only. The pendant "glued to the chest"; the straps "disconnected". |
| 1.0.0.2 | Pendant on the choker's weights, strap ends lapped onto the cloth: "That looks better", still "somewhat disconnected" zoomed in. |
| 1.0.0.3 | Straps rebuilt as continuations of the edge piping: "That looks absolutely perfect ... absolutely the way to do straps in the future". |
| 1.0.0.4 | Heels and stockings added: "The legs look great". The Motley's raised interior strips showed as "disconnected gold strands". |
| 1.0.0.5-7 | The band and interior gold lines painted in the texture: "the painting looks good"; lines run on under the crotch (1.0.0.6); the line at the band's corner joined (1.0.0.7): "That looks fantasticc". |
| 1.0.0.8-9 | Glove added: "looks really good"; the gold band's uneven highlight fixed by flattening the mesh there (1.0.0.9): "This is now perfect". |
| 1.0.0.13 (Publish Local) | "gloves looks fine on tiefling. no prbolems." |

- Seen on every Body Type 1 race (the user, 2026-12-01, Publish Local 1.0.0.15: "I've checked all compatible races. they
  all look fine"). Not seen: dyes; an existing save's chest.
- Toolkit identity `cb4dfc5e-151d-08d5-5d80-2e048f11d475`, adopted at 1.0.0.12; the earlier test module (`aaa12301`)
  and its profile entry were retired by hand (backup `projects/harlequin/dist/deployment-backups/20261201-203111-retire-old-identity`).
- Publish Local 1.0.0.13 and 1.0.0.15 audited with `tools/audit_publish_local.py`: 58 files the same; only ours has the
  top-level `.loca`; `GUI/metadata.lsf` and `meta.lsx` differ, as on every Toolkit pak; the logo is byte-identical to
  `projects/harlequin/art/modio/`. 1.0.0.15: Version64 36028797018963983, MD5 5aad667060a43d6739d262b3eff643c3,
  PublishHandle 0. The profile entry already carried both values (written by the game or the Toolkit), so no raise
  was needed. The pak is backed up under `projects/harlequin/dist/deployment-backups/`.
- Release art and text: `projects/harlequin/icon-brief.md`, `thumbnail-brief.md`, `publishing/modio-listing.md`.


## Kunoichi Outfit: the top made to measure, 1.0.0.3 seen in game (2026-12-04)

Built and deployed 2026-12-04: the Top and Skirt item with the made-to-measure top (drafted from Body Type 1's
measurements, sewn and draped in Marvelous Designer, thickness added; `docs/developer-handbook.md`, "Garments made to
measure"), its bands and collar, the side lacing and three bows, on flat placeholder maps (no texture look yet: the
user's option 1). The installed pak matched the build (sha256), the profile showed 1.0.0.3.

The user, in game: "that actually looks pretty good. It looks more natural, like the clothing is actually resting on
the body rather than being, like I said previously, "painted" on." Body Type 1, the race not named. Not yet checked:
the other Body Type 1 races, the texture look (to be discussed), the headband tails A/B.

### 1.0.0.4: the top's satin, three tests in the bag (built and deployed 2026-12-04, not seen in game yet)

Trial b's painted wrinkles (front view only, 0.5 mm at p95) on the top, under three materials, as test items D, E and F
(`projects/kunoichi-clothes-{d,e,f}`, the clothes GLB under each module's names; the rest of each item is 1.0.0.3's flat
build). Trial b itself, at roughness 0.55, read as leather in Blender (the user: "the material itself looks, again,
like leather"); the sheet is `projects/kunoichi/review/paint-trial-c.png`.
- D: roughness 0.85, no weave. E: 0.85 with a 1 mm twill (`--weave=1.0`, 45 deg, 0.06 mm, tone 0.20). F: the twill at 0.70.
- How to read it: if D and E look alike at play distance, the weave only matters up close and roughness decides; if
  F still reads as leather in game, the sheen has to come from somewhere other than gloss; if D looks flat or cotton-like
  and F looks like satin, the answer is between 0.70 and 0.85.
- The installed pak matched the build byte for byte; the profile showed 1.0.0.4. Only the front was painted: the back
  and sides of the top carry no wrinkles yet.
- Seen in game 2026-12-04, Body Type 1. The user picked D: "D looks the best. closest to what I imagine the source
  picture looks like". So roughness 0.85 and no weave; the twill (E) and the extra gloss (F) were not better.

### 1.0.0.5: test D as the Top and Skirt, the sides painted too (built and deployed 2026-12-04, not seen in game yet)

D's material (roughness 0.85, no weave) with the top's wrinkles painted from three views: the front and both sides
(`out/paint-top-90.png`, `paint-top-270.png`; the back is bare). Sheet: `projects/kunoichi/review/paint-sides.png`.
Height steps 433 (243 with the front alone). The rest of the item is still the flat placeholder; the test items D-F
are out of the bag. The installed pak matched the build byte for byte; the profile showed 1.0.0.5.
- Seen in game 2026-12-04 (Body Type 1, elf): the user, "I think the top looks great", but of the white back band:
  "that white strip piece in the back doesn't make sense. it's not really attached to anything. can we just remove it?"

### 1.0.0.6: the back band removed (built 2026-12-04; not installed: the game was running)

`tools/kunoichi_drop_back_band.py` took the band out of KN_TopBands (1,164 faces); the drape is unchanged and the side
cords cross the bare back to the bow, as the pack's back A. 114 cord vertices that lay on the band now sit about 4 mm off
the skin (median 6.4 mm from the skin to the cords' centres, 2.2 mm cord radius). Crossings by design 7358 -> 7310.

### 1.0.0.7: the wrap laps down over the hem band (built and installed 2026-12-04, not seen in game yet)

The user, on drape b: "the top half needs to completely overlap the bottom". The front band now runs down over the
other side's hem band to the garment's bottom edge and ends at her right side by the lacing, its end sewn along that
hem band's bottom edge (MD drape d). The back band stays out (1.0.0.6). Sheet: `projects/kunoichi/review/wrap-d-clay.png`.
- Drape: stretch against the pattern -2.5 to +5.7 % (bands), nothing inside the skin at frame 600.
- Import (`tools/import_kunoichi_made_top.py` `cut_laps`): of the two pieces at each lap only the outer shows, so the
  hem band under her left band (85 faces) and her right band under her left hem band (73) are cut away; the two hem
  bands' one shared point is split. Band self-crossings at rest 83 (4 at the visible lap).
- Cords and bows refitted; the nape bow's loops laid over the strap (`over_band`, downward window): bow x top 102
  (1.0.0.5: 98; 273 when laid point by point).
- UVs: the bands 8 islands, no flips, overlap 280 cells. Wrinkles repainted from three views on the new drape
  (`refpack/out/paint-top-*.png`, $0.21), relief p95 0.38 mm, roughness 0.85 (test D).
- Export: 95,180 triangles; crossings by design 4314 (the nape bow rebuilt with fewer self-crossings). Distance
  versions rebuilt.
- Pose check (game loops) against drape b: top x bands 336 -> 127, bands self 593 -> 415. New: the front hem band
  5.9 mm into the body at one frame of inspect (14 triangles, x +3 cm, pack 128.6 cm). Watch for it in game.
- Installed: the pak matches the build byte for byte, the mod list reads 1.0.0.7. Not committed.

### 1.0.0.8: the lap lies on the body (built, installed and seen in game 2026-12-04)

In game on 1.0.0.7 the user saw the band's lapped end at her right side look "detached" (side view) and "crumpled up"
(front 3/4). Causes and fix: `docs/developer-handbook.md`, "A hidden layer is cut from under everything that covers it".
Import only (`tools/import_kunoichi_made_top.py` lay_lap, cut_laps); the MD drape (d) is unchanged.
- Her right hem band is cut from under her left band, her left hem band and her left panel's corner (all but an
  8-face tail at the side, which is kept); the band's end lies on that hem band's surface (moved up to 4.4 mm); every
  piece within 12 mm of the band's seam corner is smoothed together (the fin went; a dimple of about 2 mm stays).
- Workbench crossings: bands 83 -> 23, top x bands 108 -> 96; export gate 4314 -> 4247.
- Wrinkles repainted from new bases (3 image calls, $0.21; $1.39 of $10 spent). UV gate clean.
- Clay, 1.0.0.7 against the fix at the user's two views: `projects/kunoichi/review/lap-fix-clay.png`.
- Installed pak matches the build; profile version 1.0.0.8. Workbench backup of 1.0.0.7: `kunoichi-1007.blend`.
- The user showed the diagonal trim blending into the front hem from her right three-quarter view. The two strips
  share a welded edge there, so the upper binding has no visible finished edge.

### 1.0.0.9: separate overlap and fastenings (2026-12-04)

- The upper binding has its own turned edge. The hem allowance tucks beneath it and stays stitched at the panel corner.
  The short side laces join the longer back runs at small knots. The nape has a separate strap opening and a metal
  hook and eye above the red bow. [Before and after](../projects/kunoichi/review/top-closures.png).
- Released a copy of drape d in Marvelous Designer with the old back band removed and no lacing tension. The hem
  bands moved a median 20.6–29.7 mm in 360 frames. This checks the need for the ties. The test does not validate a
  drape held by the finished closures. The seven-piece live scene was restored afterward.
- The three approved wrinkle paintings were rebaked on the revised UVs at test D's roughness and without a weave.
  The export checks report zero folded UV triangles and zero degenerate triangles. The close-up mesh has 95,074
  triangles and the distance meshes were rebuilt. The new cord junctions take the ribcage weights at their own location.
- Built and verified the 43-file pak. In the pose sweep (idle, walk, inspect and sneak), the repaired junctions follow
  the ribcage; cord contact with the torso still occurs in some poses. The installed pak and profile were verified at
  1.0.0.9. The user reviewed it in game on 2026-12-04 and said, "yes that looks much better." Clipping was not reported.

### 1.0.0.9: closures and the turned lap edge (made in a Codex session, installed 2026-12-04, not seen in game yet)

The user had Codex look at the top after 1.0.0.8 and judged its revisions "good enough". Its account: the halter shape
was sound, but the mesh hid which layer lay on top and what held each piece. Before/after:
`projects/kunoichi/review/top-closures.png`; also `review/wrap-overlap.png`. Logs: `reference/game/kunoichi/*-1009*`.
- Right-side lap: the diagonal binding no longer shares a welded edge with the hem band; it ends in its own rounded
  (turned) edge with the hem band tucked under it, the stitch point kept at the panel corner
  (`tools/import_kunoichi_made_top.py` `turn_lap_edge`).
- Side lacing: each short upper lace is knotted round the long run at the turn, its tail tucked into the knot (it
  had stopped short, leaving the top eyelet with nothing holding it); the knot weighted to the ribcage
  (`tools/create_kunoichi_top_cords.py`, `tools/skin_kunoichi.py`).
- Nape: the strap ends are separate under the bow (`open_nape_vent`), and a small metal hook-and-eye above the bow
  closes the collar slit (new hardware, tag 6 on the bow).
- Its check: with the hems released in MD and no lacing tension they moved 2-3 cm, so the ties have a job.
- Installed pak matches the build; profile version 1.0.0.9. Not committed.

### 1.0.0.10: every cord end finished (installed 2026-12-04, not seen in game yet)

The construction audit of 1.0.0.9 (skirt left out: it will be redone) found the top's cord ends unfinished. Fixed, on
the top only; clay and close-ups: `projects/kunoichi/review/top-1010-clay.png`; logs `reference/game/kunoichi/*-1010*`.
- Side laces: each turns about its hole's rim and goes in through the eyelet, its end 4.6 mm under the panel's outer
  face (panel 1.5 mm), hidden from 17-18 of 21 outside directions with the body; the rest look under the edge from
  behind. Painted holes widened to clear the 2.2 mm cord: 2.4 mm hole, ring to 3.6 mm (were 1.6-2.8).
- Bows (back, side, nape): loops are cord folded back with both ends inside the knot; tails start inside it. The
  back knot sits a cord's width over the runs it ties and its loops are lifted over them (they passed through the
  runs 2-3 cm from the knot). The side bow is a made bow sewn on at its knot; the left upper lace now ends in its
  eyelet like the right.
- Tassels threaded: the bead on the tail's end, the skirt growing out of the bead (were ring, bead and skirt with
  1-2 mm gaps); the skinner takes the 73-vertex skirt with its bead (`tools/skin_kunoichi.py`).
- Hook-and-eye: the hook's shank sewn 8.8 mm along her left collar (was 2.8).
- The runs no longer kink: offsets along normals smoothed along the cord, and the body's section centre smoothed in
  height (it jumped at the underbust; one back run went 7 mm backwards).
- Open edges on the top's cords 136 -> 48, nape bow 58 -> 24 (left: hidden inside beads and under the metal tips).
  Triangles 19,680 -> 19,692. Export gate 4937 -> 5017, the +80 accounted for per object (`tools/export_kunoichi.py`).
- Installed pak matches the build; profile version 1.0.0.10. Not committed.

In game (1.0.0.10) the user passed it ("yes that looks pretty good") apart from the wrap band's end at her right side:
"what is holding these together here? Velcro?" Nothing was: the end was cut on a slant to a point at the hem, and the
lowest eyelet sat above it in the panel.

### 1.0.0.11: the lapped end laced closed (installed 2026-12-04, not seen in game yet)

- The left band's lapped end is squared along the laced edge, rising 8 mm over the hem band beneath (now covered):
  42 vertices moved, most 21.4 mm (`tools/import_kunoichi_made_top.py` square_lap_end).
- The lowest right eyelet goes through that end, at the band's height (pack 128.6; the end spans 127.7-129.5), so
  the lacing holds the overlap closed (`tools/create_kunoichi_top_cords.py` lap_end). Its brass ring is painted on
  the band; the eyelet painter now picks each eyelet's holder piece. Clay before and after:
  `projects/kunoichi/review/lap-end-laced.png`; textured close-up: `projects/kunoichi/review/top-1011-textured.png`.
- Known, small: that lace makes a slight S-bend climbing the band's 3 mm edge; the two sides' lowest eyelets differ by
  about 1.7 cm in height.
- Export gate 5017 -> 5008, accounted for per object (`tools/export_kunoichi.py`). Installed pak matches the build;
  profile version 1.0.0.11, 21 other entries kept. Not committed.
- The user made the question an audit rule: "If a garment has overlapping pieces, always consider what is holding them
  in place" (AGENTS.md; the outfit skill's SKILL.md, "First, every time").

In game (1.0.0.11) the user: "this looks good enough to pass I think. however, you have this stray string tie stuck to
the side": the side bow on her left, 3 cm under the top's hem, on bare skin, held by nothing. 1.0.0.10 had cut the
cord that once led to it and called it "sewn on at its knot"; nothing measured what it was sewn to.

### 1.0.0.12: the side bow tied off at the lowest eyelet (installed 2026-12-04, not seen in game yet)

- The bow is the lowest left lace's tie-off: the lace goes in through its eyelet as before, and the knot rests on the
  panel's face over the hole (centre one knot radius + 0.3 mm out), its loops and tails tied from it, as the source
  shows the lacing ending in a bow at its foot. A separate tie through the same hole was tried first: it crossed the
  lace inside the 2.4 mm hole (223 crossing pairs), so it was dropped.
- Its loops are lifted a cord's width over the laces beneath (`over_laces`, as the back bow's `over_runs`).
- Clay beside the source: `projects/kunoichi/review/side-bow-tied.png`.
- Export gate 5008 -> 5146, all in the cords' own count, accounted for in `tools/export_kunoichi.py`; cords x top
  unchanged (360). Painted wrinkles reused from 1.0.0.11 (panels unchanged). Installed pak matches the build; profile
  version 1.0.0.12, 21 other entries kept. Not committed.

In game (1.0.0.12), 2026-12-05, the user: "okay the top looks pretty good now and we can move on." The top passes on
Body Type 1. The skirt is to be redesigned: "in game, it looks like a jester's costume"; new reference
`projects/kunoichi/reference/source/source-skirt-2.jpg`.

### 1.0.0.13: the skirt remade as two cloth panels on drawstring channels (installed 2026-12-05, not seen in game yet)

Example: the Eternal Queen dress (a front panel between the legs, a back half-skirt). The user's picks: a back
half-skirt, the front panel to the stocking tops, straight hems; drape F ("go ahead with F and bring it into the game").
- **Drape** (`tools/kunoichi_md_skirt.py`, Marvelous Designer, particle distance 12 for the game mesh): a front panel
  and a back half-skirt, each sewn to its own 30 mm channel on the tape line round the hips. The half-skirt isn't
  gathered and has flare 1.35, so it falls from the seat instead of following the cleft (6.0 mm over 4 points inside the
  hull; handbook, "A half-skirt off the seat"). Clay: `projects/kunoichi/review/skirt-md-f.png`.
- **Into the game** (`tools/import_kunoichi_md_skirt.py`): thickness 1.5 mm on the panels, 6 mm on the channels, 3 mm
  white binding on the seams and open edges; the sash cord runs through both channels and across the open hips, tied
  in a bow at her left hip (27 degrees forward of the side, pack z 109.2) with knotted ends. The old skirt, piping,
  tassels and belt are kept hidden as `v1_KN_*`. Textured: `projects/kunoichi/review/skirt-1013-textured.png`.
- **Construction audit:**

  | Piece | Held by | Over/under, and what holds the overlap | Edge finish | Ends at |
  | --- | --- | --- | --- | --- |
  | Front channel | the sash cord through it, on the tape line | over the brief; the panel's top sewn to its lower edge | folded, closed ends (6 mm) | the open hips, both sides |
  | Front panel | sewn to the front channel | over the brief, under nothing | bound, white 3 mm | the stocking tops, straight hem |
  | Back channel | the sash cord through it | over the brief's back; the half-skirt sewn under it | folded, closed ends | the open hips, both sides |
  | Back half-skirt | sewn to the back channel | over the brief and seat | bound, white 3 mm | straight hem |
  | Sash | itself, tied; runs in the channels | in the channels; over the brief at the open hips | cord, knotted ends | the bow at her left hip |
  | Fan and hip cord | the hip cord, above the channel's top | over the back channel and the half-skirt's top | — | the cord's own knot |

  It opens by untying the bow: the channels slide on the cord.
- **Cloth** (`tools/export_kunoichi.py`): the skirt is one cloth mesh, drawn (red 0/1) with a graded proxy (its inner
  face), Mulhorandi's drive (spring 25, stiffness frequency 200) with the area's wind, the Sock Hop dress's arm and hand
  colliders. Held above z 0.97: at 1.045 the rows within two rings of the free cloth stood 33-48 mm inside the body's
  colliders; at 0.97 23.3 mm at most. Graded to free over 12 cm in front and 25 behind; drawn 3,623 of 7,676 vertices free.
- **Weights:** the held part on the skin's own weights, the thighs' share kept, down to 0.97, then Mulhorandi's hang.
  Posed in the game's loops with only the held faces [measured, scratchpad `pv-base.json`/`pv-a.json`]: with the
  thighs' share on the pelvis and the hang from 0.98 (Mulhorandi's), the seat came through the held part in idle (200
  pairs) and the run (341); kept and hung from 0.97, 88 and 47; the sneak walk 441 -> 255, sit 589 -> 395; the sprint's
  thigh into the front panel 280 -> 368. All 11 loops, most pairs before -> after (scratchpad `poses-pinned.json`,
  `poses-final.json`): idle 200 -> 88, walk 314 -> 86, run 341 -> 47, sneak walk 441 -> 255, landing 509 -> 287, sit
  589 -> 395; worse where the knee lifts into the front panel: sprint 280 -> 368, pick-up 299 -> 436, inspect 514 -> 617,
  jump 405 -> 419. The channels now carry some thigh weight, so the fan's hip cord meets them in the walk and run (51 and
  68 pairs, 0 before) and the sash rises a little (inspect 547 -> 656); a channel kept on the pelvis is the next thing to
  try if either shows in game. The bow on the skin's weights instead of the channel's made the sash worse in
  every loop, so it stays on the channel's.
- **Open risks:** the sash bow sits at the front of her left hip, and the thigh comes through it as the hip flexes (run
  168 pairs, sprint 403, about 25-29 mm; the check's depth stops at 30). The fan hangs over the half-skirt's graded and
  free cloth from z 0.97 to 1.06; it crossed nothing at rest after its refit, but the swinging skirt may cut into it.
- **Fan refit:** the new skirt crossed the fan and its hip cord at rest (523 and 114 pairs); the cord now rides 1.5 mm
  over the channel's top (pack 110.9 cm) and the fan leans 11.3 degrees, top in: 0 at rest.
- **Triangles:** a cloth item gets no distance versions, so the clothes item draws 67,452 triangles at every distance
  (Body 52,108, Skirt 15,344; the proxy isn't drawn). 1.0.0.12 had distance versions.
- **Checks:** export gates pass (the joined clothes mesh counts 52 fewer self-crossings than the pieces summed, as in
  1.0.0.12: pairs touching at the top's seams); UV clothes fill 43.4%, no zero-area faces (a sash tail first unwrapped
  to a point: cut into 4 cm cells). Installed 2026-12-05: pak SHA-256 b63fa05e07d6f2cf..., profile 1.0.0.13, 21 other
  entries kept. The public description still names the old wrap skirt. Not committed.

### 1.0.0.14: the back raised over the cleft, the idle clipping gone (installed 2026-12-05, not seen in game yet)

In game on 1.0.0.13 the user saw the thighs' sides come through in the idle and the back "hanging too low off the
seat... it should just barely cover the buttocks crack".
- **Back raised** (`tools/kunoichi_md_skirt.py`, drape h, frame 300): the back channel rises 30 mm to the centre back,
  `RISE*max(0,-sin a)**2`, so the groove of the cleft is 4 mm under the hull at its new top (23 mm at the old one,
  ray-cast from behind). The channels' radii come from the hull of ray-cast sections, smoothed along the angle (a
  running max, then 6 degrees), and each channel's cut is unrolled from its placed band (area 0.996-0.998), so MD sews
  one line to one line (99%/100%). The half-skirt is cut longer by the rise, so its hem stays level (76.9-78.1 cm all
  round). Hull depth: channels 1.3 mm at most, half-skirt 3.7 (p95 0).
- **Idle clipping:** the held part keeps the skin's weights with the thighs' share down to HANG_TOP (.86, .93), and the
  hold follows the seam up to 1.004 at the centre back (`tools/skin_kunoichi.py`). Skirt against body, held faces only,
  most pairs: idle 88 -> 0, walk 86 -> 0, run 47 -> 0, sit 395 -> 77, landing 287 -> 139, inspect 617 -> 415.
- **Sash:** its open-hip spans and knot sit 2.5 mm off the tape line (`tools/import_kunoichi_md_skirt.py`
  ACROSS_CLEAR); no contact with the brief at rest. In motion it meets the body more than in 1.0.0.13 (walk 84 -> 297,
  run 168 -> 345, pick-up 433 -> 708), at her left hip by the front channel's end and the bow. Watch for it.
- **Fan and hip cord:** refitted on the channels' new top (pack 110.8-114.0), 2.5 mm off the hull. The cord against
  the skirt: walk/run 61/68 -> 0, sit 222 -> 80; against the body more at her right open hip as it flexes (landing
  0 -> 88, inspect 86 -> 152).
- **Garment review** (`docs/garment-review.md`), the first under the new rules: audits written and stamped for all four
  items (`projects/kunoichi-*/review/audit.md`), renders in `review/renders-1014/`. The reviewer's first look found the
  rising hem and a cuff-like curl at the channels' ends: both fixed. Put to the user: the half-skirt's centre-back fold,
  the step at the channel ends, the top's bust points and back tie, the footwear's five faults (thong and heel cords,
  ankle strap, legging top, piping) and the accessories' seven (headband knot, band, tails, hip cord knot, fan's hold).
- Export gate 5257 / 108 (`tools/export_kunoichi.py`). Installed: pak SHA-256 15ed671e221191d0..., profile
  36028797018963982 (1.0.0.14). Workbench backups `kunoichi-1013.blend`, `kunoichi-1014a.blend`, `kunoichi-1014h.blend`.
  Not committed.

### 1.0.0.15: the construction check, and the hip cord's winding (installed 2026-12-05, not seen in game yet)

`check_garment.py --construction` run on every Kunoichi piece; each warning answered in the items' audits
("Construction check"). It found the fan's hip cord wound inward on the half facing the body (720 edges between
opposite-facing faces, `tools/kunoichi_lib.py` ring_cord): fixed, the accessories' only change. Left and put to the
user: the brief's raw pouch edge (961 mm, under the panels at rest), the legging's single surface and raw toe edges,
and the same winding fault at the sandals' ankle straps (516 edges), the sash's channel ends (32), the top's lacing (46)
and the nape knot (16). Installed: pak SHA-256 f39cfd5e3b56fd50..., profile 36028797018963983 (1.0.0.15). Not committed.

### 1.0.0.16: the elf's thigh through the half-skirt's end (installed 2026-12-05, not seen in game yet)

In game the user saw the thigh through the half-skirt's left end at mid-thigh, on an elf only. Elves have their own
idle, walk, run and sprint (`reference/game/anims/ELF_F_Rig_DFLT_*`); the pose check had run only the human loops
(`tools/check_kunoichi_poses.py` and `tools/render_kunoichi_poses.py` now take `rig=ELF_F`). In the elf's idle the
held part's lowest rows (z .907-.93, blended into the hang) crossed the outer thigh 4.2 mm at z .915. HANG_TOP .86-.93
-> .84-.89: the whole held part keeps the skin's weights. Held skirt against body: elf idle 7 -> 0; human sit 77 -> 0,
landing 139 -> 66, inspect 415 -> 325, sneak 233 -> 198, the rest unchanged. Watch: the sash behind its bow in the elf
loops (idle 365 pairs; the bow itself stays outside the hip in the posed renders). Installed: pak SHA-256
8b91f1e1b0269734..., profile 36028797018963984 (1.0.0.16).

In game (1.0.0.16), 2026-12-05, the user: "The top and skirt now look excellent." The Top and Skirt pass on Body
Type 1. Next: the leggings and sandals.

### 1.0.0.17: the leggings and sandals rebuilt (installed 2026-12-05, not seen in game yet)

Rebuilt to the six-piece plan agreed with the user, from vanilla examples (handbook, "Vanilla examples for a toeless
stirrup stocking and a slingback sandal"): a two-faced stirrup legging with folded-back edges, a 10 mm band folded
over its top, the toe post and two 8 mm thong straps into the sole, one heel strap from the sole folded over the ankle
strap, and the ankle strap's end threaded through a slide buckle (tools/create_kunoichi_footwear.py). Garment review:
`projects/kunoichi-footwear/review/audit.md` (four reviewer looks; three questions put to the user: binding the toe
and heel edges, the toe post hidden by the touching toes, the buckle's prong and a keeper). Triangles 65,034 + 12,294
(the lifted feet). Watch in game: the buckle (its two strap layers cross 48-70 times in the idles, 0.2-0.3 mm apart)
and the top band in the sit, sneak and inspect. Installed: pak SHA-256 c5c181de07ecd24f..., profile 36028797018963985
(1.0.0.17), 21 entries.

In game (1.0.0.17), 2026-12-06, the user: "This looks pretty good", but the whole feet were red, toes included. The
lifted foot skin piece (`..._Skin`) was drawn on the item's own dyed material: the footwear's `art/material.json` never
had `"skin_suffix": "_Skin"` (the Mulhorandi sandals, Mary Janes and Sock Hop shoes have it), so it was so since the
item was first built. 1.0.0.18 adds it; the built visual now puts the skin mesh on the body's skin material
(HUM_F 5e46e917..., TIF_F b3b205a0...). Mesh unchanged, audit current. Installed: pak SHA-256 62aa60f8ff6d12d6...,
profile 36028797018963986 (1.0.0.18), 21 entries. Not seen in game yet.

1.0.0.19 (2026-12-06, the user: "giving the leggings some creasings where the legs bend, like behind the knee"; "go
ahead with the knee and ankle creases"): creases in the leggings' normal map, placed by the body's bend field
(`tools/texture_kunoichi.py`, "knit creases"; `foldlib.piece_curves` / `texel_folds`). Neither reference shows them
(the source is a front view with straight legs; the pack's back view is smooth). Behind each knee 12 creases 8 mm apart,
on the back-facing outer face, z 0.48-0.64; at the front of each ankle 17, 6 mm apart, where the foot flexes (at and
under the ankle strap: the field is 0 above it, so the source's bunching there, slack knit, is not drawn). Soft profile;
heights p5-p95 -0.13..0.13 mm (planned depth 0.9 mm knee, 0.6 ankle, full only where the bend is strongest); no
height steps. Two in the bag: Leggings and Sandals (that depth) and test item "Leggings and Sandals B" (project
`kunoichi-footwear-b`: the same GLB, module names renamed, its maps at 1.8 times the depth, p5-p95 -0.24..0.25 mm).
Close-ups side by side: `projects/kunoichi/review/leg-creases-ab.png`. Both items' skin meshes on the skin materials.
Mesh unchanged, audits current. Installed: pak SHA-256 32382720d1dbb49a..., profile 36028797018963987 (1.0.0.19).
Not seen in game yet. To decide in game: A or B (or neither); then drop the test item.
1.0.0.19 in game, the user: "I only see one version": test item B was in the bundle but not in the bag's list
(`projects/kunoichi-clothes/loot.json`). 1.0.0.20 adds it there (bag description too). Installed: pak SHA-256
06fd34577c45509b..., profile 36028797018963988 (1.0.0.20). Not seen in game yet.
In game (1.0.0.20), 2026-12-06, the user picked A: "Let's go with `A`" (the planned depth: 0.9 mm behind the knee,
0.6 mm at the ankle). 1.0.0.21 drops test item B (project, bundle entry, bag list and its .gitignore line removed).
Installed: pak SHA-256 09446263ff86bd61..., profile 36028797018963989 (1.0.0.21).
The footwear review's three questions (binding the toe and heel edges, the toe post hidden by the touching toes, the
buckle's prong, holes or keeper), 2026-12-06: the user keeps all three as they are: "these details are so small I
doubt anyone would even notice the suggested changes".

### Kunoichi skirt: the thigh through the back in the sneak walk, A/B/C in 1.0.0.22 (2026-12-06)

The user, with a screenshot from behind and above her in the sneak walk: "we have leg clipping when sneaking seen from the
rear" (skin through the back half-skirt, left of centre, about the seat's height). Measured: the half-skirt's skinned shape
is crossed at the centre back, z .875, up to 30 mm (capped) in the sneak walk (840 triangle pairs at 7.3 s), and the
renders with the cloth following the skeleton only show the panel pulled over the seat with the thigh through its lower
edge (`tools/render_kunoichi_poses.py` view `seat-above`). There the proxy's 25 cm rear grade still holds the cloth: free
0.12 at z .94-.97, 0.24 at .91, 0.37 at .88, 0.49 at .85 (medians). Same reading as the Sock Hop sneak (references/cloth.md
§4: keep the grade short where the body passes the skinned shape in crouches).
- **1.0.0.22** (built and deployed): the bag holds the Top and Skirt as it was (A: 25 cm behind and at the sides) and two
  test items, B (`kunoichi-clothes-b`, 12 cm: free 0.51 at .91, 0.76 at .88, 1.0 from .85) and C (`kunoichi-clothes-c`,
  4 cm: free 0.77 at .94, 1.0 from .91), exported from the workbench's weights with `tools/skin_kunoichi.py --only=clothes
  --skirt-ease=.12,<rear>` and `tools/export_kunoichi.py --clothes-project <slug>` (not saved). The front panel's paint is
  the same in all three; crossings at rest the same (5257, 108). Installed: pak SHA-256 6facdb31bca72423..., profile
  36028797018963990 (1.0.0.22).
- How to read it: B clean and A not, the grade is the cause, take B (it keeps more of the back steady in the run); only C
  clean, the back wants free cloth at once; all three clip, the cause is the held part's shape or the body's colliders, not
  the grade. Also watch the run and the idle from behind (the back swinging more) and the sides over the hips.
- **In game** (1.0.0.22), the user: "Both fix the issue, but I think B has the best looking physics in the way it moves".
  So the rear grade was the cause; 12 cm it is.
- **1.0.0.23** (built and deployed): `tools/skin_kunoichi.py` defaults to 12 cm behind (SKIRT_EASE .12,.12), saved to the
  workbench (backup `kunoichi-pre-rear-grade.blend`), the clothes re-exported: the proxy's paint equals test B's, every
  other attribute within 1e-4 (tangents). Test items B and C removed (projects, bundle, bag list). Audit updated and
  stamped. Installed: pak SHA-256 a4de17a24f084467..., profile 36028797018963991 (1.0.0.23).

### Kunoichi 1.0.0.24: the fan joins the Top, Skirt and Fan; tieflings draw it without the fan (2026-12-06)

- **Why:** without the fan the skirt's back channel stands 2.5-3.5 cm off the small of the back (outer face 23-25 mm
  past the tape line at z 1.10-1.12; `projects/kunoichi/review/skirt-back-standoff.png`); the fan filled the gap. The
  user made the fan standard ("call it Top, Skirt and Fan") and kept it off tieflings, whose tail passes through it and
  covers the gap.
- **Built:** the clothes item's `HUM_F.glb` holds Body, Fan (KN_Fan + KN_FanCord, `layer_suffix` "_Fan", the
  Headband's 2048 maps as `Fan_*`), Skirt and Skirt_Proxy; `TIF_F.glb` the same without Fan, mapped to Tiefling Female
  (cf421f4e) with "no parent", both with the skirt's cloth and the arm colliders. Leather_Primary added for the fan's
  wood. The Underwear items are Headband A and B (the headband alone carries 2/255 of Neck_M on one hidden vertex).
  Crossings at rest: the fan's hip cord over the brief's hip string, 152 pairs (0.9 mm), counted.
- **Installed:** pak 50.1 MB, SHA-256 d115a78a064366d7..., equal to the build; profile Version64 36028797018963992.
- **To see in game:** the fan on Body Type 1 humans and elves as before; a tiefling without it, the tail at the back
  channel; the headbands still move with the head; the fan's colours under the item's dyes.

### Kunoichi 1.0.0.25: the fan opened and textured; the hip cord tied in a knot (2026-12-06)

- **Why:** the user saw the fan as "a textureless brown triangle" and picked option A, the fan opened about 15-20
  degrees so the ribs show as a stepped wedge with the leaf between them, as in the source; and asked for the knot on
  the hip cord (the reviews' open fault: a closed ring she could not put on).
- **Built:** the fan rebuilt in `tools/create_kunoichi_accessories.py` (`fan()`): 12 sticks on one rivet, spread 18
  degrees, guards 2.0 mm and inner sticks 1.2 mm thick, a pleated leaf (23 folds, 0.7 mm, mitred) over their upper 60%,
  painted wood, leaf and brass (`tools/texture_kunoichi.py` FAN_REGION). The hip cord cut at her back left (-62 degrees)
  into an overhand knot with two tails, 4.0 and 5.5 cm, each with a stopper knot; the tails drawn as a hung cord and
  skinned from the knot's weights to the skirt's 5-25 mm below it (`tools/skin_kunoichi.py` HIP_TAIL). Fan mesh 13056
  triangles (1.0.0.24: 7996); the sticks' rows every 30 mm (6 mm cost 5440 more for the same shape). Crossings at
  rest counted in the export gate: `JOINTS_FAN` 2458, all by design. The headband re-exported for the shared maps,
  same mesh and weights.
- **Checked:** pose check in every loop, human and elf: the skirt through the tails 0 in idle, walk and run (35-576
  pairs before the hand-over); the fan against the held skirt 47-79 pairs in 4 sprint frames (the closed fan 21-25,
  passed in game). Garment review: `projects/kunoichi-clothes/review/audit.md`, fourth look (the tails' Z-bends fixed).
- **Installed:** pak 47.5 MB, SHA-256 44ca610a5de82c1d..., equal to the build; profile Version64 36028797018963993.
- **To see in game:** the opened fan's look and colours under the item's dyes; the knot and tails at her back left in
  the run and sprint; the skirt round the fan's lower end in the sprint; tieflings still without the fan.

### Kunoichi 1.0.0.26: the fan's sticks dark wood (2026-12-06)

- **Why:** the user, on the 1.0.0.25 renders: "make the sticks dark wood so the leaf stands out" (the source's measured
  wood was a red-brown close to the leaf's red).
- **Built:** maps only: `WOOD` dark walnut (linear 0.030/0.0144/0.0080, [mine]), Leather_Primary solved 0.063/0.030/
  0.017 in both items' material.json. Meshes as 1.0.0.25 (the clothes GLBs differ only in 3 vertices' tangents, 1e-4:
  the exporter's run-to-run noise).
- **Installed:** pak 47.5 MB, SHA-256 33cd55d6693c870b..., equal to the build; profile Version64 36028797018963994.
- **To see in game:** as 1.0.0.25, with the sticks against the leaf.
- **In game (the user, 2026-12-06):** "This all looks great. I approve of the top piece and bottom piece": the Top,
  Skirt and Fan (opened fan, knot) and the Leggings and Sandals passed. Next: the headband, whose tails clip inside
  the back.

### Kunoichi 1.0.0.27: headband tails A/B, long against short, with colliders outside the skin (2026-12-06)

- **Why:** the user, in game on 1.0.0.26: "the headband tassels clipping inside of the back", both tests, standing
  still and walking or running; picked "Full length vs shorter".
- **Cause:** the skinned shape the cloth tails are driven toward (AnimDriveSpringForce 50, Robe_D's default, already
  set) crosses nothing in the idle, walk and run, human and elf. The colliders were the cause: A's three upper-back
  spheres sat with their backs 2 mm inside the skin, and B had none.
- **Built:** both headbands share one collider set (13 spheres): the neck capsule, the nape-bow sphere, and a chain of
  five 45 mm spheres down each tail's line on Chest_M (x +-0.045, z 1.56 to 1.36), each 3 mm outside the skin straight
  behind it [mine] (`tools/preview_kunoichi_tails.py` fit=1). Test A: the long tails (30.9 cm below the knot's centre,
  mesh unchanged, new UVs). Test B: the same ribbon cut shorter, ending above the shoulder blades (20.4 cm, z 1.518,
  `TAIL_END_B` [mine]). The accessories atlas holds both sets of tails (main 2804 texels/m). The clothes item is not
  re-exported: the passed fan keeps its 1.0.0.26 UVs and maps.
- **Checked:** in Blender's cloth with the new set, A rests 17-20 mm off the back at rest and standing (its run and
  sneak tangle there, Blender's limit); B 22-24 mm off at rest, standing and walking, nothing inside the body in the
  idle and walk loops. Garment review: both audits stamped; the fresh-eyes reviewer's one new fault (B's ends forking
  apart, its spread crowded into its own short length) fixed before the build. Unit tests 112 pass.
- **Installed:** pak 46.7 MB, SHA-256 f921014af065b337..., equal to the build; profile Version64 36028797018963995.
- **To see in game:** both headbands (Test A long tails, Test B short tails) from behind, standing, walking, running
  and sneaking: do the tails stay out of her back? Which length reads better?

- **In game (the user, 2026-12-06):** "B looks better. the clipping is still there, but since it's shorter it's less
  often and noticeable". The user then asked why long hair does not clip into the back: in the game data, long hair
  and some clothing (`HUM_F_ARM_Headwear_Cloth_Magic_A`) hang on a short bone chain driven by a spring file, not cloth
  (handbook, 2026-12-06, "Long hair is not cloth").

### Kunoichi 1.0.0.28: the short tails in the Headband, a stiffer-tails test beside it (2026-12-06)

- **Why:** the user: "yes, build the B at 200 test" (the tails' pull toward their skinned shape, AnimDriveSpringForce,
  at 200 against 50; 200 from Larian's cloth range, 25-250 across their banks [mine]).
- **Built:** the Headband (`kunoichi-accessories`, now named "Kunoichi Headband") has the short tails (formerly test
  B); the long tails are no longer exported. The test (`kunoichi-accessories-b`, "Kunoichi Headband (Test: stiffer
  tails)") is the same mesh, maps and colliders with AnimDriveSpringForce 200. Read back from the built visuals:
  KunoichiAccessories 50, KunoichiAccessoriesB 200. Garment review: both audits stamped (the reviewer's points are the
  open headband questions, plus the tails' widening from the pack, put to the user).
- **Installed:** pak 46.7 MB, SHA-256 a4df4792bf38cbcc..., equal to the build; profile Version64 36028797018963996.
- **To see in game:** the two headbands from behind, standing, walking, running and sneaking: does the stiffer one
  clip less, and does it still move enough to look like ribbon?

- **In game (the user, 2026-12-06):** "Let's go with the stiffer tails, that all looks good."

### Kunoichi 1.0.0.29: the Headband final, stiffer tails and the clothes' satin (2026-12-06)

- **Why:** the user's pick above, and "paint it the same silk-like texture as the lower pieces".
- **Built:** one Headband item: the short tails at AnimDriveSpringForce 200 (read back from the built visual); the test
  item, its project and its bag entry removed (bag text: "...and the Kunoichi Headband."). The long tails are no
  longer built, and the accessories atlas was laid out without them (main 2804 -> 3423 texels/m). The satin and white
  as the Top, Skirt and Fan ship them: one tone, roughness 0.80, no scan, folds or AO (`texture_kunoichi.py`
  SATIN_FLAT); Cloth_Primary 0.2593/0.0083/0.0139 against the clothes' 0.2615/0.0084/0.0140. Mesh and weights equal
  1.0.0.28's (0.0 mm, 0.0 weight); audit stamped. The clothes item is not re-exported (the fan keeps its maps).
- **Installed:** pak 37.9 MB, SHA-256 0badc021c2ebb7f9..., equal to the build; profile Version64 36028797018963997.
- **To see in game:** the headband's satin beside the top and skirt; the tails as in 1.0.0.28's stiffer test.

### Kunoichi 1.0.0.30: the Headband's tied knot (2026-12-06)

- **Why:** the user: "I think the tails width is fine", then "make the tied knot or alternatively, paint the appearance
  of one if you feel that detail would not be noticed at reasonable distance". Modelled: the ball's outline was what
  read as a bead.
- **Built:** as the pack's back view shows it: the band gathers narrower into the knot (55% of its width over 24
  degrees each side), a loop of the band wraps the gathered ends on a 22-degree slant (30 mm wide, flat where it
  presses on the band), and the tails leave the knot gathered (45%) and a little apart, open 35 mm below (all [mine]).
  Same outer size as the ball, so the tails' pin and weights are unchanged. Headband 7744 triangles (4236). A first
  try with creases carved in the ball read as a ribbed bead; the first wrap, straight, read as "a neat sleeve" and stood
  1 mm through the band's inner face (fixed). Fresh-eyes review of the final: no faults. Blender cloth: tails clear of
  the body at rest, idle and walk. Pull 200, flat satin as 1.0.0.29.
- **Installed:** pak 38.2 MB, SHA-256 d04506f25125f687..., equal to the build; profile Version64 36028797018963998.
- **To see in game:** the knot from behind and the side, close and at play distance.

### Kunoichi 1.0.0.31 and 1.0.0.32: the fan's maps at 1024, item icons (2026-12-06)

- **1.0.0.31, why:** the user: "let's do the fan maps at 1024". The Top, Skirt and Fan's `Fan_*` maps are now the
  Headband's 2048 atlas halved at export (`half_png` in `tools/export_kunoichi.py`, 2x2 means; the Headband keeps 2048).
  Against a Pillow box reduce: 0.5 levels at most. Built `HUM_F_Fan_*.DDS` 1024 x 1024; pak 38.2 -> 33.1 MB.
- **Found on the way:** the 1.0.0.30 pak carried the fan's UVs from 1.0.0.26 with the 1.0.0.26 maps. The Headband's
  atlas was reflowed in 1.0.0.29, but the clothes, which copy the fan's maps from it, were not re-exported. The pair
  still matched, so nothing showed in game. Re-exported now: positions, normals, weights and indices identical; every
  one of the fan's 13056 triangles samples the same dye channel as before.
- **1.0.0.32:** the three item icons (`projects/kunoichi/icon-brief.md`). **1.0.0.33:** the bag's icon, a red satin
  drawstring pouch (the user's pick), in the dusty pink frame.
- **Installed:** 1.0.0.33, pak hash equal to the build (af5a997...), profile Version64 36028797018964001.
- **To see in game:** the fan at play distance (any blur against 1.0.0.30); the four icons in the inventory.

### Kunoichi 1.0.0.34: the skirt's back held halfway down the seat, A against C1-C3 (2026-12-08)

- **Why:** the user: "the bottom rear looks pinned to the character's butt about half way down", then "build an A/B and
  maybe even C if you can keep raising it up perhaps 3 steps worth".
- **Measured on 1.0.0.33:** her seat is fullest at z .99-1.00 with its fold at about .88; the back hangs straight down
  from the fullest point at rest (y -.130 to -.134, about 4 cm off the hollow under it). The proxy holds the back above
  .99 and grades to free over 12 cm, half free at .93, wholly free from .87: the held part ends halfway down the seat.
  Over the seat its weights are 73% the two hip twist bones (the thighs' share, kept since 1.0.0.16), so it rides each
  buttock.
- **B, dropped before building:** the back's thigh share moved to the pelvis (`--skirt-back=pelvis` in
  `tools/skin_kunoichi.py`, full behind, none at the sides). The held and graded back against the body
  (`tools/check_kunoichi_seat.py`, pairs over rest, most in a frame): idle 13 -> 150, walk 106 -> 170, run 0 -> 199,
  sprint 0 -> 92, elf walk 14 -> 220, elf sprint 1 -> 164. Riding the seat is what keeps it out of the cloth (as on
  1.0.0.13, where the pelvis-only hold let the seat through in the idle).
- **1.0.0.34** (built and installed): the bag holds the Top, Skirt and Fan as it is (A) and three test items with the
  back's grade shortened, everything else the same (GLBs differ only in COLOR_0 of the skirt and its proxy):
  C1 `kunoichi-clothes-c1` 8 cm, wholly free from .91; C2 `kunoichi-clothes-c2` 4 cm, from .95; C3 `kunoichi-clothes-c3`
  1 cm, from .98 (the channel's foot). Made with `tools/skin_kunoichi.py --skirt-ease=.12,<rear>` and
  `tools/export_kunoichi.py --clothes-project <slug>` (not saved). C2 is about 1.0.0.22's C (4 cm), which fixed the
  sneak-walk clipping but moved less well than B to the user's eye. Pak 53.3 MB (the tests carry their own maps), SHA-256
  552686b9257a709a..., equal to the build; profile Version64 36028797018964002.
- **How to read it:** look from behind in the idle, the walk and the run, then the sneak walk (where 25 cm clipped).
  The step where the pinned look goes and the seat stays out of the cloth is the pick. If every C that loses the pinned
  look clips in the sneak, the line has to move a different way (a longer drop behind, or the seat's collider).
- **In game** (1.0.0.34), the user, with a screenshot from behind (lines at the bottom of each buttock): "All of the C's
  made the effect more noticeable. The \"now\" version still behaves the most realistic ... the back half seems to cup her
  buttocks but in reality the garment should just hang." Measured: the back lies inside the body's own cloth colliders
  everywhere (14-16 mm over the seat, 20-31 mm below it); free cloth is pushed out onto them below the held edge
  (`projects/kunoichi/review/seat-colliders-section.png`). The C items go; A stays.

### Kunoichi 1.0.0.35: test D, the back half-skirt hung on the body's colliders (2026-12-08)

- **Why:** the user, on 1.0.0.34's C items: "the back half seems to cup her buttocks but in reality the garment should
  just hang", and asked whether it is a limitation of the clipping work. It is the game's own body colliders (1.0.0.34,
  above). The user: "yes, build D".
- **D** (`kunoichi-clothes-d`, module KunoichiClothesD, new UUIDs and handles): the Top, Skirt and Fan with the back
  half-skirt's mesh and proxy reshaped by `tools/kunoichi_skirt_back_d.py`, then skinned and painted by
  `tools/skin_kunoichi.py` and exported with `tools/export_kunoichi.py --clothes-project kunoichi-clothes-d` (not saved
  to the workbench). Behind the thighs the back is pushed horizontally to 3 mm outside the colliders, faded in from the
  channel seam to the seat's fullest point (z 1.00), full within 50 degrees of the centre back and none past 75, and kept
  as it is within 6 mm of the fan and its cord's tails. At 6.5 cm off the centre line: y -13.3 -> -15.2 cm at z 1.00,
  -12.3 -> -14.8 at 0.88, -11.3 -> -14.4 at the hem; the centre fold unchanged. Inner face 23 mm off the skin at the
  seat's fullest point (4 mm before). Vertices inside the colliders by more than 1 mm (below z 1.00, within 50 degrees):
  475 (31.6 mm at most) -> 10 (5.9 mm, beside the fan).
- **Tries before it:** pushed from the seat's fullest point down only, the cloth stepped outward under the seat (a shelf
  in the clay); pushed at the sides too, the elf walk's hand crossed the half-skirt's right end (14 -> 104 pairs);
  pushed under the fan, the fan and the cord's tails went through the skirt (773, then 71 pairs at rest).
- **Checks:** at rest the export's crossing gate as the Top, Skirt and Fan's (Body 5257, Fan 2458, Body x Fan 152,
  Body x Skirt 108, nothing else). `tools/check_kunoichi_seat.py` (held and graded back faces against the body, most
  pairs in a frame), A -> D: idle 13 -> 13, walk 106 -> 106, run 0, sprint 0, elf idle 7 -> 7, elf walk 14 -> 14, elf
  run 0, elf sprint 1 -> 1, sneak 20 -> 20, sneak walk 80 -> 83, sneak end 28, sit 45, pick-up 39 -> 33, landing 44:
  the same places (the half-skirt's ends at her sides, the centre fold), none on the moved cloth.
- **1.0.0.35** (built and installed 2026-12-08, pak SHA-256 ca9a9c1b304a0576..., equal to the build; profile Version64
  36028797018964003): the bag holds the Top, Skirt and Fan (A) and D; C1-C3 are gone (projects removed, bundle and
  bag lists updated). Garment review: `projects/kunoichi-clothes-d/review/audit.md`, renders `renders-1035/`.
- **How to read it:** from behind and the side, in the idle, then the walk and the run. If D's back hangs straight
  from the seat with no line at the bottom of each buttock, the reshape is the fix and goes into the Top, Skirt and Fan.
  If it still cups, the cause is in the simulation's motion (the drive pulling the cloth toward its skinned shape), not
  the rest shape. If it hangs but stands too far off her seat, the colliders' size is the limit.
- **In game** (1.0.0.35), the user: "yes D is better. let's switch to that. I also tested with elf and tiefling and it
  looks good".
- **1.0.0.36** (built and installed 2026-12-08, pak SHA-256 999a8c3227251e20..., equal to the build; profile Version64
  36028797018964004): the Top, Skirt and Fan ships D's back. The workbench is saved with the reshape (backup
  `kunoichi-pre-backD.blend`); the item's GLBs equal D's in positions, weights and cloth paint (HUM_F and TIF_F).
  The test project is gone, the bag back to three items; D's review is in the item's audit, renders `renders-1035/`.

## djgLXXII's Outfit Pack on mod.io, 1.0.0.26, published hidden 2026-12-04

- **Publish:** by the user from the Toolkit, kept hidden (the user: "I have kept it as a draft"). mod.io ID 6572657,
  file 8568636 (1.0.0.26, `outfitpack_d75db774-a05e-0415-ganu.zip`, 375,215,013 bytes).
- **Audit:** the uploaded pak in the Mods folder (406,862,648 bytes) passes `tools/audit_publish_local.py outfit-pack`
  with the three allowed differences; Version64 36028797018963994 (1.0.0.26), PublishHandle 6572657, logo present.
  Backed up as `projects/outfit-pack/dist/published/OutfitPack-1.0.0.26-modio-6572657.pak` (SHA-256 equal).
- **Profile:** the pack's entry raised to Version64 36028797018963994 and PublishHandle 6572657 (MD5 unchanged,
  21 entries, CRLF kept). Backup: `projects/outfit-pack/dist/deployment-backups/20261204-191400-modio-1.0.0.26/`.
  The manifest is at 1.0.0.26 to match; the next build must be above it.
- **Page, through the API:** description PUT (read back identical to `modio-description.html`), eleven tags POSTed,
  and the file's changelog replaced ("Initial release." from the Toolkit) with `active=true`. The Toolkit had set the
  name, summary and logo. Setting the file live moved the mod's `status` from 0 to 1 (accepted); `visible` stayed 0,
  and the public API answers 403 "could not be found", so it is still private. Going public is the user's.
- **Later the same evening:** the tags were found gone and the description's list indentation stripped (text
  unchanged), the mark of a mod.io web-editor save over a form loaded before the API writes. The eleven tags were added
  again, and the gallery uploaded: the seven outfits' items sheets as one `images.zip` (order kept). Both read back.
- **Gallery redone** at the user's request ("like the Nexus version"): the seven sheets removed, and the 14 pictures of
  `nexus-listing.md`'s gallery table uploaded (each items sheet, then its turnaround; 26.4 MB zip, order kept). The
  description gained the Nexus page's credit line for Elven Head Pack, Faces of Faerun and Tav's Hair Salon; read back
  matching. Tags still 11, page still hidden.
- **Public, 2026-12-04:** the user set the page public; the public API reads it (visible 1, live file 8568636
  1.0.0.26, virus scan clean, 11 tags, 14 images).

## djgLXXII's Outfit Pack 1.0.0.27: 2K textures (built and installed 2026-12-04; not seen in game)

At the user's request ("a '2K' for the pack and individuals are the 'hi-res' versions"), after the page went back to
private. `collection.json` gained `"max_texture": 2048`; the build drops each larger texture's top mip level
(`bg3outfits/dds.py`, unit tests `test_cap_texture_keeps_the_fitting_mip_levels_byte_for_byte` and
`test_collection_max_texture_caps_public_textures_only`; 108 tests pass).
- **Size:** pak 406.9 MB (1.0.0.26) -> 171.1 MB. Public textures 1,062 MB -> 357.5 MB unpacked; all 84 large
  textures are now 2048 x 2048 with 12 mip levels (formats kept: BC3 sRGB DX10, DXT1, DXT5). Icons untouched.
- **Checks:** Dragon Officer Tunic's four maps decode at 2048 (the BM through a DXT5 relabel, PIL lacking DXGI 78):
  the greyscale dye map with its UV islands intact.
- **Installed:** SHA-256 equal to the build; profile entry 1.0.0.27 (Version64 36028797018963995), 21 entries.
- **Toolkit sync:** applied once the Toolkit was closed; a second dry run finds 398 files matching. The Toolkit's
  `meta.lsx` keeps PublishHandle 6572657 with Version64 1.0.0.27. Backup: `projects/outfit-pack/toolkit-backup/20261204-193931`.
- **Not done:** seen in game; Publish Local; audit; the mod.io file update (the page is private, file 1.0.0.26 at 4K).
- **Publish Local 1.0.0.28**, by the user: `tools/audit_publish_local.py outfit-pack` passed (169,296,720 bytes, 398
  files; only the top-level .loca, `GUI/metadata.lsf` and `meta.lsx` differ; logo present); Version64
  36028797018963996, MD5 3195e200…, PublishHandle 6572657. Profile entry raised to match (21 entries, CRLF kept);
  backup `projects/outfit-pack/dist/deployment-backups/20261204-194149-profile-1.0.0.28/`. Next: the user's in-game look.
- **Seen in game 2026-12-04: passed.** The user looked at the 2K pack (Publish Local 1.0.0.28) in game: "Looks good".
- **Text pushed 2026-12-04, both pages still private:** the mod.io description with the 2K wording (read back
  matching; 11 tags, 14 images kept) and the Nexus draft 27167's description (it matched the committed text before,
  so no site-side edits were lost; PATCH 204, re-read equal to `nexus-description.bbcode`, still `not_published`).
  Next: the user's Toolkit publish (1.0.0.29), then the file's changelog and live flag through the API, then public.
- **Published 1.0.0.29 (2K), 2026-12-04**, by the user from the Toolkit; the user deleted the 4K file 1.0.0.26.
  mod.io file 8568751: 153,604,825-byte zip (375,215,013 before), Windows live file, the user's changelog (the
  listing's 1.0.0.29 note), virus scan pending when read. The uploaded pak (169,296,720 bytes, Version64
  36028797018963997, PublishHandle 6572657) passes the audit; backed up as
  `projects/outfit-pack/dist/published/OutfitPack-1.0.0.29-modio-6572657.pak`. Profile entry raised to 1.0.0.29
  (backup `dist/deployment-backups/20261204-195942-modio-1.0.0.29/`). Tags (11), gallery (14) and the 2K description
  survived the upload. The page stays private until the user sets it public. Next build > 1.0.0.29.
- **Public, checked 2026-12-04** (the user set it public): public API and the page as a visitor sees it. Name, summary
  (195 chars), description (identical to `modio-description.html`), the 11 tags, logo, 14 gallery images in order,
  no dependencies, live file 1.0.0.29 (146.49 MiB shown) with the 2K changelog. All 30 item and bag names in the
  description match the pack's own text. Links: mod.io, Patreon, Poly Haven, ambientCG and YouTube answer 200;
  the four Nexus mods exist and are published (API); Ko-fi refuses scripted requests (403), as known. The virus
  scan still read "not scanned" (0) about 20 minutes after the upload.
- **Nexus draft 27167, 2026-12-04:** mod version set to 1.0.0.29 (editor), main file uploaded through the API: mod
  file 8524929, version 1.0.0.29 (game-scoped 137074), 153,604,825 bytes, primary for mod managers, security scan
  "unverified" when read, with the first-release changelog (2K line included). The zip holds the pak the Toolkit
  uploaded to mod.io (SHA-256 equal). The editor shows Files "Section complete". Left: the AI declaration, then Publish.
- **Nexus 27167 published, 2026-12-04:** the user filled the Generative AI declaration (the text in
  `projects/outfit-pack/publishing/nexus-listing.md`, review question 3) and published. API read: status published,
  version 1.0.0.29, tags include AI Assisted and AI Media, 15 gallery images, file 137074 (153,604,825 bytes) scan
  cleared. The Nexus link was added to the Patreon post (seen on the post page), the Patreon About (re-read after
  Save changes), the Ko-fi post (seen on the post) and the pinned Ko-fi list (re-read in the editor).
- **Derethee mod.io gallery, in-game turnaround, 2026-12-06:** first real in-game shots (Photo Mode driven by
  `tools/ingame_photo/`, Shadowheart at camp, 4K, cropped to 1920x1080). On the user's word the generated
  `derethee-360-tpose-1920x1080.png` was replaced on mod 6541643: `POST /media` (201) with
  `derethee-ingame-turnaround.jpg`, then `DELETE /media` of the old file. Re-read: items picture first, the in-game
  turnaround second; the CDN serves it at 1920x1080. Shots: `projects/dorothy/publishing/ingame-test-2026-12-06/`.
  Then, the user finding it dark, replaced by `derethee-ingame-lighter.jpg` (gamma 0.85 lift); re-read: items
  picture, then the lighter turnaround, served at 1920x1080.
- **Aerobics mod.io gallery, in-game turnaround, 2026-12-06:** on the user's word the generated
  `aerobics-serelith-360-tpose-192.png` on mod 6549683 was replaced by `aerobics-ingame-turnaround.jpg` (POST 201, then
  DELETE). Re-read: items picture first, the in-game turnaround second, served at 1920x1080. Shots:
  `projects/aerobics/publishing/ingame-2026-12-06/`.
- **Y2K Street mod.io gallery, in-game turnaround, 2026-12-06:** on the user's word the generated
  `y2k-street-360-tpose-1920x1080.png` on mod 6552733 was replaced by `y2k-ingame-turnaround.jpg` (POST 201, then
  DELETE). Re-read: items picture first, the in-game turnaround second, served at 1920x1080. Shots:
  `projects/y2k/publishing/ingame-2026-12-06/`.
- **Sock Hop mod.io gallery, in-game turnaround, 2026-12-06:** on the user's word the generated
  `sockhopoutfit-360-tpose-1920x10.png` on mod 6558386 was replaced by `sock-hop-ingame-turnaround.jpg` (POST 201, then
  DELETE). Re-read: items picture first, the in-game turnaround second, served at 1920x1080. Shots:
  `projects/sock-hop/publishing/ingame-2026-12-06/`.
- **Hello Owlie mod.io gallery, in-game turnaround, 2026-12-06:** on the user's word the generated
  `helloowlieoutfit-360-tpose-1920.png` on mod 6565762 was replaced by `hello-owlie-ingame-turnaround.jpg` (POST 201,
  then DELETE). Re-read: items picture first, the in-game turnaround second, served at 1920x1080. Shots:
  `projects/hello-owlie/publishing/ingame-2026-12-06/`.
- **Mosh Pit mod.io gallery, in-game turnarounds added, 2026-12-06:** on the user's word ("Yes, add both")
  `mosh-pit-bt1-turnaround.jpg` (Shadowheart, Body Type 1) and `mosh-pit-bt3-turnaround.jpg` (Echo Karlach, Body
  Type 3, camera at 2.7 m) were added to mod 6563990 (POST /media 201; the zip must be named `images.zip`, a 422 said
  so). Nothing deleted: the items picture and the Shyndra Starchant picture stay first and second. Re-read: four
  images, both new ones served at 1920x1080. Shots: `projects/mosh-pit/publishing/ingame-2026-12-06/`.
- **Dragon Officer mod.io gallery, in-game turnarounds added, 2026-12-06:** on the user's word ("Yes, add both")
  `dragon-officer-bt1-turnaround.jpg` (Shadowheart, Body Type 1) and `dragon-officer-bt3-turnaround.jpg` (Echo
  Karlach, Body Type 3, camera at 2.7 m) were added to mod 6572306 (POST /media 201). Nothing deleted: the items
  picture and the Maddala picture stay first and second. Re-read: four images, both new ones served at 1920x1080.
  Shots: `projects/dragon-officer/publishing/ingame-2026-12-06/`.
- **Outfit Pack Nexus gallery (27167), in-game turnarounds, 2026-12-06:** on the user's word the nine in-game
  turnarounds were uploaded in the Media step (user's Edge, browsermcp), each moved right after its outfit's items
  picture, saved ("Mod saved successfully."), and the seven generated T-pose turnarounds deleted. After a reload: 17
  images in the right order (contact sheet of the served files checked), the 8 user-added images unchanged.
- **Outfit Pack mod.io gallery (6572657), in-game turnarounds, 2026-12-06:** on the user's word ("Yes, swap mod.io
  too") a 16-image `images.zip` (g01-g16: each outfit's items picture, then its in-game turnaround(s), Mosh Pit and
  Dragon Officer with Body Types 1 and 3) was added (POST 201), then the old 14 (01-14, items + generated T-poses)
  deleted (DELETE). Re-read: g01-g16 in order, each served at 1920x1080.
- **Patreon and Ko-fi outfit posts, in-game turnarounds, 2026-12-06:** on the user's word the generated turnaround in
  the text of the seven outfit posts on Patreon (177249717, 177249885, 177249983, 177250067, 177250153, 177250243,
  177276654) and on Ko-fi (`docs/kofi-page.md` list) was swapped for the in-game one; Mosh Pit and Dragon Officer get
  Body Type 1 then Body Type 3 (order checked by matching the served pictures to the files). Each Patreon post was
  updated (Next -> Update) and the live Derethee post read back; each Ko-fi editor was reopened and its saved HTML
  names the new files; the Dragon Officer Ko-fi post was checked on screen. Covers, text and the pack posts unchanged.
- **Roll a Dye in every outfit listing, 2026-12-08:** on the user's word ("Yes, as proposed") the "Dye them as you
  like" bullet gained one sentence pointing to Roll a Dye (Nexus 27293, needs Script Extender) for a colour the game's
  dyes don't have. Live: the seven outfit pages and the Outfit Pack on mod.io (`PUT` description, each live text read
  first and changed in place, read back equal) and the pack's Nexus page (`PATCH /v3/mods/14920716413471`; live matched
  the committed BBCode, read back equal). Local: each listing's `modio-listing.md` and `modio-description.html`
  (Harlequin and Mulhorandi drafts too), the pack's `nexus-description.bbcode` and `docs/modio-listing-template.md`.
  The in-game Mod Manager text is unchanged.
- **Outfit Pack Nexus page, links to the single outfits, 2026-12-08:** after a Nexus comment asked for each set as a
  separate download, on the user's word ("Yes, Nexus only") each outfit's name in "What's in the wardrobe" now links
  its own mod.io page (all seven public), and the "Use this or the separate outfit mods" bullet points to those links
  instead of the mod.io profile. Live text matched the local file before the edit; `PATCH` description, read back
  equal. The pack's mod.io page is unchanged.

## Harlequin Outfit 1.0.0.47 (2026-12-10)

In game, the user: "The dimple, belt badge, icons, and tootips checked out good". That covers the waistcoat's smoothed
hem dimple, the maker's badge on the Body Type 2 belt, the three generic icons and the reworded tooltips. Earlier the
same day: the waistcoat ("looks really good now. I don't see any further faults") and the monocle ("looks good").
Body Type 2 was seen on a human (Echo Wyll), an elf (Astarion) and tieflings; drow and half-elf men wear the same
mesh and were not looked at separately. Not published.


## Harlequin Outfit: Publish Local 1.0.0.59 (2026-12-11)

Audited the Toolkit's pak in the Mods folder (ours, 1.0.0.58, is 73,074,183 bytes; the Toolkit's is 71,930,095) against `projects/harlequin/dist/`, both extracted with Divine to `dist/build-pl-audit/` and compared with `find` + `sha256sum`: 97 files in the Toolkit's pak, 98 in ours, 95 identical.

- Differences, all allowed: no top-level `Localization/English/*.loca` in the Toolkit's pak (only ours); `GUI/metadata.lsf` re-saved; `meta.lsx` (Version64 36028797018964027 = 1.0.0.59, MD5 9d464f39698ac1fc3a9e8b7ee6fc580c, PublishHandle 0, FileSize 60041999 = the earlier pak's size, two Script entries).
- Contents: five items (Motley, Heels and Stockings, Glove, Choker, Choker and Glove) and the pouch; no `HUM_M` (Body Type 2) or test-item files; `TIF_F_ARM_HarlequinMotley_Body.GR2` present; the choker BM/NM/PM/MSK DDS (`HarlequinChoker/` and `HarlequinChokerGlove/HUM_F_Choker_*`) are byte-identical to ours. `mod_publish_logo.png` is byte-identical to ours and pixel-identical to `art/modio/HarlequinOutfit-items-1920x1080.png`. Tooltips read from `english.xml`: material and shape only, no colours.
- Profile raised (game and Toolkit closed): Version64 36028797018964026 -> 36028797018964027 and MD5 "" -> 9d464f39...; 23 entries before and after, 197 CRLF lines before and after, only those two values changed. Backup `projects/harlequin/dist/deployment-backups/20261211-135948-publish-local-1.0.0.59/`.
- Not done: seen in game; the pak is not backed up as a release (not published).

## Harlequin Outfit published to mod.io as 1.0.0.60 (2026-12-11)

- **Publish** (the user, in the Toolkit): mod.io ID (PublishHandle) 6586926, file 8598415 (67,121,038 bytes on mod.io), Version64 36028797018964028 = 1.0.0.60, MD5 9d464f39698ac1fc3a9e8b7ee6fc580c. `tools/audit_publish_local.py harlequin` passed: 95 files identical, only the `.loca`, `GUI/metadata.lsf` and `meta.lsx` differ, logo identical. Pak backed up (sha1 a7938ae5...) to `projects/harlequin/dist/deployment-backups/20261211-160649-published-1.0.0.60/`; `registry.json` has the ID.
- **Page, by API on the user's word ("finish it up"):** description = `modio-description.html` (read back identical, whitespace ignored); ten tags (Equipment, For Fun, Other, Body Type 1, Human, Elf, Half-Elf, Drow, Tiefling, English); the file's changelog from the listing's release note and `active=true`; gallery = items picture, then the 2026-12-11 Body Type 1 turnaround (Varanna). Logo = the Toolkit's `mod_publish_logo.png`.
- **Live:** set by the user on the site; read back through the public API: visible, accepted, Windows' live file 8598415 (1.0.0.60), virus scan done. Profile entry raised 36028797018964027 -> ...028 (MD5 already matched; 19 entries, 166 LF lines before and after, one line changed), Toolkit and game closed; backup `projects/harlequin/dist/deployment-backups/20261211-161004-raise-1.0.0.60/`.

## Harlequin Outfit: female gnome fit, test 1.0.0.61 (2026-12-17)

- All five items (Motley, Boots, Glove, Choker, Choker and Glove) carried to GNO_F by `python tools/refit_harlequin.py GNO_F`;
  plan and measurements in `projects/harlequin/review/gnome-plan.md` (stages A-F); audits `audit-GNO_F.md` stamped.
- Built and installed 1.0.0.61 (pak hash 91373cac...), Toolkit synced.
- In game on a gnome, the user: "Everything looks good on the gnome". Passed, including the two faults left for the
  game (the gusset seen from behind, the cup strap tabs), the garter ring in run and sprint and the scaled boot toe box.
## Hello Owlie Outfit 1.0.0.37 live on mod.io: Body Type 2 and the jacket's painted wear (2026-12-11)

- **Content:** bundle 1.0.0.35 (commit 1936326): the Body Type 2 fit, the Marvelous Designer jacket, the jacket's
  image-model wear (passed in game on 1.0.0.33). Wear on the shorts, top and boots was tried in 1.0.0.34, rejected in
  game ("melted wax") and undone; those maps equal 1.0.0.33's by hash.
- **Publish Local 1.0.0.36:** `tools/audit_publish_local.py hello-owlie` passed (65 files equal; only the top-level
  `.loca`, `GUI/metadata.lsf` and `meta.lsx` differ; logo identical). Profile entry raised (three values, backup in
  `projects/hello-owlie/dist/deployment-backups/20261211-150907-profile-raise`). The user: "everything checks out in-game".
- **Publish 1.0.0.37** (the user, in the Toolkit): file 8598389, Version64 36028797018964005, MD5
  894282e908fac212bc89e8bf9a70a422, PublishHandle 6565762. Audited the same way, passed; pak kept in
  `projects/hello-owlie/dist/published/` (sha256 d307bc50318d2b1f0c00ff49d74b8704402620e525b4d7f3cc52d3fc0985c137).
- **Page, by API on the user's word:** description (Body Types 1 and 2), tag Body Type 2, the file's changelog, gallery
  = items picture + `ingame-2026-12-11` turnarounds for both bodies (the 2026-12-06 turnaround removed). Details in
  `projects/hello-owlie/publishing/modio-listing.md`.
- **Live:** set by the user on the site; read back through the public API: Windows' live file is 8598389 (1.0.0.37).
- **Open:** the profile entry still reads 1.0.0.36 (the Toolkit was open); the Outfit Pack's re-record from this pak
  (`outfit.py pack-release outfit-pack hello-owlie 1.0.0.37`) and the Patreon and Ko-fi posts are with another session.

## djgLXXII's Outfit Pack 1.0.0.31: Harlequin joins, Hello Owlie on Body Type 2 (2026-12-11)

- **Members re-recorded from the live paks:** `outfit.py pack-release outfit-pack harlequin 1.0.0.60` (the published
  pak in `projects/harlequin/dist/deployment-backups/20261211-160649-published-1.0.0.60/`, sha256 387af439...) and
  `hello-owlie 1.0.0.37` (`projects/hello-owlie/dist/published/HelloOwlieOutfit-1.0.0.37.pak`, sha256 d307bc50...,
  the audited hash). Replaces the pre-release 1.0.0.47 (two-body Harlequin) and 1.0.0.32 records of pack 1.0.0.30.
- **Build 1.0.0.31:** 219,787,390 bytes (2K textures, `max_texture` 2048), 492 paths. Every `Public/` file of both live
  paks is in it (Harlequin 69, Hello Owlie 47); Harlequin has its five items and no `HUM_M` or test files; Hello Owlie
  carries its `HUM_M` meshes. Installed.
- **Toolkit sync:** applied (backup `projects/outfit-pack/toolkit-backup/20261211-161349`). 18 stale Harlequin
  Body Type 2 files from 1.0.0.30 (`HUM_M` meshes and textures of the Motley, Boots and Glove) were in the workspace
  and would have been packed by Publish Local; moved to `projects/outfit-pack/toolkit-backup/20261211-harlequin-bt2-extras/`.
  A dry run after: 491 files match, no extras.
- **Listing text** (mod.io and Nexus): eight outfits, 26 items, the Harlequin Pouch line, Hello Owlie named for Body
  Type 2, Body Type 2 tags, update note (`projects/outfit-pack/publishing/modio-listing.md`). Not pushed yet.
- **Next:** the user's Publish Local (-> 1.0.0.32), audit, Publish (-> 1.0.0.33); then the page edits, the Nexus file
  and description, the galleries and the release posts, each on the user's word.
- **Publish Local 1.0.0.32** (the user): `tools/audit_publish_local.py outfit-pack` passed: ours 492 files, the
  Toolkit's 491, 489 identical; only the top-level `.loca`, `GUI/metadata.lsf` and `meta.lsx` differ; logo identical.
  Version64 36028797018964000, MD5 9dfc58353c973b5dec59effb0cb07c46, PublishHandle 6572657, 217,428,708 bytes.
  Profile entry raised from 1.0.0.31 / empty MD5 / handle 0 to those three values (19 entries, 18 unchanged, 165 CRLF
  lines before and after; backup `projects/outfit-pack/dist/deployment-backups/20261211-162352-profile-1.0.0.32/`).
  Passed in game (the user, 2026-12-11: "in-game checks out"). Next: the user's Publish (-> 1.0.0.33).
- **Publish 1.0.0.33** (the user, in the Toolkit): mod.io file 8598508 (196,966,772 bytes), Version64
  36028797018964001, MD5 9dfc5835... (the same content as the in-game 1.0.0.32), PublishHandle 6572657.
  `tools/audit_publish_local.py outfit-pack` passed (489 identical, only the usual three differ, logo identical). Pak
  backed up to `projects/outfit-pack/dist/published/OutfitPack-1.0.0.33-modio-6572657.pak` (sha256 6085ab58...).
- **mod.io page, by API** (the user: "if you want to fill it out"): description = `modio-description.html` (read back
  equal, whitespace ignored); tag Body Type 2 added (12 tags; `POST /tags` with `tags[]` gave HTTP 500, `tags` worked);
  file 8598508's changelog = the listing's update note (read back equal), not set active (the user's step); gallery 19
  pictures: g01-g12 kept, g13/g14 Hello Owlie's 2026-12-11 Body Type 1 and 2 turnarounds, g15-g17 Dragon Officer
  re-uploaded unchanged, g18/g19 Harlequin's items picture and 2026-12-11 turnaround (new uploaded before the old
  g13-g16 were deleted). The Toolkit had set the summary.
- **Nexus 27167, by API on the user's word ("Yes, do Nexus"):** `dist/nexus/djgLXXIIs-Outfit-Pack-1.0.0.33.zip`
  (the published pak, 196,966,772 bytes) uploaded as version 1.0.0.33 of main file 8524929 (version id 14920716524059,
  game-scoped 137755, primary, scan "unverified" at first); 1.0.0.29 archived; mod version 1.0.0.33; changelog added.
  Description = `nexus-description.bbcode` (read back equal) and summary (read back through v1, equal). The file
  version's description is empty: the v3 API takes it only when a version is created (`CreateModFileVersionRequest`),
  `UpdateModFileRequest` has only `name`, and `bg3data.nexus.upload` sends none.
- **Profile** raised to 1.0.0.33 (Version64 36028797018964001; MD5 and handle already set) with the Toolkit closed: 17 entries (the game had rewritten the file since: LF now, 2 fewer entries, the user's), 16 unchanged, 150 lines before and after; backup `projects/outfit-pack/dist/deployment-backups/20261211-163508-profile-1.0.0.33/`.
- **Nexus in the user's Edge** (the user: "Edge browser is up if you need it for Nexus"): gallery now 20 of ours
  (+ the 8 other users added, untouched): Hello Owlie's 2026-12-06 turnaround deleted, its 2026-12-11 Body Type 1 and 2
  turnarounds uploaded and dragged before Dragon Officer, Harlequin's items picture and turnaround last; saved, order
  read after a reload. Tag Body Type 2 added (General, Save; API shows 13 tags, description unchanged). The file
  description could not be set: the Files page's Edit dialog sent `"description": ""` from `edit-file` even with the
  text typed in (React state not updated), and the next try met a Cloudflare challenge (403). Left for the user:
  Files -> More actions -> Edit -> File options -> "Eight outfits, 26 camp items. No Script Extender needed." Set by
  the user 2026-12-11; read back through v1 (file 137755).
- **Release posts** (the user: "Yes, post both"), made by a subagent in the user's Edge and read back by me:
  Patreon 177978420 (Harlequin Outfit) and 177978568 (Hello Owlie Outfit now fits Body Type 2), text equal to
  `docs/patreon-posts.md` 9 and 6a, tags outfit / camp clothes / BG3, free; Ko-fi
  `Harlequin-Outfit-V3N52C96G4` and `Hello-Owlie-Outfit-now-fits-Body-Type-2-O6A42C96I3` (saved body read back, 2
  pictures in the Hello Owlie text). Patreon About and the pinned Ko-fi post: pack line "all eight outfits ... Hello
  Owlie also Body Type 2", Hello Owlie "Body Types 1 and 2", a new Harlequin line, as in `docs/patreon-page.md` and
  `docs/kofi-page.md`.
