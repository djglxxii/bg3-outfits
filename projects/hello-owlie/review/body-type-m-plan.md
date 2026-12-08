# Hello Owlie for Body Type 2: plan

2026-12-07. This is the first time an outfit has been fitted to a masculine body. Nothing is modelled until you confirm this
plan. The questions are in §8, each with the default I'd use.

Labels on numbers:
- **[measured]**: read today from the local extracts (`reference/game/`) or the repo.
- **[agreed]**: your decisions.
- **[doc]**: from `docs/` or the skill.
- **[mine]**: my proposal, until you confirm it.

## 1. Goal

All three Hello Owlie items get a second fitted body, Body Type 2 (the game's Human Male, prefix `HUM_M`):
- Hello Owlie Top, Shorts and Jacket
- Hello Owlie Top and Shorts
- Hello Owlie Boots

**The design stays exactly as it is [mine; you asked "what do you think", 2026-12-07].** The players asking want this
look on their character (one asked "for Astarion"), so it isn't redesigned as a men's cut. Every piece, count, colour,
dye and mask stays the same, fitted to the masculine body as real clothes would be.

**What stays [agreed]:** the module, item UUIDs, templates, localization handles, the bag, the Toolkit identity
(`fb33c543`), camp body and camp shoes slots with no AC, and the Body Type 1 meshes, which are untouched.

## 2. Who Body Type 2 reaches

The camp race maps name Human Male with a vanilla visual. A fitted `HUM_M` replaces that entry [measured: the jacket
item's generated root template].

| Characters | How they reach the Body Type 2 mesh | Status |
| --- | --- | --- |
| Body Type 2 humans (Wyll, Gale) | Human Male, by name | Expected |
| Elf and drow men (Astarion) | Elf/Drow Male → `DefaultParent` Human Male [measured: EquipmentRaces.lsx] | Inferred, the same route that puts Body Type 1 on elf women, verified in game |
| Half-elf men | Half-Elf Male → Human Male [measured] | Inferred |
| Tiefling men | Tiefling Male → Human Male [measured] | Inferred. Body Type 1 tieflings wore the outfit without trouble |
| Githyanki men | Their default parent is Human Male, but the camp map gives Githyanki Male its own vanilla visual [measured] | Keep the vanilla look (as githyanki women do now) |
| Body Type 4, dwarf, halfling, gnome men | Their own vanilla visuals, no parent [measured] | Unchanged |

## 3. What Body Type 2 is, compared with Body Type 1

Joint positions from the vanilla skeletons, metres [measured: `reference/game/bodies/*/…_NKD_Body_A.gltf`]:

| | Body Type 1 | Body Type 2 | Change |
| --- | --- | --- | --- |
| Mesh height | 1.580 | 1.691 | +7% |
| Neck joint height | 1.561 | 1.658 | +6% |
| Shoulder joint, out from centre | 15.2 cm | 20.4 cm | +34% |
| Elbow joint, out | 37.8 cm | 45.3 cm | +20% |
| Hip joint, out / height | 9.9 cm / 1.015 | 10.4 cm / 1.043 | +5% / +3% |
| Knee joint height | 0.563 | 0.568 | +1% |
| Ankle joint height | 0.073 | 0.082 | +12% |
| Foot, lowest 5 cm, heel to toe | 24.9 cm | 30.7 cm | +23% |

What this means:
- **The bodies are different meshes.** 9,562 welded vertices and 24,100 triangles against 11,108 and 27,934; only 29% of
  Body Type 1's UV positions appear on Body Type 2 [measured]. So `body_map.py`, which pairs Body Types 1 and 3 vertex for
  vertex, can't be used as it is; `references/other-bodies.md` §2 already says a map between them "would need another
  method". This is the main new piece of work (§5).
- **The skeleton has the same bone names** [measured], so the weights transfer by name. The export still uses Body Type 2's
  own armature and takes the weights from its own body [doc].
- **The torso changes most:** no bust, a broader chest and shoulders (+34% out), longer arms, and a different crotch. The
  legs change least (knee at the same height). The feet are 23% longer.

## 4. Method, item by item

**Carry the finished pieces, don't rebuild them [mine].** Each Body Type 1 piece moves onto Body Type 2 keeping its
topology and UVs, so the one texture set serves both bodies (no second set of DDS files), as on Derethee's five refits.
Then each piece is checked against its own rule (what holds it, what hangs) and fixed where the body change breaks it.

| Piece | How it moves | What I expect to fix |
| --- | --- | --- |
| **MD jacket** | Draped again in Marvelous Designer from the **same pattern** on a Body Type 2 avatar, the way a garment is graded to another wearer. Same pattern, same mesh, so the same UVs and maps | Sleeve length and the shoulder seam on the +34% shoulders: graded in the pattern (sleeves, across-back, chest), not stretched. The stand collar round a thicker neck |
| **Crop top** | Carried by the new map (§5) | The bust shaping goes: on a flat chest the knit lies on the chest and bridges the hollow down the sternum on the tape-measure line, never sinking into it. The owlbear patch keeps its size and sits centred on the chest |
| **Shorts and belt** | Carried by the map | Room at the front for the masculine crotch, the fly kept straight; the denim still falls plumb from the seat and belly (`fall_floor`). The belt stays level and keeps its eyelet count |
| **Garters** | Hung again by their own rule (taut from the belt-loop hanger to the thigh band's O-ring) after the shorts and thigh bands are fitted | Strap length follows from the new points; hearts, rings and keepers keep their size |
| **Thigh bands** | Carried by the map | Elastic on a thicker thigh: they stay level and closed |
| **Boots** | Carried as whole objects with the foot, scaled along the foot to the longer foot and let out where the calf comes within clearance; soles on the ground | Rigid parts (pom-poms, mascot patch, cord) keep their size [as on the gnome refit: rigid parts scale evenly] |

## 5. What has to be built first

1. **A Body Type 1 → Body Type 2 surface map** (`tools/body_map.py`, new mode). The skeleton warp that `body_map.py`
   already has (each vertex moved by its own weights from one rest pose to the other, `--bone-scale` for longer limbs)
   brings Body Type 1 onto Body Type 2; each warped point is then laid on Body Type 2's nearest surface. The output is the
   same `map_HUM_F_HUM_M.npz` that `refit_to_body.py` reads, so the refit itself is unchanged. The bust is the hard spot,
   where a warped point has no counterpart; the map's gate (anchored share, turned-over triangles, distance to the
   surface) is reported before any garment is moved.
2. **Body Type 2's walk, run, sprint and idle, for the human and the elf.** `HUM_M` and `ELF_M` loops aren't extracted yet
   (`reference/game/anims` has none) and `anim_poses.MOTION_SETS` knows only `HUM_F`. Both are added, so the pose checks
   run every set that wears the mesh, as the rule says: a human-only result is not a pass.
3. **A Body Type 2 avatar in Marvelous Designer** for the jacket, prepared the way the Body Type 1 one was
   (`tools/hello_owlie_md_jacket_prep.py`).
4. **A workbench for Body Type 2** (`hello-owlie-m.blend`) and the export for `HUM_M` (its armature, its joint list), with
   each item's `art/mesh/HUM_M.glb` beside `HUM_F.glb`. The builder already takes a second body per item.

## 6. Checks before you see it

For each item, before any render goes to you:
- the garment review (`docs/garment-review.md`): all four questions answered from the built Body Type 2 mesh, a new
  `review/audit.md` section per item, and the `garment-reviewer` agent's fresh look;
- clay renders on Body Type 2 beside Body Type 1 (front, back, sides), then textured;
- pose checks on `HUM_M` and `ELF_M` idle, walk, run and sprint;
- the export checks, and the triangle count of each item for the second body.

**Cost for players [measured: today's Body Type 1 counts]:** a second body adds about as many triangles as the first, in
its own file: Jacket item about 25,100 + 86,800 close up, Top and Shorts 86,800, Boots as now. Only one body's meshes load
for a character, so the game draws no more for anyone; the download grows by the meshes, not the textures.

## 7. Stages and where you look

| Stage | What | Your look |
| --- | --- | --- |
| A | Map (§5.1), loops and MOTION_SETS (§5.2), workbench | The map's gate numbers and a picture of Body Type 1 laid onto Body Type 2 |
| B | Boots | Clay beside Body Type 1 |
| C | Top, shorts, belt, garters, thigh bands | Clay, front and back, plus the crotch and chest close-ups |
| D | MD jacket on the Body Type 2 avatar | Clay and the pattern changes |
| E | Weights, textures (shared), pose checks, export, build 1.0.0.31, install | In game on Astarion and a human man (§8 Q3) |
| F | Release, on your word | Listing, tags, the cover (§8 Q5) |

## 8. Questions (default in bold)

1. **Same design on Body Type 2, fitted, not redesigned?** **Yes** (§1).
2. **The crop top on a flat chest: keep it the same height (cropped above the navel)?** **Yes**: the hem stays at the same
   place on the body, measured from the navel, not at the same height off the ground.
3. **Who tests it in game?** **Astarion (an elf, the character asked for) and Wyll or Gale (human men)**, plus a tiefling
   man if one is handy.
4. **Map first, then stop?** **Yes**: I stop after stage A to show the map's numbers, since the method is new.
5. **When it passes:** **update the mod.io page and the Outfit Pack with Body Type 2 added**, the "Body Type 2" tag added
   to the page's tag set, and a Patreon and Ko-fi post (a new body type is a content update). The live mod.io file is still
   1.0.0.25, so this release also brings the new jacket. All of it on your word.

## 9. Stage A results (2026-12-07)

You confirmed the plan and all five defaults: "Yes please begin".

**The map** (`python tools/body_map.py HUM_F HUM_M --surface`, `build_surface`; `reference/game/bodies/map_HUM_F_HUM_M.npz`)
[measured]:
- Body Type 1 is warped onto Body Type 2's skeleton (stretched along each bone), then settled onto its surface in 12
  rounds, each moving it by its displacement smoothed over its own mesh, so the bust settles flat as a whole.
- Hide regions held apart: arms, hands, wrists, shoulders, feet. Joined: the neckline bands with the torso (held apart,
  Body Type 1's band squeezed to 0.08 of its size), and torso, thighs, knees and shins (held apart, the knees came 28 mm off
  and the waist sheared into a band of triangles under the waistband).
- Distance to Body Type 2 before the last projection: median 0.59 mm, 99% 5.7, largest 19.6 (the shin's lowest ring at the
  foot). Stretch per triangle: median 1.15, 1% 0.55, 99% 1.59. Turned over: 53, of which 50 under the soles (the boots
  take a foot transform there) and 3 at the wrist and upper arm.
- Picture: `review/body-type-m/stageA-map.png` (Body Type 1, then it laid on Body Type 2 front, side, back; red stretched,
  blue squeezed). The red is the real change: the shoulders and the back's breadth.
- A dry refit of the boots through it (no options tuned) ran: the map's faces lie a median 0.24 mm from Body Type 2 (99%
  2.5), and the foot fit took 1,341 of 1,353 pairs. Its crossings (fur and upper, cord and pom-poms) are stage B's work.

**The loops:** `HUM_M_Rig` and `ELF_M_Rig` idle, walk, run and sprint extracted and converted to `reference/game/anims/`;
`anim_poses.MOTION_SETS["HUM_M"] = ("HUM_M", "ELF_M")`. Tiefling and half-elf men have no locomotion of their own. The knee
bends further than on Body Type 1: human run up to 120 deg, elf sprint up to 128 (Body Type 1: run 95-101, sprint 117).

**The workbench** is made by `refit_to_body.py` itself (it swaps the body and armature in), so it comes with stage B.

## 10. Stages B-E (2026-12-07 to 2026-12-08)

B (boots), C (top, shorts, belt, garters, the crotch fix and pouch) and D (the jacket graded and re-draped in MD, the maps
shared) are written in each item's `review/audit.md`, section "Body Type 2". E: weights, pose loops (HUM_M, ELF_M),
`art/mesh/HUM_M.glb` for all three items (`tools/export_hello_owlie.py` takes the workbench's body), LODs, HUM_F.glb of
the top and jacket re-exported for the crotch fix, `bodies` HUM_F + HUM_M in each outfit.json, audits stamped, build
1.0.0.31 installed and the Toolkit synced on 2026-12-08. The root templates map Human Male to the HUM_M visual. Next: your
look in game on Astarion and Wyll or Gale (§8 Q3). The Mod Manager description still says Body Type 1; it changes with
the release (F).

## 11. In game and release documents (2026-12-08)

1.0.0.31 in game: "nearly perfect", but skin showed behind each armpit. 1.0.0.32 has the jacket masking `Shoulders`
(jacket `review/audit.md`, "1.0.0.32"). It passed: "I've checked Astarion, Wyll, and a tiefling male and all look
correct." The release is on the Friday cadence (the user). The documents were updated ahead of it, with nothing
published: the listing (summary, tags, fit lines, update note, review questions 8-10) and its HTML, the Mod Manager
text (`bundle.json`), the Patreon and Ko-fi post draft (`docs/patreon-posts.md`, 6a), and the pack's pending changes
(`projects/outfit-pack/publishing/modio-listing.md`, "Pending").
