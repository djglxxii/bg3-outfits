# Developer handbook

The running record of what we learn while making outfits: discoveries, tips and tricks, dead
ends, tooling quirks, and how the user likes to work. It is the inbox for revising the skills
(`.claude/skills/bg3-outfit-blender/`, `.claude/skills/bg3-character-render/`,
`.claude/skills/bg3-ingame-photos/`) and the docs. It
started on 2026-11-20. Lessons from before then, through Derethee, were already folded into the
skill and docs that day. The `handbook-fold` skill folds entries into the skills as general rules;
`python .claude/skills/handbook-fold/scripts/handbook.py list` shows what is still open.

## How to add an entry

- Write it when you learn it, not at the end of the task. Context summaries lose the details.
- Put the newest entry at the top of **Entries**.
- Keep it short: what you found, why it matters, and the evidence as a link (a
  `validation.md` section, a commit, a file, a measurement). Don't paste long output.
- Label numbers as the docs do: [measured], [doc], [agreed], or [mine] for a proposal not yet
  confirmed.
- When an entry is folded into a skill or doc, change its status to the file it went into and
  the date. Don't delete it.
- Where the image model's brief (`docs/outfit-reference-brief.md`) or the pack it produced wasn't
  helpful or could be better, add an entry in Reference with a title starting "Brief:", status open.
  The user asked for these on 2026-11-28 ("going forward, make notes ... where the
  outfit-reference-brief.md wasn't helpful or could be improved and we'll make revisions to it"). They
  are collected for the brief's next revision; an edit to the brief goes into the fitter's copy
  (`C:\src\bg-outfit-fitter\outfit-reference-brief.md`) and `reference/game/brief/` too.

```markdown
### YYYY-MM-DD · Area · Short title
What was learned, in a sentence or three.
- Evidence: link or measurement
- Status: open | folded into <path> (YYYY-MM-DD) | nothing to fold: <why> (YYYY-MM-DD)
```

Areas: Planning, Reference, Modelling, Fitting (carrying an outfit to another body), Skinning, UVs,
Textures, Cloth, Review (renders, posed shots and what they show), Export, Builder, Game data, Toolkit
and release, Character renders (promotional renders, character materials and save references too),
Tooling, Working with the user. Use one of these instead of inventing one: Bodies, Fit and Refit are
Fitting; Items is Planning or Builder; Triangle budget is Planning; Mesh is Modelling or Export; Materials,
Dyes, Texture and Texturing are Textures; UV is UVs; Footwear is Modelling, Reference or Skinning by stage;
Skin pieces is Modelling or Builder; Release, Icons and Thumbnails are Toolkit and release; Promotional
images, Promotional references and Save references are Character renders; Turnarounds are Reference; Distance
versions are Export; Packaging is Builder; Workflow and Working method are
Tooling or Working with the user; User is Working with the user. Give an entry one area, not two.

## Where else things go

The handbook gets an entry for every lesson. These files keep the full record, and an entry
links to them:

| What | Full record |
| --- | --- |
| What a build did in game | `docs/validation.md` |
| Stable facts: file formats, settings, game data | `docs/windows-workflow.md`, `docs/outfit-art-workflow.md` |
| What other mods do | `docs/third-party-mod-study.md` |
| Symptom → cause → fix | the skill's `references/failure-modes.md` |
| The method, stage by stage | the skill's `SKILL.md` and `references/` |

## Entries

### 2026-12-06 · Process · A parts file checked before the build (the blender-by-parts skill, read for ideas)
The user asked what `github.com/cth9191/blender-to-web` (its `blender-by-parts` skill) could teach the outfit work.
It writes the object down as one `parts.json` before any modelling: per section its space, its items with counts,
what it attaches to, and an "interfaces" block with the numbers where two sections meet. A fresh agent checks that
file by arithmetic before anything is built (their run: 14 clashes found in text), and a script checks the built
model against the same file. We have the inventory (`objects.md`, prose) and the heights (`targets.json`), but the
counts, what holds each piece, the top layer at each overlap and where each cord ends are first written in the audit
after the build, by hand, and nothing reads them back from the mesh. Kunoichi 1.0.0.9-1.0.0.12 were four builds for
cord ends and a lap end that such a file would have asked about at intake. Proposal [mine], not agreed: one
`pieces.json` per outfit holding the inventory rows, targets, counts and the construction rows; a check of it before
modelling; `outfit.py audit` comparing the mesh with it. Their fixed space boxes, one builder per section and blind
A/B judging don't suit cloth on a body.
- Evidence: the skill's `references/parts-file.md`, `prompts/parts-inspector.md`, `references/lessons.md`;
  `projects/kunoichi/reference/pack/objects.md`, `targets.json`; `projects/kunoichi-clothes/review/audit.md`
- Trial (2026-12-06, the user: "Yes, draft it"): `projects/kunoichi/reference/pack/pieces.json`, written after the
  build from the records: 20 pieces, 19 joins, how each item opens. A first check of the file found three counts no
  record holds (eyelets and crossings per side of the lacing, the bows' tassels) and no mesh named for the hook and eye.
- Checked (2026-12-06, the user: "proceed to do the check"). A fresh agent given only `pieces.json` and the pack's
  front and back views returned FIX FIRST with 18 findings. Three are what Kunoichi 1.0.0.9-1.0.0.11 were built to
  fix (the crossed panels' under end held by nothing, lace ends that only "stop under the panel", the nape closure);
  two are the open questions already with the user (the fan on one pass of cord, the brief's raw edge); one is new
  (nothing fixes the channels along the sash). It also caught the file's own contradictions (skirt heights, channels
  with closed ends that a cord runs through) and listed the numbers that live only in build scripts. Against the
  mesh (`tools/pieces_vs_mesh.py`: loose parts and height range per named mesh, read-only) the counts agreed (fan 14
  parts, cord knots and tails, 2 tails, 9 sandal parts a foot) and three file errors showed: the fan is 22 cm, not
  the block-out's 27 [measured]; two bows are in `KN_TopCords`; the hook and eye is in `KN_TopBow`. The file is
  corrected (trial 2). Format lessons from the inspector: `held_by` as piece id or body landmark plus a kind, one
  shape for thickness and count, typed stations, ordered steps for opening, no build history in the file.
- Status: folded into docs/pieces-file.md (new), docs/reference-pack-workflow.md (steps 1 and 7), docs/garment-review.md
  (§3), the outfit skill's SKILL.md and references/stages.md (stage 1) (2026-12-06; the user: "Yes, next outfit"). Not
  built: a gate in `outfit.py audit`, and a script that compares counts by itself; both wait for the first intake.

### 2026-12-03 · Toolkit and release · The cover composer's 2 × 2 grid: four panels cut from the three-item plate, and a note under a label (Pop Princess)
`tools/compose_thumbnail.py` now builds four panels when the spec lists four items: the plate's right-hand column (two
stacked panels, x 1189-1809) is copied, evened in height and narrowed, and set down twice; the old left panel is erased
and the backdrop between is the plate's own gap texture, mirrored and feathered. Three faults showed only at full size,
not at 320 px: the old item pictures still inside the copied panels (the inside mask stopped at their bright pixels;
fixed by taking the outline only within 45 px of each side), the old tall panel's outline at x 645 (erase from x 600)
and a hard edge round the fill (feather plus a dark ramp). An item's optional fourth field is a note, set in italics
under its label: the user wanted the Peekaboo panel to say the Modest version exists rather than spend a panel on it.
- Evidence: `projects/pop-princess/thumbnail.json`, `projects/pop-princess/thumbnail-brief.md` ("Panels"),
  `docs/modio-thumbnail-template.md` ("Panel layouts").
- Status: folded into the skill's references/release.md ("Four items, and a note under a label"; "Combination items on a cover") and docs/modio-thumbnail-template.md ("Panel layouts") (2026-12-03)

### 2026-12-03 · Character renders · Finding an NPC's look: name handle, level character, character visual (Nym Orlith for Pop Princess)
An NPC is not a root template you can search by name. The chain that worked: `bg3_loca` on her name gives the handles;
the level characters that use one (`Mods/GustavDev/Levels/<level>/Characters/_merged.lsf`, in Gustav.pak; Nym was in
BGO_Main_A, not the CTY levels) give her `CharacterVisualResourceID`; `CharacterVisuals_GustavDev` holds that visual
(head, hair, piercings by locator, three material presets and her own values); the head's own bank
(`Characters/Elves/Heads/[PAK]_ELF_F_Head_E`) gives its materials. Her template chain says the body: a Seldarine drow on
`Elves_Female`, so Body Type 1. A preset with `ForcePresetValues` True (her skin) is applied after the visual's own
values, the others before (`reference/game/nym-promo/prep_nym.py`). Minthara's prep and the companion bake then took her
with only the ids changed; the outfit side is the Serelith render's (tools/render_lods.py's scene). The user dropped her
after the first full render: "eh I don't like her skin tone with this outfit. let's go back to Serelith". Next time [mine]:
show a quick body render in the outfit's colours before the head work, so a character's skin can be judged against
the outfit early.
- Evidence: `reference/game/nym-promo/` (local: `prep_nym.py`, `render_nym.py`, `renders/nym-face-v1.png`,
  `renders/nym-body-v1.png`).
- Status: folded into the bg3-character-render skill's references/character-data.md (§3a "A game NPC") and SKILL.md (stage 1; "Judge the character on the outfit before the head work") (2026-12-03)

### 2026-12-03 · Modelling · A hem tilted toward the back: one plane, each column's rows stretched, so the passed skirt's faces, UVs and maps carry over (Pop Princess Peekaboo test)
The Peekaboo skirt's hem rises from z 0.88 in front to 0.96 or 0.99 at the centre back (the user's two heights) on one flat
plane through the level hem (`--hem-back` in tools/create_pop_princess_skirt.py). Below the seam each pleat column's rows are
stretched to its own hem, `zrow = SEAM - (SEAM - z)(SEAM - hemz)/(SEAM - HEM)`, so the pleat count, depth (12 mm at every
hem point) and face list stay as passed: the variants take PP_Skirt's UVs loop for loop and wear the clothes item's maps
unchanged (tools/uv_pop_princess_skirt_hike.py). Costs [measured]: the pleats' paint is squeezed to 0.67 / 0.55 of its
length at the centre back; the back hem sits above where the weights turn into the legs (z 1.00-0.93), so its leg share
drops to 81% / 50% (the level skirt: 100%). Raising a hem uncovers what it hid: the thong's back strip, trimmed at 1.03
for the level skirt, had to be restored up the cleft to 1.08 (PP_BriefsHike).
- Evidence: projects/pop-princess/review/skirt-hike-v1.png; stage3-PP_SkirtHike960.json, stage4-skirt-hike-skin.json,
  stage5-skirt-hike-uv.json in the same folder. In game (2026-12-03) the user picked 0.96: "A is just right. B is too
  overt" (docs/validation.md, "Pop Princess Peekaboo skirt test 1.0.0.6"). For a seat that should just show, the hem at
  the buttock crease plus about 2-3 cm [measured: crease z 0.93-0.94, picked 0.96] read right; at the fullest point it was
  too much.
- Status: folded into the skill's references/modelling.md ("A new hem on a garment that passed") (2026-12-03)

### 2026-12-03 · Release · A black item on a transparent icon reference is black on black for the image model
The icon reference is RGBA, and the RGB under alpha 0 is black, so a black lace choker all but vanished in it (opened in
a viewer it showed as a ring of faint dots). Composite the reference on mid grey (150, 150, 155) before attaching it, and
say in the prompt that the grey is only there to show the item. The call (`--background=transparent`) still came back
with real alpha, see-through lace holes and a clean edge, first time ($0.054). The same render also set the layout for
two pieces worn 30 cm apart: the choker's ring levelled with its axis up as worn, the navel bar standing in its middle
at 2.5x [mine] so the bar reads at 64 px (`choker` in `tools/render_pop_princess_icon_refs.py`; references/release.md,
"Pieces that sit apart on the body").
- Evidence: `reference/game/pop-princess/refpack/prompts/icon-choker.txt`, `projects/pop-princess-choker/art/icon/PopPrincessChoker.png`
  (fill 0.92).
- Status: folded into the skill's references/release.md ("Show a dark item on mid grey") and references/failure-modes.md (2026-12-03)

### 2026-12-03 · Skinning · A plain choker on the Harlequin weights lets the throat through its top edge; fold the face bones into Head_M (Pop Princess)
The Harlequin method copies the neck skin's weights but drops head triangles whose face-bone share is over 0.05. At the
band's height the throat is 0.08-0.18 `gullet` (plus 0.02-0.03 `jaw`) on five heads [measured: HUM_F B and E, ELF_F A,
HEL_F C, TIF_F A], and `gullet` hangs under `jaw` under `Head_M` in the head's skeleton, so in body animations the throat
follows the head. Without those triangles the band's front copied the neck below and beside it (Head_M 0.24 against the
throat's 0.39), and head B's throat came 4-6.6 mm out through the band's top edge in the sneak walk, jump, inspect and
the cast (power) [measured]. The Harlequin choker has the same numbers (passed in game), but its ring and pendant cover
the throat. Folding the face share into Head_M and keeping every neck triangle: nothing comes through in any of 428
poses except 1.0 mm at one back vertex in the cast.
- The cost: the band's front now stretches with the throat, its height up to 1.8x in the sneak and jump and 2.3x in the
  cast; head B's own throat skin stretches 2.3x and 3.1x there. Averaging each column over the band's height keeps the
  height within 5% but lets the throat through again: 1.4-1.7 mm in jump, landing and inspect, 5 mm praying, 7 mm in the
  cast [measured]. Rendered, the first bulges up at the throat; the second shows nicks in the top edge.
- Evidence: `tools/skin_pop_princess_choker.py` (`--face`, `--band`), `tools/check_pop_princess_choker_poses.py`
  (`choker=HQ_Choker bar=none` measures the Harlequin band), `projects/pop-princess-choker/review/stage4-poses.json`,
  `stage4-poses-column.json`, `stage4-poses/sheet-choker-A-vs-B.png`
- Status: folded into the skill's references/skinning.md ("The throat moves with the head") and references/accessories.md §10; the user picked A, passed in game on every Body Type 1 race, 1.0.0.28 (2026-12-03)

### 2026-12-03 · Modelling · A choker fitted to the largest neck stands 3-4.5 mm off a typical one; a tighter fit isn't worth it (Pop Princess)
For a lace choker meant to read "almost a tattoo", measured against each of the 31 HUM_F heads' necks
(`build-sock-hop-scarf/neck.npz`; an 18 mm band at z 1.574): laid 1.0 mm off the largest neck, the band's median gap
per head is 2.7-4.6 mm (3.9 typical), up to 8 mm in places, and no head touches it. Different heads are largest at
different angles, and the taut band bridges the throat's hollows, so the envelope is bigger than any one neck. Fitting a
smaller neck gains little and lets skin through: the 75th percentile brings it 1.1 mm closer with 10 heads within
0.3 mm or inside (2.0 mm deep); the median, 1.6 mm closer with 24 [measured]. Keep the largest-neck fit;
`meshlib.NeckField` (moved from the Harlequin choker) takes a `percentile` to rerun the comparison.
- Evidence: `projects/pop-princess-choker/review/stage3-choker.json`, `stage3-choker-sheet.png`; `tools/create_pop_princess_choker.py`
- Status: folded into the skill's references/accessories.md §10 ("A choker is fitted to the heads' necks") and docs/outfit-art-workflow.md ("Body landmarks") (2026-12-03)

### 2026-12-03 · Game data · The HUM_F navel is painted, not modelled; Sugewa's navel piercing (Pop Princess)
The Body Type 1 body has no navel in its mesh: the belly's front midline has vertices only at y 1.2268, 1.2026,
1.1756 and 1.1458 [measured, `reference/game/bodies/HUM_F/HUM_F_NKD_Body_A.gltf`]; the navel is in the skin's maps.
Place a navel piercing from the normal map, not from the mesh. Sugewa's "Sugewa Piercing" (Underwear slot, Rarity
VeryRare) is one 72-vertex barbell, 14 x 25 mm, on the midline at y 1.155-1.180, straddling the skin (z -0.111 to
-0.120 against the skin's -0.115) [measured from its GR2]. Its lower ball ends at 1.155, the height of the Pop
Princess skirt's front waistband top [measured from both skirts' GLBs]: a navel piece over a low-rise skirt has
about 1.5 cm to fit in.
- Evidence: `reference/game/mods/AYU_BDO_Sugewa/Public/*/Stats/Generated/Data/Armor.txt` (`AYU_BDO_Sugewa_Piercing`);
  `reference/game/mods/AYU_BDO_Sugewa-gltf/piercing/`
- Status: folded into the skill's references/accessories.md §10 ("A navel piece is placed from the skin's maps") and docs/outfit-art-workflow.md ("Body landmarks") (2026-12-03)

### 2026-12-03 · Release · An icon prompt that asks to close a gap and fill the square widens the item (Pop Princess Peekaboo icon)
The user: the Peekaboo icon "looks horizontally stretched like it's for a fat character". Its prompt asked the model to
move the skirt up to the tee "and fill the square as one tall shape"; it closed the gap by widening the tee and flaring
the skirt (tee width 1.54 skirt heights against 1.38 on the matching Modest icon [measured]). `fit_icons.py` scales
evenly, so the widening was the model's. Redone with the approved sibling icon sent first as the guide for width, view
and light ("do not stretch the pair sideways to fill the square: empty transparent space at the sides is fine") and the
reference render second for the design; that came out as slim as the sibling. The first round also lengthened the crop,
so the crop had to be pinned in words ("its hem runs along the bottom of the bust curve ... about half as tall as it is
wide across the sleeves"). Four candidates, $0.25 (`reference/game/pop-princess/refpack/prompts/icon-clothes-slim.txt`,
`icon-clothes-short.txt`; sheet `projects/pop-princess/review/icons-v4-peekaboo-candidates.png`).
- The user picked D (the second of the pinned-crop pair): "go with D". In 1.0.0.23.
- Still wide on the cover; the user: "why does the peekaboo version keep looking horizontally stretched", then "just
  squish it a bit". Measured against the item itself, an orthographic front render of the model (the turnaround's
  `front.png`), D's tee was 1.97 wide per unit of height against the model's 1.74 and its skirt 1.49 against 1.33: both
  12-13% too wide [measured]. "As slim as the sibling" had compared it with a different garment: the Modest icon is a
  full-length tee, so it showed nothing about the crop's own proportions. A crop top and a mini skirt are short pieces,
  and the model draws them a full tee's and skirt's width. Fix: the icon scaled to 0.89 of its width, centred (tee 1.76,
  skirt 1.33 after); 1.0.0.26 (`projects/pop-princess/review/icons-v5-peekaboo-squish.png`, before and after).
  Rule: before showing an icon, measure each piece's width to height in it against a front render of the model, and
  scale it sideways to match. Proportions come from the model, never from another icon.
- Status: folded into the skill's references/release.md ("The icon's proportions come from the item") and references/failure-modes.md (2026-12-03)

### 2026-12-03 · Builder · A bundle member without loot.json lands loose in the chest (Pop Princess 1.0.0.21)
The user saw an extra skirt in the tutorial chest, outside the backpack. `pop-princess-covered` (the Modest Tee and
Skirt) had no `loot.json`, so it took the default delivery, straight into `TUT_Chest_Potions`, while the backpack
held it too. Every member that a container holds needs `{"delivery": "none"}`. The bundle build now refuses an item
that is both in a member's container and loose (`chest_twice` in `bg3outfits/bundle.py`, test
`test_bundle_refuses_an_item_both_in_a_container_and_loose_in_the_chest`). Fixed in 1.0.0.22. To check an installed
pak, extract `Public/<module>/Stats/Generated/TreasureTable.txt`: only the bag should be under `TUT_Chest_Potions`.
- Evidence: the 1.0.0.21 pak's treasure table had a second `TUT_Chest_Potions` with `I_ARM_PopPrincessCovered`
  [measured]; the other installed outfit paks and the Outfit Pack had only their bags.
- Status: folded into the skill's references/release.md ("A new item beside items that exist") and references/failure-modes.md; the build refuses it since 1.0.0.22 (2026-12-03)

### 2026-12-03 · Other bodies · Body Type 3 for a garment with hardware and skin pieces (Dragon Officer 1.0.0.18)
How it was carried, in order (`tools/refit_dragon_officer.py`, docstring has each option's reason):
- Hardware made of several objects (a ring through a riveted keeper, a vial on the ring) crossed itself after the rigid
  carry: 68 + 34 + 30 face pairs [measured]. `tools/seat_hardware_clusters.py` seats each cluster as one solid on its
  strap's triangle and lifts it clear: all 0. Studs over two straps need both as carriers (`DO_Belt+DO_HipStrap`):
  carried by the belt alone, one went 6 mm through the hip strap.
- A carried skin piece left a crack at the back of the knee. Cut the skin pieces again from the new body instead and
  keep the source's reshaping through the map (`tools/skin_pieces_on_body.py`): the joins come out exact and the
  weights are the body's own.
- Karlach wears the HUM_FS mesh over TIF_FS. `tools/clear_second_body.py` gained `--hidden`/`--hidden-outside`: it
  masks the hidden regions' faces rather than dropping them, and the final snap skips the vertices that are inside on
  purpose. Before that it moved pieces 69-617 mm.
- Skin twins for Body Type 3: `SKIN_MATERIALS` HUM_FS 9106a412, TIF_FS 6d46fd76 (from the FemaleStrong body banks);
  `SKIN_TWINS["TIF_FS"]` points at Tiefling Female Strong a5789cd3, which Karlach reaches through DefaultParent.
  Elves and half-elves have their own FS skin (ELF_FS a4aca4bd) but stay on HUM_FS, as on Body Type 1. To be seen in
  game.
- Weights for a Larian-derived dress: copied from Larian's own HUM_FS doublet
  (`skin_dragon_officer_tunic.py --body=HUM_FS`). HUM_FS's own loops are only idle, walk, run and sprint; the
  pose checks fall back to HUM_F's for the rest.
- Offline, before the game: walk shows the thigh through the skirt's front panel (12 of 20 frames, Body Type 1: 0;
  `projects/dragon-officer/review/skirt-loops-hum_fs.json`). The toe sinks deeper in run and sneak because the foot is
  about 17% bigger. Test characters (the user): Karlach, a Body Type 3 human, a half-elf and an elf.
- Status: folded into the skill's references/other-bodies.md (§1 Body Type 3 skin materials; §3 hardware clusters seated as one solid, skin pieces cut again from the new body; §4 clearing a second body with --hidden) (2026-12-03). Passed in game 2026-12-03 (docs/validation.md, Dragon Officer Body Type 3).

### 2026-12-03 · Release · Icons after a recolour: re-render the reference, and recolour a container by sending its own icon (Pop Princess 1.0.0.21)
The Wonderbringer dye left the tee and skirt icon white and pink, and the backpack matched the old skirt. Re-rendered
each set's icon reference from the stage-6 previews (they are dye-mixed, so they show the colours as built:
`tools/render_pop_princess_icon_refs.py --item=clothes|covered`), named the colours in the prompt as well ("dusty
mauve-pink ... exactly the colour of the tee in the reference"), and for the bag sent the approved icon first and the
new reference second, asking for "the same design ... recoloured": it kept the shape, crest, zip and charm and swapped only
the colours. Three calls, $0.18, all usable first time (`reference/game/pop-princess/refpack/prompts/icon-*-wonderbringer.txt`,
`icon-covered.txt`; sheet `projects/pop-princess/review/icons-v3-wonderbringer.png`). A dye change is also an icon
change: check the icons whenever an item's default colours move.
- Status: folded into the skill's references/release.md §1 (a colour change is an icon change; recolour a container by sending its own icon) (2026-12-03)

### 2026-12-03 · Release · A second item from pieces another item already has: share the objects, append what differs (Pop Princess Mary Janes)
The user asked for Sock Hop's Mary Janes on their own as a fourth Pop Princess item, beside the warmers item that wears
the same shoes. Method: a new project (`outfit.py new`), a new collection in the workbench that links the shoes item's own
objects (not copies, so a fix reaches both items) plus the piece that differs, appended again from its source workbench:
Sock Hop's sock with the lace ruffle the warmers item had deleted (`tools/pop_princess_maryjanes_item.py`). Maps,
material, distance settings and icon copied from Sock Hop's project. Proof it is a copy: the exported Body has Sock
Hop's 32,998 vertices and 55,980 triangles at 0.0 mm, in the same order; the distance versions match level for level,
plus the tiefling knee lip (52 triangles). Rename the existing item when the new one would share its name (here "Pop
Princess Leg Warmers and Mary Janes"), and add the new item to the bag and the bag's text.
- Tip: saving the workbench for an unrelated change makes a texture script's bake cache stale, and a re-bake can shift
  maps that passed in game. When the meshes it bakes didn't change, touch the cache, recompose, and diff the maps
  against the previous ones: here only the waistband strip changed, where the maker's badge moved to her right
  (`texture_pop_princess_clothes.py`, MAKER x -45; the render shows the lettering mirrored, as every render of this
  mirror-handed workbench does; `projects/pop-princess/review/makers-badge-right-hip.png` is flipped to game handedness).
- 1.0.0.20 installed, not yet seen in game.
- Status: folded into the skill's references/modelling.md ("Fork the nearest item that passed in game": link the objects), references/release.md §1 (rename, the bag's text) and references/texturing.md §1 (a stale bake cache) (2026-12-03). 1.0.0.20 not yet seen in game then.

### 2026-12-03 · Other bodies · A skin piece's edge on a twin body: tuck a lip under the next region (Pop Princess 1.0.0.15)
The user, on tieflings in the Pop Princess shoes: "where the lower leg joins with the knee you can see a very thin
line/gap separating the two". The skin twin was in the build (tiefling skin material); the line is geometry. The leg piece
is cut from Body Type 1 and meets its thigh exactly (0.0 mm); Tiefling Female's knee edge is 0.2-1.3 mm off it (median
0.5 mm; up to 1.28 mm inward at the inner knee, 0.88 mm higher at the front), so the piece's rim stands proud of her
thigh. Sock Hop has the same piece, but its skirt hides the knee. Fix: `meshlib.skin_lip`, the thigh's own first ring of
triangles above the edge, its far vertices 1.5 mm in [mine], each on its body vertex's weights, UVs and normal
(`tools/pop_princess_knee_lip.py`, `review/knee-lip.json`). It stays 0.8-1.5 mm under the thigh over 272 frames of the
game's loops. Rays at her edge, back faces culled: 186 of 746 pass through the seam with the piece alone, 115 with the
lip, level with Body Type 1's 113 (no gap there; the rest is grazing angles). Dead end first: a lip with rows placed
between the body's vertices (body weights interpolated) surfaced through the thigh in the walk, because linear blend
skinning moves such a point off the triangle above it. Build anything that must stay under a surface from that
surface's own vertices.
- Status: folded into the skill's references/other-bodies.md §1 (tuck a lip under the next region) and SKILL.md, Lessons (what must stay under a surface is built from its own vertices) (2026-12-03). Passed in game (1.0.0.15).

### 2026-12-03 · Textures · Scripted wear on a kept uniform: shade only, and it has to be stronger than it looks offline (Dragon Officer 1.0.0.16)

The user asked why the uniform carried no wear; we had forked Mosh Pit's texture script without its wear paintings. They
picked scripted wear over painted ("let's try A"). `tools/texture_dragon_officer.py` ("wear (option A)", `--wear=0` turns
it off) changes only tone, roughness and a little height, so the dye solve and the drawn borders are left alone:
- leather: `texlib.leather_wear` (20 mm crackle, flecks, mottled scuffs). How much it rubs (zone) is 0.30 everywhere,
  rising to 1 within ~6 mm of a piece's own edges, on a pauldron's top, the boot's toe and heel counter, and the crease
  across the front of the ankle;
- cloth: mottled paler and rougher rub within ~35 mm of the free edges (hem, slits, cuffs, collar) and 60 mm below the belt.
My first strengths (scuff 0.45, cloth pale 0.20 within 18 mm) didn't show in the close-up renders: the scuff's 95th
percentile was 0.12 on the boots and only 2.9% of the cloth was rubbed. The second pass (scuff 0.80, crack 0.45, cloth
0.35 within 35 mm, base zones 0.30/0.12) shows as light wear. All numbers are [mine]; the in-game look is pending.
Before/after renders: `reference/game/workbench/build-dragon-officer-wear-cmp/` (cmp_*.png; the old maps are in
`build-dragon-officer-tex-<item>/before-wear/`). Trap found on the way: a tunic-only clause (`names.index("DO_HipStrap")`)
broke the boots' run. The boots hadn't been retextured since it was added. A per-item script must guard every piece lookup.
In game 1.0.0.16 looked the same as 1.0.0.15 (the user: "I can see no difference"). One reason: the dye solve scales
the channel's colour to the mean tone, so wear that brightens leather darkens its dye, and only the contrast is left.
If wear has to read in game, test it deliberately overdone first and dial it back (1.0.0.17: scuff 2.2, crack 1.2, cloth 1.1 within 70 mm).
- Status: folded into the skill's references/texturing.md §2 (wear on a dyed part has to be overdone offline) (2026-12-03). 1.0.0.17 approved in game.

### 2026-12-03 · Modelling · Reusing a passed garment: lift the shipped mesh, don't regenerate it (Pop Princess covered tee)

The user asked for a second Pop Princess tee "from Y2K Street Outfit", without the lettuce hem. Rerunning
`tools/create_y2k_tee.py` today gives a different tee: the shared cloth library changed after Y2K shipped, and under the
bust the regenerated shell differs from the one that passed in game by up to 11.2 mm (front median 3.25 mm; at the hem
0.2 mm). So `tools/create_pop_princess_covered_tee.py` loads the shipped `Y2K_Tee` from `y2k.blend` and changes only the
hem. It runs the generator twice (`--hem=lettuce`, `--hem=plain`); the shell keeps the same vertex order, so plain minus
lettuce is exactly the waves (831 vertices, at most 4.6 mm). It subtracts that from the shipped shell and adds the plain
turned hem, each column moved with its edge vertex (at most 0.46 mm). Result: 0 crossings, at least 2.3 mm off the skin.
Tip: give a generator an option for the variant rather than forking it; the difference between two runs is then a clean
delta to apply to the shipped mesh. Clay: `projects/pop-princess/review/covered-tee-v1-clay.png`.
Weights: `skinlib.fitted_top_weights` today gives the shipped tee's weights back on the shell (median difference ~0,
worst 5% at one back-hem vertex; `stage4-covered-tee-skin.json`), so the weighting library has not drifted the way the
shape library has. `tools/render_y2k_poses.py` gained `tee=`/`attr=` for any close top.
UVs: placing the bigger tee into the gaps of the finished clothes atlas, round the skirt and briefs, overflowed the map
by 12%, and it could not turn: the knit is drawn along the UVs (wales along v). So the second item has its own atlas: the
tee packed with copies of the skirt and briefs (`PP_SkirtCovered`, `PP_BriefsCovered`), the originals untouched
(`tools/uv_pop_princess_clothes.py --tee=PP_TeeCovered`; 3672 texels/m against 3837, `stage5-covered-tee-uv.json`).
A second item sharing pieces with a first: copy the shared pieces, don't share one UV map between two atlases.
Textures (`tools/texture_pop_princess_clothes.py --tee=PP_TeeCovered`): anything the views painted belongs to the
garment the views showed. The folds read from them are kept only within 6-15 mm of the crop tee [mine]; below its hem the
views show skin, so the generated crinkle takes over there. The nipple-fade points are the crop tee's own: searched on
this tee, one landed on the crop's hem edge. The badge is placed along the crop tee's centre line, so it sits at the same
heights from the front (z 1358-1436 mm against 1358-1442). Measured from this tee's own hem, it was 11 mm taller.
`stage6-covered-texture-report.json`, `review/stage6-covered-v1.png`.
In game (1.0.0.13) the user saw "rib-like marks" under the bust. Rendering with the layers off one at a time found the
cause: the invented crinkle (made for spots the views can't see, like under the arms) had spread over all the new taut
cloth. There was also a faint line where the views' painted crop hem band had been read as a fold. Now the crinkle stays
on the crop tee's own area, and both layers fade out within 10-25 mm of the crop's hem. Lesson: generated wrinkles
belong where cloth is slack. On cloth stretched over a bridge they read as ribs.
`review/modest-tee-ribs-before-after.png`; 1.0.0.14.
Then (1.0.0.14) "an arc-shaped wrinkle" below the crew neck, "it doesn't look natural": the views' scoop neckband of the
crop tee, read as a fold where this tee has plain cloth. The folds and the crinkle now also fade within 10-25 mm of the
crop's neckband (`CROP_NECK`), as at its hem. Lesson for any garment textured from another garment's views: fade at
every edge the views' garment has and this one doesn't, not only the one you noticed.
`review/modest-tee-arc-before-after.png`; 1.0.0.15.
Then (1.0.0.15), on both tees: the side below the armpit "looks like clothing that has been crumpled"; the wrinkles right
under the armpit "are fine and look natural". The crinkle again (off: smooth; views' folds off: unchanged), since the
views never show the side. It now fades out 15-28 mm from the armhole on the body panels [mine], sleeves untouched
(`CRINKLE_SIDE`). So invented wrinkles belong only at the slack places where cloth really gathers (armpit, elbow,
waist), never as a blanket over all the unseen area. `review/tee-side-crinkle-before-after.png` (as built, crinkle off,
fixed); 1.0.0.16.
Then (1.0.0.16) "a dark dimple or splotch" beside the nipple, toward the arm. From the views: their relief had a -0.36 mm
trough there (-0.53 mm as composed), 58 mm out from the body's bust point and 42 mm from where the views paint the
nipple, so the nipple fade (14-30 mm) missed it; another trough where the views stop seeing the cloth. The generated
crinkle had blurred them before 1.0.0.16. Now the views' folds taper over their last 6 mm of coverage (`VIEW_EDGE`), and
within 65 mm of the bust point (faded by 90) their troughs are kept at a quarter, ridges whole (`BUST_TROUGHS`): cloth
stretched over the bust doesn't dent. The report's `outer_bust_deepest_cells` lists the deepest 6 mm cells outward of the
bust; the spot went from -0.53 to under -0.17. Each layer removed exposes what it was hiding: check the neighbours'
relief after taking one away. `review/tee-bust-dimple-before-after.png`; 1.0.0.17.
On 1.0.0.17 the user still saw a faint splotch there and asked to compare the Y2K tee. The exported meshes match there
(positions 0.0 mm, stored normals within 0.003 degrees), as do the shaders. In the Modest Tee's maps the tone varies
under 0.6%, roughness and the dye mask are flat, and the normal map's 10 mm cell tilts are at the Y2K tee's level (max
0.041-0.064 against 0.047-0.056). Fading the views' folds out entirely there changed little, so it was not shipped.
The user then compared in game: "Its not there on the Y2K tee", and suspected the under-arm painting. Between 1.0.0.15 and
1.0.0.17 the normal map changed most in exactly that band (x 105-135 mm, z 1365-1405), where the generated crinkle had
reached. At the user's word ("revert everything back to before we started messing with the side wrinkles") 1.0.0.18
has 1.0.0.15's maps byte for byte (arc fix kept); the three changes sit behind `--side=edge,troughs,crinkle`. Lesson:
after two rounds of fixes on the same patch, compare with a garment that passed in game before a third; the user's
"these should be identical" pointed at the right test. Outcome: the user left the side as 1.0.0.18 has it ("leave it alone. It's fine";
not visible "unless someone zooms in").
- Status: folded into the skill's references/modelling.md ("Fork the nearest item": lift the shipped mesh, a variant as a delta), references/uv-layout.md ("Adding a part": a second item's own atlas), references/folds.md §5 (another garment's views; invented wrinkles only where slack) and SKILL.md, Lessons ("Measure against a baseline": after two rounds of fixes, compare with a passed garment) (2026-12-03)

### 2026-12-03 · Textures · Dyes on our outfits: lighter than on vanilla, and full-colour art takes the dye's tint; a lock to test (Pop Princess)

The user: "is the coloring of this outfit a bit inconsistent with other clothing? When I apply dyes I get somewhat
unexpected results." Two causes, measured on Pop Princess:
- **Our cloth BM is about twice as bright as vanilla's in game.** The game multiplies BM by the dye. Pop Princess's
  used texels average 0.82, read as linear; vanilla cloth averages 0.65 stored as sRGB [doc: outfit-art-workflow.md],
  about 0.38 linear. Our defaults are solved against our tone, so undyed looks right, but any dye a player applies
  comes out about 2.2x lighter than on a Larian garment. Likely every outfit made this way; only Pop Princess measured.
  The fix would be per outfit (tone down to about 0.38, defaults up by the same ratio), not the builder; offered, not done.
- **Full-colour art on a white channel (the Hello Owlie mascot method) takes every dye's colour for that channel**
  (Wonderbringer's Metal_Tertiary is orange-gold). No MSK value is undyed: black renders black. The user: "leave the
  logo out. have it's colors locked". Lead: every material parameter has `ExportAsPreset`; all 2,309-2,323 dye
  parameters in our extracted game files have it True. The builder now takes `locked_colors` in material.json (turns
  it False and leaves the parameter out of the default preset). Pop Princess 1.0.0.11 locks Metal_Tertiary (only the
  tee's logo uses it). **Unproven:** if a dye still tints the logo in game, the flag isn't what dyes read.
- Also learned: Colors of Faerun's dyes are MaterialPresetBank resources in `Content/[PAK]_FaerunColors/` (one LSF per
  dye, extracted to reference/game/mods/faeruncolors); a dye's own values set as an item's defaults make the undyed
  item look exactly as it does with that dye on.
- Status: open

### 2026-12-03 · Cloth · Bunched tubes (warmers, slouch socks, pushed-up sleeves, scrunched cuffs): drape in MD, then bring the drape in (Pop Princess warmers)

The user, after the MD warmers passed in game ("They look absoltuely perfect. Don't change a thing."): "definitely
update your handbook to call out how to do similar structures in the future." Use this for any knit or jersey tube
gathered on a limb, held at one end (a band, a cuff) and stopped at the other (a shoe, the wrist, the elbow). Hand-built
rolls were approved before, but MD's folds read as cloth: uneven, stacked, each different. Evidence: the entry below
(the trial, the gates and the numbers); `docs/validation.md`, "Pop Princess Marvelous Designer warmers 1.0.0.8".
1. **Fit the things under it first.** The tube drapes over the limb as worn (skin piece, sock, shoe), so finish
   those and their weights before draping; a later change to them means a new drape.
2. **Drape** with `tools/md_tube_drape.py` (MD open with the md-mcp listener): `avatar` exports one side of the worn
   limb from the workbench, `tube` builds a straight tube round it, cut down the back, in three stacked pieces
   (a frozen top band as the elastic, TOP, LOW), and `drape` sews it, settles it, then lengthens LOW by
   `SetHeightShrinkagePercentage` above 100% so it must fold, writing an OBJ per factor. Starting values (the
   warmers' pick): low-gauge knit, width 85%, particles 8 mm, collision thickness 15 mm, factor 280. The collision
   thickness controls how chunky it is: 2.5 mm gives a thin scrunch in the bottom few cm; 10-15 stacks fat rolls.
   The length factor controls how much it bunches; step up to it (100 → 160 → 220 → 280): the folds depend on the
   path, and a straight jump to 280 gave other folds. Show the user a sheet of factors × thicknesses, textured, and
   let them pick (two rounds here); keep the picked OBJ, since a rerun is a new drape.
3. **Bring it in** with an item script modelled on `tools/pop_princess_md_warmer.py`:
   - UVs from the pattern: MD's UV box of each piece onto its pattern mm (u round, v along), the pieces stacked as
     one island, the circumference a whole number of the knit's repeat so it meets itself at the back seam; snap
     UVs to a 1/2^20 grid (LSLib merges corners that pack equal and breaks the GR2).
   - Weld at MD's seams, smooth (0.5 × 3), thickness with Solidify (10 mm here); tag the inner shell and the rims
     with material slots and fix their UVs (mirror the shell's u; step the rims' outer corners in).
   - Mirror for the other side, then clear both sides off what's under it (2.5 mm), lift it over small hardware by
     the hardware's own height, then step crossing faces apart till none cross at rest.
   - Weights: what it sits on (the limb piece's weights; rigid with the shoe where the shoe is rigid).
4. **Maps**: a straight tile of the knit (`tools/pop_princess_md_warmer_maps.py`: phase-aligned ribs averaged,
   rows levelled, mirror-tiled up), unused space at alpha 0 for the alpha-tested shader.
5. **Check**: the export gates, the pose check against the version it replaces (expect more self-crossings in
   motion and contact with the other limb where it's bulkier; neither showed in game here), distance versions,
   and the triangle cost (the warmer pair 35,640, the shoes item 76,584 → 89,824).
- 2026-12-03, a pair that isn't a mirror copy: the user liked the warmers but didn't want them copied. Drape the
  other side again by another lengthening path, then mirror only that drape (`pop_princess_md_warmer.py
  --drape-right=`; the left drape and its weights stay byte for byte). Each drape takes about 20 s. Four paths to 280:
  100 → 130 → 200 → 280 (r15, picked) kept the stacked rolls with the big roll moved; 190 → 280 bunched lower and
  flared; straight to 280 and 120 → 180 → 240 → 280 crossed themselves too much for the step-apart pass (30 rounds) and
  were dropped. r15 vs the old mirror: the top 17 cm the same (band and upper hold it), the folds up to 25 mm off the
  old surface, the outline up to 9 mm fuller; same triangles, same pose crossings. Render the candidates beside the
  installed pair from the front, back and side before picking: one looked "different" from the back only
  (`projects/pop-princess/review/warmer-right-drape-candidates.png`). 1.0.0.19 installed, not yet seen in game.
- Status: folded into the skill's new references/marvelous-designer.md (§§2-6), references/modelling.md ("Draped from a pattern", "Scrunched rolls"), SKILL.md (Lessons, References) and docs/drape-tools.md (2026-12-03). Both drapes passed in game (1.0.0.8, 1.0.0.19).

### 2026-12-03 · Cloth · Bunching a tube in Marvelous Designer: place it by import, lengthen the lower piece past 100% (Pop Princess warmer trial)
The user asked whether MD would bunch the leg warmers better. Method that worked: a straight tube wrapped round the
leg in Blender (three pieces, cut down the back: a 20 mm top band, an upper and a lower piece) imported with
`ImportObjectType = 2` (it returns False but makes the patterns; type 1 makes an unsimulated "Mesh" the cloth then
collides with, and a leg-only avatar has no arrangement points); the back seams and the two cross seams sewn
(`AddSeamlinePairGroup(p,0,p,2,True,False)`; bottom edge line 3 to the next piece's top edge line 1); the band
frozen as the elastic grip; then `SetHeightShrinkagePercentage(lower, 160 → 220 → 280)`, 250 frames each, so the
lower piece grows between the band and the shoe and must fold. MD's defaults to change: particle distance 20 mm
(the leg shows through and no small fold forms; 5-8 mm), the GPU solver ("stopped due to an error": use
`SetSimulationQuality(0, 0)`, CPU, about 2-7 s a step). Result: the low-gauge knit narrowed to 85% grips the calf and
gathers into uneven, believable folds, but only in the bottom 8-10 cm, thin; it reads as a scrunched sock, not the
chunky stacked rolls of the approved warmer. The rib preset behaved like jersey and slumped.
- Evidence: projects/pop-princess/review/md-warmer-trial-v1.png (welded, smoothed, 6 mm solidify for the render
  only); scratch scripts not kept (scratchpad mdwarm/).
- Thickness is what stacks the rolls: `SetAddlThicknessCollision` 10-15 mm (from 2.5) with the lower piece at
  2.8-3.4x gave chunky stacked rolls over the lower half, close to the approved warmer's (the user: "the MD examples
  look pretty good"). Texturing a drape: MD's OBJ UVs run u round a piece and v along it (corr(v, height) = 1.0) at
  unequal scales (about 0.0135/mm across, 0.044/mm along), so map each piece's UV box onto its pattern mm (x the
  pattern width times its width shrinkage, y the height times its height shrinkage), never guess the axes from the
  box's aspect. The warmer's own maps are 5,167 px/m, rib period 48.5 px (9.4 mm). Evidence:
  projects/pop-princess/review/md-warmer-trial-textured-v1.png.
- Into the game (the user picked C, "C looks perfect"; 1.0.0.8): tools/pop_princess_md_warmer.py (drape to the
  item: welded, smoothed, 10 mm Solidify, mirrored, cleared off the leg) and tools/pop_princess_md_warmer_maps.py (rib
  tile). Five gates caught things a render never shows:
  - **Solidify's inner shell is UV-folded**: it copies the outside's UVs onto reversed faces (17,610 folded, the
    exporter's gate). Tag it with `material_offset` (needs material slots to exist, or every index clamps to 0) and
    mirror its u across the island. The rims get no UV area (210 faces): step each rim's *outer* corners into the
    island by the thickness (stepping the inner ones folded all 420).
  - **Stacked rolls cross at rest** after smoothing and thickness (8 pairs): step each crossing triangle's corners
    back against their own normal, 0.3 mm a round, till none cross (11 rounds here).
  - **Mirror before clearing**: cleared on her left leg only, the mirrored right warmer crossed its sole and upper by
    5.4 mm (the shoes aren't exact mirrors). A small buckle's corners reach between vertices: a margin off its faces
    did nothing (6 mm, still 24 pairs); lifting the warmer over its footprint to its own height + 2.5 mm cleared it.
  - **LSLib merges vertices equal in its packed format and leaves the indices unmapped**: the GR2 read-back failed
    ("Accessor[21] ... Value[106916] is out of bounds 18866"). Two corners at an MD seam had u one float step apart
    (6e-8); Blender's exporter kept them, LSLib merged them (18,868 → 18,866, its exact count). Snap UVs to a
    1/2^20 grid. A check: unique rows of position + half-float UV + int16 normal/tangent + byte weights = LSLib's count.
  - **Alpha-tested maps need see-through texels**: filling a new map's unused space solid failed the builder's gate;
    leave it at alpha 0.
  - Rib tile: averaging 33 ribs across the rolled warmer's curved island blurred the rib away; align each row by its
    rib phase (FFT harmonic over a 6-rib window), average those, level each row, mirror-tile every 256 rows with the
    normal's Y negated in the mirrored rows.
  - Cost: close-up 89,824 triangles for the shoes item (was 76,584 with the rolled warmer; the warmer pair 35,640),
    distance versions 25,358 / 16,783 / 12,176 (were 18,019 / 11,588 / 8,910). Pose check against the rolled warmer:
    body crossings about the same (run 479 vs 528 pairs), self-crossings in about as many frames once the rest
    crossings were cleared (run 1 frame, sneak 9 vs 7, walk 2 vs 0) but more pairs (run 611 vs 142), and in one
    run frame and three sneak frames the bulkier left warmer brushes the right shoe as the feet pass (up to 5.4 mm).
    Passed in game 2026-12-03 (1.0.0.8): "They look absoltuely perfect. Don't change a thing." So MD is worth
    reaching for when a garment's look is its folds; the offline crossings above didn't show.
- Status: folded into the skill's new references/marvelous-designer.md (§§3, 5-7), references/failure-modes.md (Divine and the builder: LSLib's merge, Solidify's folded UVs) and docs/drape-tools.md (the MD API calls and settings) (2026-12-03)

### 2026-12-03 · Modelling · Refitting a finished garment onto another shoe: re-measure the leg, push radially, blur once (Pop Princess warmers on the Sock Hop Mary Janes)

The user swapped the high-tops for the Sock Hop Mary Janes under the same warmers. Put together as they
were, the heeled leg skin, sock and heel crossed the warmer in all 238 poses checked (it was fitted to the flat leg). The
generator (tools/create_pop_princess_warmers.py --shoe=maryjane) kept the design and re-measured its leg table on the new
leg by rays (instep 35-59 mm further forward at 10-14 cm, calf within 4 mm above 36 cm). Pushing each point off the
nearest shoe face tented single points at the buckle's corners into V-shaped nicks (9.8 mm at one point). Blurring that
push with each point's own push as a floor, six times, compounded to 27 mm and 12 self-crossings. What worked: push
radially from the tube's axis to the shoe's outermost surface (a ray from outside), blur the displacement six times, push
once more: 0 self-crossings, 8.4 mm at most. Evidence: projects/pop-princess/review/stage3-warmers-maryjanes-v1.png,
stage3-warmers-maryjanes.json.
- Status: folded into the skill's references/modelling.md ("Scrunched rolls": refit onto a changed under-layer by pushing out from the axis) (2026-12-03)

### 2026-12-03 · Release · Icon haze can be solid streaks: keep the subject's connected shape (Pop Princess icons)

Of three icons from the image API (background=transparent, $0.18 in all), the shoes came back with two grey
vertical streaks at the canvas edges above alpha 16, so tools/fit_icons.py kept them and framed the canvas. Fix: grow the
subject from a seed in its middle through alpha >= 16 (PIL MaxFilter, then darker with the mask, until stable), drop the
rest, then fit (59,149 px dropped). Worth folding into fit_icons.py as an option. A user's own full-colour artwork can go in
as a second picture for the bag; the model kept its tiara, die, roses and bow and blurred the lettering, as asked.
Evidence: projects/pop-princess/review/icons-v1.png; reference/game/pop-princess/refpack/prompts/icon-*.txt.
- Status: folded into the skill's references/release.md §1 and references/failure-modes.md (Icons) (2026-12-03). The fit_icons.py option is offered as code work, not done.

### 2026-12-03 · Textures · Text and logos on a garment: project from the front, mind which way x runs (Pop Princess tee print)

A chest print ("CHA 20", the user's wording) drawn as a mask in millimetres (tools/pop_princess_tee_print.py:
Inter Black from Blender's fonts, OFL, swelled and rounded into bubble letters) and laid on by front projection in
tools/texture_pop_princess_clothes.py --print=<A|B|C>. ~~The body faces +y, so her left (+x) is the viewer's left: map the
art's column from x1 - x.~~ WRONG, corrected 2026-12-03: 1.0.0.2 read correctly in the Blender render and came out mirrored
in game. The rule was already in references/painted-textures.md §3: the picture's right goes on the workbench's +X, and
the workbench renders mirror-handed against the game. So map the column from x - x0, and expect the review render to
read backwards; flip the render before judging or showing it. Measure where the cloth is flat before placing:
the crop tee bridges the bust (y 158-166 mm from x -80 to +80); the first placement, low on that band, read as sitting on
the bust; 1394-1430 mm reads as a chest print. Put the letters on another garment's dye channel (the skirt's white) so a
player can recolour them. Evidence: projects/pop-princess/review/tee-print-cha20-v1.png.
- Status: folded into the skill's references/painted-textures.md §3 (prints follow the art rule, place where the cloth is flat, lettering on another channel) (2026-12-03). The x rule was already there.

### 2026-12-04 · Tooling · LSF files differ byte for byte between builds of the same content: compare them as LSX (Outfit Pack rename)

Renaming the pack (1.0.0.22) changed its source hash, so every root template and content bank was converted again. The
Toolkit sync then listed 114 of them as "changed" and the Publish Local audit failed on them, although nothing in them
had changed. Converted to LSX, all 114 matched the audited 1.0.0.21 exactly. Only the string table's layout in the
binary differed (`MapKey`, `Name` sat in other hash buckets), which points to LSLib laying strings out differently on
each run [my reading]. So a sync or audit that flags many `.lsf` files after a rebuild needs an LSX comparison before
anyone worries: convert both sides with `divine -a convert-resource -o lsx` and diff. Only a rebuild that skips
conversion (unchanged source hash) gives byte-identical LSF. Evidence: this rename's audit run in
`reference/game/workbench/build-audit/outfit-pack` and the Toolkit backup `projects/outfit-pack/toolkit-backup/20261204-083918`.
- Status: folded into the skill's references/failure-modes.md (Toolkit row: sync lists every LSF as changed, compare as LSX) (2026-12-06). Still open there as a tool idea: the audit tool could compare .lsf as LSX itself

### 2026-12-04 · Release · A new mod.io page can be finished entirely through the API, but setting the live file changes its status (Outfit Pack 6572657)

After the Toolkit's Publish the page has a name, summary and logo (from `meta.lsx` and the packed logo) and nothing
else. The API then wrote the description, all eleven tags and the file's changelog; the user's only page steps left
are going public. Setting the file `active` (the live file) moved the mod from `status` 0 to 1 while it stayed hidden
(`visible 0`), the "live but private" state, so ask first when the user wants the page kept as a pure draft.
Evidence: `docs/validation.md`, "djgLXXII's Outfit Pack on mod.io, 1.0.0.26".
- Status: folded into the bg3-mod-publish skill's `references/modio.md` ("A new page finished by the API") (2026-12-04)

### 2026-12-04 · Release · The Outfit Pack's size: 4K textures are 94% of it, and mod.io's plain upload stops at 500 MB

Pack 1.0.0.26: 407 MB pak, 375 MB uploaded zip; unpacked 1,128 MB, of which textures 1,062 MB (28 colour maps at
4096 x 4096, 22.4 MB each, and as many other maps at 11.2 MB), meshes 56 MB. Each outfit adds 25-100 MB, two-body
outfits the most. mod.io's add-modfile endpoint takes up to 500 MB (docs.mod.io/restapi/docs/add-modfile; larger goes
through multipart); whether the Toolkit uses multipart is unknown, so a pack upload past ~450 MB is a risk. Options
told to the user: 2K textures (about a quarter of the texture data, my estimate ~110 MB pack, needs an in-game look)
before a "Vol. 2". The user: "Not now" (2026-12-04). Revisit when the next outfit joins the pack.
- Status: folded into docs/windows-workflow.md (the max_texture paragraph: why, and the 500 MB limit) (2026-12-06); answered by the 2K pack file (max_texture 2048, 1.0.0.27 on)

### 2026-12-04 · Tooling · Downsizing a texture is free when it has mips: drop the top level (Outfit Pack 2K)

A DDS with a full mip chain already holds every smaller size, so a 4096 texture becomes a 2048 one by cutting the
first level's bytes and rewriting width, height, mip count and linear size in the header; no decode, no second
compression pass, the same 2K pixels the game shows from a distance. `bg3outfits/dds.py` `cap_texture` handles
DXT1/DXT5 and DX10 BC formats and refuses uncompressed, cube or mipless files. The pack's 4K maps were 94% of it:
407 MB -> 171 MB (`docs/validation.md`, "Outfit Pack 1.0.0.27"). PIL can't read DXGI 78 (BC3 sRGB): relabel a copy's
header as DXT5 to view it. Most of the outfits made since Derethee ship 4K maps even on boots and wraps; whether 2K
shows in game is still to be judged.
Publish Local 1.0.0.23 then matched byte for byte: the Toolkit packs the files the sync copied, so only our build-to-build comparison sees the churn. Status: open (the audit tool could compare `.lsf` as LSX itself).
- Status: folded into docs/windows-workflow.md (Outfit Pack, max_texture paragraph: mip-level cut, cap_texture formats, DXGI 78 viewing trick) (2026-12-06)

### 2026-12-03 · Release · A wide banner from a 3:2 cover painting: outpaint the side, then put the original back (Outfit Pack Nexus header)

A 1300×372 banner can't hold a 3:2 painting's full-length figures, and the title needs a calm side. Scale the cover's
subject to the band's height, place it on one side of a 1536×1024 canvas, leave the rest transparent and send the
canvas as both image and mask to the masked edit (`tools/refpack_call.py --mask`). The model repaints everything
loosely, so paste the original pixels back over its copy. Blend on a plain solid feature (a stone pillar), not on
the original's own edge detail: a 70 px feather there left a ghost lamp post and a doubled barrel. Then letter it with
`compose_pack_cover.py`; `--title_width` keeps the title off the subject. The user liked it ("I like the new banner").
- Evidence: `projects/outfit-pack/publishing/modio-listing.md` (Images), prompt `refpack/prompts/banner-shop.txt`.
- Status: folded into the bg3-mod-publish skill's references/nexus.md ("A banner from a 3:2 cover painting") (2026-12-03)

### 2026-12-03 · Textures · Painted sneaker lacing: a marched surface grid, rows at a constant arc, old eyelets paired by row (Pop Princess high-tops, v2)

The user asked for lacing closer to the source, painted, and a canvas upper. Modelled eyestays, eyelets
and laces came off (tools/pop_princess_shoes_paint_lacing.py, weights and UVs kept); tools/texture_pop_princess_shoes.py
paints them. What worked: (s, u) coordinates from the nearest point of a grid marched across the upper from stations 2 mm
apart; nearest-point-on-centreline fanned out where the throat bends into the shaft. Eyelet rows kept a constant arc
from the centreline (33.6 mm), set where the front view was measured (31 mm across). A fixed x can't be reached where the
shaft narrows. Pair the old eyelets by row (split by x) and not by height: the rows aren't level, and pairing by z
zigzagged the centreline. Canvas: a plain weave 0.8 mm a thread needs the 4096 atlas (texlib's 4 texels a thread). Evidence:
projects/pop-princess/review/stage6-shoes-v2.png, stage6-shoes-texture-report.json "lacing".
1.0.0.1 passed in game ("The shoes look fine"). The rule for the skills, from the user: "going forward ... just paint
things like this rather than trying to construct laces and eye holes, etc. ... they are so small a player is not going to
notice they're painted on." So paint laces, eyelets, eyestays and small rivets from the start; model only hardware that is
detachable and big enough to read at play distance. This narrows the 2026-11-29 eyelet rule that the 2026-12-01 fold
softened (SKILL.md lessons, garment-details.md §2).
- Status: folded into the skill's references/footwear.md §3 (paint laces and eyelets from the start; how the paint sits) (2026-12-03). The user's rule was already in SKILL.md, Lessons.

### 2026-12-02 · Textures · Folds read off pack views need no warping, but leave out views painted on another body (Pop Princess tee, stage 6)
The Y2K tee's relief method (`tools/relief_y2k_tee.py`: fit the light to the model's normals, integrate what's left)
works on pack views straight away: they were painted over orthographic renders of the workbench body, and the garment was
built to them, so each texel goes to its pixel by the render's own scale (no landmarks, no thin-plate spline). On the
front and back the model's outline fell within about 1 cm of the painted tee, which is close enough for soft folds. Three things
needed care:
- The side views had been painted on a body without arms. They showed a capped armhole instead of the sleeve, sat 1-2 cm
  off the model, and gave only the painter's mottle. Leave out a view painted on a body other than the workbench's.
- The views paint the nipples through the jersey. Fade the relief out within 14-30 mm of the body's bust points.
- A view's coverage edges are abrupt, from an arm in front or a depth test. Blur any weight taken from them in texel
  space before it scales a layer. The invented crinkle, scaled by (1 − seen), drew 15,581 height steps; blurring that
  weight over 2.5 mm left 0.
- Evidence: `tools/relief_pop_princess_top.py`, `tools/texture_pop_princess_clothes.py`; folds ±0.32 mm (p1/p99),
  64.5% of the shell seen; `projects/pop-princess/review/stage6-clothes-texture-report.json`
- Status: folded into the skill's references/folds.md §5 (views painted on our own body) (2026-12-03)

### 2026-12-02 · Textures · A painted rib knit read along the warmer's grid: whole ribs in the tile, a rib count it divides, a rounded rib for the relief (Pop Princess warmers, stage 6)
The user allowed painted textures for the warmers "to look closer to the source". One swatch (ribs vertical, 12 cm frame,
$0.06) measured by FFT: 14.80 ribs and 72 stitch rows across 1024 px, lean under 1 px top to bottom. Read in world
space it would not follow the folds, so it is read along the warmer's own grid (column round, arc length down, both
continued round the turned edges). Three things made it seamless and clean:
- **Whole ribs and rows in the tile.** The swatch is resampled to hold exactly 13 ribs and 66 rows, and blends near each
  end toward the picture one span further in, which is in phase (`wrap_resample`). Harlequin's cross-fade shortens the
  tile and breaks the count.
- **A rib count round the leg that the tile divides** (52 = 4 x 13 at the 427 mm calf: 8.2 mm ribs), so the tile closes
  on itself round the tube. The UV seam's column then doesn't matter; the seam-column finder found no cut edges, and
  nothing shows at the back.
- **Relief from a rounded rib, not the painted section.** The swatch's rib is a flat top with a groove 1.3 mm wide and
  2.8 SD deep, about one texel at 2.6 texels a mm: 6,025 step texels. A cosine rib with a softer groove (sigma 0.09 of
  the pitch) at the swatch's own groove phase, and a stitch layer with the rib's section taken out (else it carried the
  groove again), prefiltered 5 px: 205. The painted groove stays in the tone.
Also: laces lying on the shoe took AO at full strength to mean tone 0.69 (grey on a white lace); half strength, as the eyelets.
- Evidence: `tools/texture_pop_princess_shoes.py`; `projects/pop-princess/review/stage6-shoes-texture-report.json`
  ("knit"), sheet `projects/pop-princess/review/stage6-shoes-v1.png`; not yet seen in game
- Status: folded into the skill's references/texturing.md §2 ("A pattern round a ring closes on its seam": a painted swatch, a rounded rib) (2026-12-03)

### 2026-12-02 · Toolkit and release · Publishing to mod.io and Nexus through their APIs: what exists, what doesn't (skill bg3-mod-publish)
The user asked for releases without clicking through the sites. Keys now live in `~/.config/bg3-data-mcp/` (`modio.env`, `nexus.env`),
the places the bg3-data MCP already reads. [measured, 2026-12-02] mod.io: both keys work; `GET /me` with the token returns the user;
24 mods list by owner id. Nexus: v3 has `GET /team-mods` ("List my team mods", Experimental), which lists the account's 4 mods; the
v1 and v3 guesses (`/users/me`, `/mods?mine=true`) all 404. [doc] Nexus v3 has no create-mod route; a new page is made in the
browser ("Create your draft mod page": name, short description, game, category), which the Browser MCP walked read-only. mod.io takes
files, creation included, only from the Toolkit, so the API there edits text, tags, dependencies and the logo. Untested: any write
on either site. Evidence: `.claude/skills/bg3-mod-publish/` (`scripts/publish_status.py`, `registry.json`, `references/`).
- Status: folded into .claude/skills/bg3-mod-publish/SKILL.md (route table, "Tested and not tested"), references/nexus.md ("What helps a page be found", "Traps") and references/browser-fallback.md ("Tested 2026-12-03: the Outfit Pack draft") (2026-12-03)

### 2026-12-02 · UV · Under a baggy warmer nothing stays hidden: test what a camera sees in the game's loops (Pop Princess shoes, stage 5)
The Aerobics footwear laid the canvas under its warmers and the warmers' turned-in linings at 0.3 density, found by a
ray along each face's normal meeting the warmer. On the Pop Princess warmers [measured, 2026-12-02: rays from each face
toward cameras level with the feet to 45° above, 18 azimuths; every piece and the body (feet and shins masked) deformed
by their weights in the game's walk, run, sprint, sneak and sneak-walk, 8 frames each]: the normal test called 30 cm²
hidden that a level camera sees under the flared hem at rest; of the canvas no camera sees at rest (181 cm²), up to
100 cm² shows in the sprint and 122 in some frame (the warmer follows the shin, the shoe the foot); the cuff's
inside shows from above at rest (123 of 127 cm²) and the hem's inside from level (31 of 89); the sole wall's inside
showed near its lip (27 cm²); the insole nowhere. So only the insole stays low; all the rest went to full density,
which cost 15% of the texels per metre (3,015 to 2,563 at 2048; the pack's fill fell from 70% to 57% too). Tip: test
"hidden" with camera rays in the game's loops, not along the normal at rest, and include the body parts the item
leaves drawn (masking the knees as well inflated the cuff count). Evidence: `tools/uv_pop_princess_shoes.py` (module
note), `projects/pop-princess/review/stage5-shoes-uv.json`.
- Status: folded into the skill's references/uv-layout.md (Method step 5, camera rays in the game's loops) (2026-12-03)

### 2026-12-02 · Skinning · A cuff up to the knee meets the thigh in every bend; baggy folds meet each other in the sneak (Pop Princess warmers, stage 4)
The Aerobics footwear weights (`sl.FootwearWeights`, Knee 1.0 over the calf) on warmers whose top is 52 cm, the knee
head 56.3: the back of the thigh enters the cuff in 56 of 157 poses, against 5 of 68 on the Aerobics cuff at 39.5 cm
(sprint only, 7 mm). Measured against the bare body in the same frames: in crouch, kneel and sprint the calf's own skin
goes 29-38 mm into the thigh and the warmer goes to the same depth (the body's fold); in walk (knee 57°), run (88-98°)
and sit the bare calf barely meets the thigh, but the warmer goes 8-28 mm in. That share is the cuff's back hanging
straight from the calf, 17-25 mm off the skin at the top, bridging the hollow behind the knee. Rendered with game
normals it reads as the thigh pressing on the cuff; the body's own faceted crease is the larger mark there. In the
sneak the two warmers' folds (141-166 mm across) cross each other in 42 of 89 frames while the bare legs below the
knee never touch: bulk, not weights; it reads as two baggy warmers pressed together. The shoe's own sneak crossings
equal the Aerobics shoes' (upper x sole 5.7 mm against 6.0), which passed in game. The item masks feet and shins
only, so the knee region (15, z 0.364-0.542) stays drawn under the cuff; a dark notch at the knee in the sneak is on
the bare body (rendered with the warmer hidden). Tip: compare a tall cuff with the bare calf's own depth into the
thigh (`find_nearest` from the thigh's triangles), not with zero. Evidence:
`projects/pop-princess/review/stage4-shoes-poses.json`, `stage4-shoes-poses-sheet.png`. The user, shown the sheets
with the cuff and the sneak named: "yes move on to the UVs" (weights saved as they are).
- Status: folded into the skill's references/skinning.md ("What the counts don't tell": compare a tall cuff with the bare calf's own depth) (2026-12-03). The warmers passed in game since.

### 2026-12-02 · Modelling · A slouched warmer's front rests on the laces; tucked under its folds it reads as a shelf (Pop Princess warmers)

The user, on the warmers' second build: "pay attention to the front, the warmers need to naturally lie on the shoe
and not look like a shelf". Measured from the hem's centre straight ahead: the folds stood 73-79 mm out, the shin 23,
and v1's hem was tucked back to 59 mm at 13.5 cm, over the shoe's collar: an overhang with nothing under it. The
laces slope forward and reach the folds' line (73 mm) at 11.5 cm, where the painted side view puts the hem. Now the
front hem sits there, and the hem is never more than the knit's thickness + 2 mm + a slack off what is under it
(4 mm in front, 20 behind), so the band rests on the laces and curls in round the sides; behind, it flares over
the heel as measured. Two traps: a ray at the hem's own height misses the sloping laces (take the outermost surface
from 4 mm under to 14 mm over, as the Aerobics warmers' shoe envelope), and a low-pass of the hem's radius dips
under a narrow lace bump (smooth max(radius, needed) a few times). Before those, the push off the shoe made 28
crossings at the front hem. A hem curled under tighter than the knit is thick (exponent 0.5 on a 5 mm knit) crossed
its own lining; 0.8 did not. The folds now use the Aerobics shape and point count: 22,400 triangles the pair, against
57,856. Evidence: `projects/pop-princess/review/warmers-v1-v2-compare.png`, `stage3-warmers.json`. The user kept
this version: "yes let's keep this one and move on".
- Status: folded into the skill's references/modelling.md ("Scrunched rolls": a slouched hem rests on what is under it) (2026-12-03)

### 2026-12-02 · Modelling · Slouched knit rolls are an object, not a cloth drop (Pop Princess warmers)
`tools/drop_pop_princess_warmers.py` with the Y2K jeans' settings (mass 0.3, gravity 4, tension 40), a tube 140 x 165
mm in rest section below the calf (about twice the shin's girth), bending 22 or 45, 11 or 15 cm too long: all four
crumpled into 1-2 cm wrinkles clinging to the shin, and the stiff hem curled out into a flat flange. At z 0.16-0.30
they were 90-118 mm across and 106-132 deep, against 143-166 and 168-187 painted; ring edges compressed to 0.53 of
rest. The jeans' rolls formed in a wide tube resting on the shoe; a slouched knit's rolls are a thick tube buckling
under its own length (rings about 7 cm apart on a 5 cm radius imply a wall about 8 mm thick). A second round (a
straight calf-sized tube, bending 150-600, self-collision 6 mm, six runs at once on the 6-core CPU) was still moving
18-46 mm a frame after 20 minutes; six Blenders at once ran slower in total than four (0.8 frames/s against 1.2).
The user stopped it: "I thought you could make this object that looks like crumpled leg warmer material and be done."
Built as the object instead (`tools/pop_princess_warmer_tube.py`, `tools/create_pop_princess_warmers.py`): the
smooth band, then four rolls, each a bulge (sqrt-like profile, crest below the middle so it sags) between creases
whose heights wander round the leg (three harmonics, up to 13 mm) and whose depth fades where two rolls run into
each other; rows laid by arc length along each half-roll, so the creases stay crisp and the surface, one height per
column, can't cross itself. One run takes 7.5 s; within about 12 mm of the painted widths and depths at most heights
[`projects/pop-princess/review/stage3-warmers.json`]. The drop script was removed. Three rounds of the object the
same day: four rolls 6 cm apart, round-crested ((1-t²)^0.55), read as stacked inflatable rings; five folds about 4 cm
apart (the painted front view's spacing), creases wandering up to 15 mm and fading over part of the leg, crests a
plain curve (exponent 0.7-1.0), read as knit. Under them a bottom band that bulges and curls in to a hem narrower
than the folds (126 across, not the 137 at the sole: that made a pipe); tucked onto the laces in front only (tucked
all round, it made a cone onto the shoe); edges turned 5 mm thick (2.5 read as a sheet). The skill already had the
cure for v1's tyres (modelling.md, "Scrunched rolls", from the Aerobics warmers: crest a third up, exponents 0.5 under
and 1.0 over, 23,040 triangles the pair, passed in game on its first build); I read it only when the user asked how
those were built. Before building a kind of piece made here before, read its outfit's script and the skill's entry
for it.
- Status: folded into the skill's references/marvelous-designer.md §1 (Blender's cloth doesn't bunch a knit tube; MD does) and references/modelling.md ("Scrunched rolls": read the earlier script first) (2026-12-03). The title's rule was overtaken: the MD drape replaced the object and passed in game (1.0.0.8).

### 2026-12-02 · Modelling · A slim vulcanised high-top on shoelib: measure the profile with rays, clamp the toe cap under the toe (Pop Princess shoes)
`tools/create_pop_princess_hightops.py`. Three things the first runs showed:
- A side profile read as the highest vertex within ±1.5 mm of a station dipped 9 mm at one station: the upper's rings
  are 5 mm apart, so the window caught only the sole. Cast rays down across the shoe (±30 mm about its centre line)
  instead; then the built top was within 1.4 mm of the painted one at 8 stations (15-108 mm from the tip)
  [`projects/pop-princess/review/stage3-hightops.json`].
- A foxing tape that laps up the upper by less than about 2.5 mm folds the sole's profile on itself (its points
  reverse in height): 2,501 crossings at the heel with a 1.2 mm lap, 0 at 2.5 mm, the sole line lowered 2.5 mm so the
  tape's top stays at the painted 35 mm.
- A toe cap drawn to a height (48 mm) above the toe's own top near the tip leaves the outline ray nothing to hit, and
  the tape's inner face lands inside the upper: 356 crossings. Clamp the cap 2.5 mm under the upper's height 8 mm in
  from the outline. The groove and step heights take the underside where the wall stands, not under the station:
  at the rising heel and toe they folded by up to 2.5 mm.
The Aerobics and Y2K shoes ran the foot box 11-14 cm tall behind the instep. Lowered to 7 cm here, the clay barely
changed: on this body the ankle tube (leg + 5 mm) is what a 14 cm collar looks like, and the warmer hides it.
- Status: folded into the skill's references/footwear.md §1 (a sneaker reads by how slim it is) and §3 (a slim high-top on shoelib) (2026-12-03)

### 2026-12-02 · Modelling · A pleated skirt's waistband: one column per angle above the seam, the pleats' walls end in triangles there (Pop Princess skirt)
The skirt test ran the knife pleats to the top edge at 2 mm deep, so their walls drew lines through the waistband. The
real skirt (`tools/create_pop_princess_skirt.py`) keeps the test's tables and numbers below the band and builds the band
as a smooth tube: one column per angle (the pleats' roots and faces; a crease shares its angle with the next root), 31 mm
deep [measured on the approved front view], 1 mm proud, eased into the seam over 4 mm [mine]. At the seam the pleats are
flat (depth 0), so each crease and the next root weld into one point and the wall between them starts as a triangle;
they open to 2 mm within 12 mm. The lining is the same smooth tube 3 mm inside for the band and the pleats, so the top
closure is plain quads. 13,056 triangles (test B 12,992), 0 self crossings; the lining meets the skin at the waist as on
the test, hidden under the band and the skin [measured, `projects/pop-princess/review/stage3-skirt.json`].
- Status: folded into the skill's references/modelling.md ("A waistband over pleats is a smooth tube") (2026-12-03)

### 2026-12-02 · Modelling · A deep scoop is a cut through a relaxed crew-neck shell, not a panel's top edge (Pop Princess top)
The Pop Princess crop tee started as the Y2K tee's script with the scoop as the front and back panels' top edge. With a
scoop 86 mm deep the patch's rows are the scoop shifted straight down, so where it climbs they crowd to 0.7 mm apart
across it and the binding folded over them: 1,142 self crossings. Holding the centre lines' heights (modelling.md's rule
for a V) cut that to 114, but laying the top rows square to the seam left creases of 35-90° wherever it handed over to
the relaxed rows. What passed: relax the shell with the tee's crew neck (it relaxes cleanly), then cut the scoop with an
upright elliptic cylinder (the Hello Owlie and Mosh Pit method) and grow the binding from the cut edge. 0 crossings,
bends ≤ 29° (the faint nipple outline), the binding's top edge within 1.2 mm of the approved views all round [measured].
Four details made the cut clean:
- Move grid corners within a third of an edge of the cut onto it before clipping: clipped as they lay, 32 of 123 cells
  along the cut were under 1 mm across and shaded as teeth under the binding; after, 3 (thinnest 0.76 mm).
- Start the binding's raised step half a millimetre up it, on a flat strip: at the seam its downward normal shared the
  cut's uneven cells and shaded as teeth.
- Walk the binding up from the cut pushing out only where too close: re-seating the point on the nearest normal held
  it in the spine's groove (the cloth spans it 8.7 mm off), the centre back 8 mm low.
- Fewer columns on the crew's shoulder (10, not the tee's 24): the cut takes most of it, and 24 fanned into 1.3-2 mm
  slivers beside the armhole, bends to 122°.
Also: heights read off the pack views are above the sole (world z = view - 6.8 mm); v1 took them as world z. A crop
hem set off the body's section at its own height sat 2.4 mm under the breast's overhang; set off the widest section
in the 12 mm above it, the facing clears the skin by 3.3 mm. The approved view showed the knit spanning the cleavage,
so the Sock Hop top's hull push applies (valley 0-3.5 mm, the Y2K tee's way sank 23-28 mm).
- Evidence: `tools/create_pop_princess_top.py` (docstring and comments carry each number);
  `projects/pop-princess/review/top-v1-clay.png`, `top-v2-clay.png`, `top-v3-clay.png`
- Status: folded into the skill's references/modelling.md ("A deep neckline is a cut through a relaxed shell") (2026-12-03)

### 2026-12-02 · Skinning · A skinned short skirt's run faults were the skirt crossing itself; thickness changes how a fold looks
The user's run screenshots of the Pop Princess test skirt circled white slivers at the back centre and a dark notch at
the front hip with the knee up. Rendered in the game's run, both were the skirt crossing itself (the underwear never came
out): the leg-weighted lower front rides up over the held part as the hip flexes about 80 degrees, and the two legs'
pleats cross at the back centre. Longer weight blends and wider shared middles only moved the crossings, and the wider
middles let the back of the thigh through. The HUM_F skeleton has no hip helper bones, so with plain skinning a front that
lifts that far under a held waist folds. The user asked whether "paper thin" was part of it. It is part of how it looks:
one sheet on the two-sided shader shows its own back at a fold. Drawn one-sided with a lining 3 mm inside, a fold shows
cloth and an edge, and the hem reads as cloth. Build the lining as a smooth tube inside the pleats' roots, not as an
offset along the pleated surface's normals: the offset crossed the outside at every pleat wall (189 face pairs at rest).
Close each pleat's fold under its crease with its own face, so the edge bands never pass over a root. Cost: 12,992
triangles in the skirt against 7,168.
- Evidence: `docs/validation.md`, "Pop Princess rough test 1.0.0.5"; `tools/pop_princess_lib.py` (`thicken`);
  `projects/pop-princess/review/skirt-test-5-thin-vs-thick.png`, `fold-variants*.json`
- In game (2026-12-02): the thick one-sided skirt picked over the thin one ("the thicker version looks the best"); no
  clipping on elves and drow; the front-hip crease still shows on humans and half-elves (the human loops swing the hip
  further) and was accepted ("good enough").
- Status: folded into the skill's references/skinning.md ("Short skinned skirts": the skirt crossing itself; one-sided with a lining) (2026-12-03)

### 2026-12-02 · Skinning · A skirt held 2 mm off the skin: cut what lies under it, hide the leg to the hem
**Refuted in game for the leg (1.0.0.3):** the thighs hidden to 4 mm above the hem showed as holes ("you can clearly
see the missing upper legs so that's not going to work"), and hiding gained little (the run 4 mm hidden vs 8 mm not, and
1 mm with the held part on the body's own weights and nothing hidden). Don't hide a leg under a short skirt; the cut
underwear part stands. Pop Princess test 1.0.0.2's held pleated mini was "perfect in shape and how it holds to the body", but the built-in thong's
string showed through behind: it stood 3.4-4.6 mm off the skin and the skirt 2 mm, so it was through at rest, not in
motion [measured]. Anything worn under a skirt that close must sit closer than the skirt, or, where the skirt always
covers it, be cut away (the user: "if they can't be seen then who cares"). For the legs: a skin piece made of the
body's whole faces can't stop at the hem, because a face spans 2-3 cm and one reaching under the hem leaves a hole; take
whole faces to the lowest safe height (z 0.9125 here), then slice the piece's front flat a few mm above the hem with
`bmesh.ops.bisect_plane` (weights and UVs interpolate; 0 vertices lost weight). And a check of "skirt inside the drawn
body" must judge inside against the whole body and only then ask whether that spot is drawn: judged against the drawn
faces alone it read 87 mm at rest, because the faces along a masked region's cut edge face sideways.
- Evidence: `docs/validation.md`, "Pop Princess rough test 1.0.0.3"; `tools/create_pop_princess_test.py` (`build_skin`,
  `--measure`)
- Status: folded into the skill's references/skinning.md ("Short skinned skirts": legs back to the hem, under-layers closer or cut, judging inside against the whole body) (2026-12-03)

### 2026-12-02 · Cloth · A painted bell read as "puffed out" in game; measure the gap to the skin, and the colliders
The Pop Princess views were approved ("absolutely perfect"), and the bell built from their outline was rejected in game:
"too puffed out from the body ... a noticeable gap in the waistband area with the skin". The user's photo of the fit they
meant (a snug low-rise pleated mini) hugs the hips and opens only below them. Measured: the bell stood 0.2-3.5 cm off the
skin at the waistband and about 10 cm off the hips at their widest. A painted skirt's outline is a silhouette, and a
painting puffs a skirt out; before a block-out, measure the outline's stand-off from the skin at the waistband and at
the hips' widest, and read those numbers to the user beside the views. Two more: the body's cloth colliders stand
1.2-2.3 cm outside a close drape below the hip (4.7 cm in front and 8 behind at the waist), so a simulated hem cannot
hug as a photo's skirt does: close means skinned, as the Dragon Officer's short skirt is. And an example the user picks
for one property can be withdrawn after a test ("recommending sock hop dress was probably a mistake"): record the
withdrawal where the example was written down.
- Evidence: `docs/validation.md`, "Pop Princess rough test 1.0.0.1"; `tools/pop_princess_lib.py` (`drape_table`,
  `fit_tables`)
- Status: folded into the skill's references/cloth.md §2 (a painted outline is a silhouette; close means skinned; a withdrawn example) (2026-12-03)

### 2026-12-02 · Cloth · A skirt block-out measured beside a skirt that passed in game
The Pop Princess mini, its painted outline skinned like the Sock Hop skirt, posed in HUM_F's and ELF_F's loops
(`tools/pop_princess_skirt_blockout.py`, `--baseline=1` runs every measure on the shipped Sock Hop proxy too). Raw
numbers mean little alone: every full skirt is crossed 26-41 cm by the sprint's and the crouch's thighs, Sock Hop's
as much as ours, and Sock Hop passed. Beside the baseline they read: the idle and walk hands sink 60/111 mm into ours
against 144/162 into Sock Hop's (so no narrowing at hand height), and the shorter skirt meets the run's thigh less
(0 against 64 mm) [measured]. A thong's bare seat seen from behind at 40 degrees down stays covered in every loop (at most
1%); level, 21% (HUM_F) and 46% (ELF_F) in the sprint's worst frame; from 20 degrees below, 22% standing [measured;
rigid drive shape, the real cloth moves more]. Two traps in reading the outline (`tools/refpack_outline.py`): a white
skirt on white needs the background flood-filled from the corners, and its last 3-4 cm of rows read the legs and the
rolled hem curling under (58 to 36 cm wide), which pinched the block-out's hem onto the thighs until held at the width
above (z 0.88). The game's default human underwear is a high-waisted full brief; the thong bikini is the elves'
(`HUM_F_CLT_Elves_Underwear_A`), the user's example for the built-in briefs.
- Evidence: `projects/pop-princess/review/skirt-blockout.json`, `skirt-blockout-sheet.png`
- Status: folded into the skill's references/cloth.md §9 (read every number beside a skirt that passed; outline traps) (2026-12-03)

### 2026-12-02 · Reference · Side views painted on a body without arms; weld the body's seams before capping
The Mosh Pit trial found the near hand hides the hip in a side view. `tools/refpack_body_views.py --no-arms=1` now drops
every vertex weighted over half to the shoulder, elbow, wrist and fingers (3,925 of the welded body), so the skirt's side
is painted unobstructed. Two traps: capping every open loop filled the body's region seams too and drew dark slivers
down the side, and capping by place found no closed loop at all, because HUM_F's regions are split at their seams [doc].
Welding the copy first (`remove_doubles`, 1e-5) leaves only the neck and the two shoulder openings, and those cap cleanly.
The head is pasted from the earlier side render above z 156.8 (the body ends at 157.3). The model then paints the shoulder
as a capped armhole, not a sleeve: take the sleeves from the front and back views. Pop Princess sides: drift 1-4 mm.
- Evidence: `projects/pop-princess/reference/four-views-sheet.png`; `reference/game/pop-princess/refpack/in/body-left-noarms.png`
- Status: folded into docs/reference-pack-workflow.md ("Side views on a body without arms") and the skill's references/folds.md §5 (leave such views out of folds) (2026-12-03)

### 2026-12-02 · Working with the user · Pop Princess intake: the Aerobics high-tops read as boots; warmers baggier, like the Y2K jeans' hem
Looking back at the Aerobics Instructor footwear (passed in game 2026-11-23), the user was "never quite happy" with it:
the high-tops are a "boxy, boot-like shape" (vamp 9.7 cm tall, collar 18 cm, on a slab sole [doc, handbook
2026-11-23]), and the warmers should be "more baggy". The user's model for the bagginess is the Y2K jeans' stacked hem
("the baggy area of the jeans was very well done"), a cloth drop onto the shoes. So a sneaker is judged by how slim it
reads, not only by its fit, and slouched knit is a cloth drop, not sculpted rolls. Also: a crop top that shows the
underside of the breast is the Y2K tee riding higher, "no nipple".
- Evidence: `projects/pop-princess/reference/pack/objects.md`; `tools/drop_y2k_jeans.py`;
  `projects/aerobics/review/stage3d-warmers.png`
- Status: folded into the skill's references/footwear.md §1 (a sneaker reads by how slim it is) and references/marvelous-designer.md §1 (the bagginess the user meant came from a drape, not a Blender cloth drop) (2026-12-03)

### 2026-12-01 · In game · Harlequin Motley 1.0.0.1: a pendant "glued to the chest", straps that "don't connect"
The user's first look at the Motley in game found two faults, both from choices made to avoid clipping:
- **A pendant weighted to the chest it rests on (0.9) stays put while the choker turns with the head:** "as if glued
  to the chest". A thing that hangs from another moves with what it hangs from: ring, link and pendant now take the
  band's weights at its front. That crossed nothing in sneak, run or sit, so the chest weighting bought nothing.
- **Strap ends stopped 0.3 mm short of the cloth's edge, 3 mm below its rim, read as not attached** ("they don't
  actually connect to the leotard in spots"). In clay from the front it had looked tucked under. Straps now lie 6 mm
  onto the cloth, over the edge and the piping.
- **Why the first sewn-over straps stood out as tabs** (the reason for stopping short): a strap worn along a plane
  section took the plane's normal as its "across", so wherever the plane cut the body at a slant the strap stood on
  edge and needed 13-15 mm of lift. With the skin's own normal as outward (averaged along the path) the lift is
  6.9 mm at most, which is the cloth's edge (4.5 mm off the skin) plus piping and strap.
- Rule: check a join from the side and from below before showing it, and ask of every anti-clipping choice what it
  will look like when the thing next to it moves.
- Evidence: `projects/harlequin/review/stage3c-straps-v2.png`; `tools/create_harlequin_straps.py` (`LAP`, `plane_path`); `tools/skin_harlequin_motley.py` (`front_w`)
- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit"), references/skinning.md ("Rigid items"), references/modelling.md ("Straps on a surface") and references/failure-modes.md (2026-12-01)

### 2026-12-01 · Textures · Dots and stripes by place on the body; a badge patch cut by a depth test (Harlequin Motley)
- **Pattern from the body's section, not from UVs.** A table of distance along the skin's horizontal section from the
  front midline (rays from the torso axis every 0.5 degrees, rows every 2.5 mm) gives each texel its place round the
  body. Pinstripes are lines of equal distance from the front or back midline; polka dots are discs within 5.75 mm
  (3D) of lattice points set on the cloth along the same sections, so they stay round over the bust and carry on
  across UV seams. 40 s a run at 4096 (`tools/texture_harlequin.py`).
- **A badge patch chosen by "y < -0.05" lost the faces where the back curves toward the side,** so the label came out
  cut off at 60% of its width with a jagged end, twice (widening the patch in x changed nothing). Choose a patch's
  faces by which side of the body they are on (y < 0), and check the report's `span_mm` against the label's size
  (62.0 x 28.5 here) before rendering.
- Evidence: `projects/harlequin/review/stage6-motley-textures-v1.png`, `stage6-motley-badge-pendant.png`, `stage6-texture-motley.json`
- Status: folded into the skill's references/texturing.md ("Patterns, lines and panels by place", Pitfalls) (2026-12-01)

### 2026-12-01 · UVs · `uvlib.pack_item` left each piece packed on its own (Harlequin Motley)
On the Harlequin workbench `ul.pack_item` returned without packing the six pieces together: each kept its own unwrap
across the whole square (79,805 overlapping cells, fill 23%). Selecting every UV loop (`select` and `select_edge`) as
well as every face before `bpy.ops.uv.pack_islands` packed them as one (0 overlaps, fill 41%, 13 s). The Mosh Pit
and Hello Owlie runs of the same function packed; what differs here is not known. `tools/uv_harlequin.py` carries
its own `pack_all`; move the UV selection into `uvlib.pack_item` when it is next touched, and gate on
`left_overlap_cells` before looking at a layout.
- Evidence: `projects/harlequin/review/stage5-uv-motley.json`, `tools/uv_harlequin.py` (`pack_all`)
- Status: folded into the skill's references/uv-layout.md (Pitfalls) (2026-12-01); the move into uvlib itself is still to do

### 2026-12-01 · Skinning · A choker rigid on the neck's average goes into the neck's base in the sneak (Harlequin Motley)
The choker's band, rigid on the average of the neck skin under it (Neck 0.55, Chest 0.38, Head 0.07), crossed the
body 3.4-4.5 mm in every sneak frame and 1.5-3.5 mm in the run and sprint. Moving its pendant's weights toward the
chest changed nothing: the count was the band, not the pendant. Following the neck skin per vertex, averaged over
6 mm (the Sock Hop scarf's band), it crosses nothing in sneak, sprint or run. When a number doesn't move after a
fix, the fix was aimed at the wrong part: split the count by part first.
- Evidence: `projects/harlequin/review/stage4-motley-sneak.json` (before), `tools/skin_harlequin_motley.py` (BAND_SIGMA)
- Status: folded into the skill's references/skinning.md ("Rigid items", "What the counts don't tell") and references/accessories.md §10 (2026-12-01)

### 2026-12-01 · Skinning · A rigid ring in the front hip crease sinks 2 cm when she sits (Harlequin Motley)
The garter's ring sat where the source draws it, on the front of the thigh at z 1.033, 18 mm above the hip joint
(1.015). Rigid on the straps' weights there, it and the three strap ends went 17-20 mm into the body in sit and
crouch (the body's own crease: 146-154 self-crossings), and 8-10 mm in the stride when tried at 0.995. At 0.945 the
walk and stride are clean and the sit is 4 mm. Plan rigid hardware on the thigh at least 7 cm below the hip joint, or
tell the user what it costs before modelling it. Also: flat piping 0.15 mm off a shell sank 0.5-1.2 mm into it in
most poses; at 0.4 mm it stayed out in all but the kneel (0.9 mm at the seat cleft).
- Evidence: `projects/harlequin/review/stage4-garter-ring-options.png`, `stage4-motley-poses.json`
- Status: folded into the skill's references/skinning.md ("Rigid items") (2026-12-01)

### 2026-12-01 · Modelling · Straps that end at a cloth edge, and a choker on the heads' necks (Harlequin Motley)
- **A strap sewn over a skin-tight shell's edge stands off the body as a tab.** The shell's edge is 4.5 mm off the skin
  (room for its facing) and its piping 1 mm more, so a 1.2 mm strap climbing onto it stood 6-9 mm proud at each end
  and needed a 3 cm ramp. Ending the strap 0.3 mm short of the edge, below the rim's level, reads as sewn to the
  inside, with no crossings (`Worn.free` in `tools/create_harlequin_straps.py`).
- **A strap flat across its width cuts a curved body** even on a taut path: 290 crossings with the skin until each
  station was lifted to clear the skin at five points across (`Worn.__init__`).
- **Hardware over strap ends: lift it until it cuts nothing** (`settle`): the garter ring over three strap ends
  needed 1.8 mm, the cup rings 0.3.
- **The body mesh stops at the base of the neck** (front 1.518): a choker is fitted to the heads. The Sock Hop
  scarf's neck field (`build-sock-hop-scarf/neck.npz`, the largest of 31 necks) served again. An upright band of one
  radius stood about 12 mm off a smaller head's throat, because the neck leans forward as it rises; a band whose
  inner face is a straight line leaning with the neck sits 1.5 mm off the largest neck at every height.
- **The painted front shrank the choker** (14 mm band, 13 x 18 mm pendant against the source's 18 and 27 x 30): size
  small hardware from the source's own proportions, as the standing rule says.
- Evidence: `projects/harlequin/review/stage3c-straps-v1.png`, `stage3d-choker-v1.png`, `stage3c-straps.json`, `stage3d-choker.json`
- Status: folded into the skill's references/modelling.md ("Straps on a surface") and references/accessories.md §10 (2026-12-01). Its first point (end a strap short of the edge) was overturned in game: see "A strap grows out of the edge piping"

### 2026-12-01 · Modelling · Panel lines and piping drawn in "distance along the cloth, height" (Harlequin Motley)
The Motley's overlaid band and its piping are drawn as straight lines in (a, z): a is the distance from the front
midline along the shell at height z, from horizontal rays cast at the shell from the torso axis. Near the middle a is
the front view's x, so numbers read off the painted front go in directly, and a line can run round toward the side
without the grazing a front projection has there. A piping is `ml.lay_strap` over sections mitred in that 2D frame
(corner scale 1/cos of half the turn); one that ends at another stops short of it, so the pieces never cross.
Reading a clay render's pixel heights by eye misled me by 7 cm; printing the objects' extents settled it.
- Evidence: `tools/create_harlequin_motley_details.py`; `projects/harlequin/review/stage3b-motley-details-v1.png`
- Status: folded into the skill's references/texturing.md ("Patterns, lines and panels by place") and references/blender-recipes.md (Pitfalls) (2026-12-01). The interior pipings it describes are painted since 1.0.0.5

### 2026-12-01 · Modelling · A second skin-tight one-piece from the Aerobics generator in three runs (Harlequin Motley)
`tools/create_harlequin_motley.py` is `create_aerobics_leotard.py` with a new outline only: the fit bodies, the crotch
and crease keys, the relaxation and the turned edges are kept. Three things were needed. (1) With no straps or armhole
the neck line is one open curve from the front midline to the back midline, and the chart has no hole. (2) Keys by
depth fraction (`S`) near the back are not ordered against back-view keys: the outline crossed itself, so the back
and the side are keyed by angle round the torso (`P`: degrees, height). (3) An edge read row by row from the painted
views came out wavy; one line at 106-110 degrees from cup to waist is smooth. The painted side and back views
disagreed on the back's corner (40 against 80 degrees); 60 was used [mine]. First build to clay: 25 s a run.
- Evidence: `projects/harlequin/review/stage3a-motley-shell-v1.png`, `stage3a-motley.json` (0 self-crossings, offset median 4.1 mm)
- Status: folded into the skill's references/modelling.md ("Start from a garment the game already wears": fork the nearest item that passed) (2026-12-01)

### 2026-12-01 · Other bodies · A race that wears another body's mesh may not have its skin: strong tieflings' spine ridge
Mosh Pit 1.0.0.14 on Karlach: "her back is clipping a bit through the vest at the bottom area". Strong tieflings wear
the HUM_FS meshes through DefaultParent but draw their own body, `TIF_FS_NKD_Body_A` (9,429 vertices against 9,359):
HUM_FS with a tail and a ridge up the lower spine, up to 17 mm outside the human back between z 1.30 and 1.45 and
35 mm at the tail's root [measured]; elsewhere on the torso it matches within about 5 mm. The crop top, fitted to
HUM_FS alone and masking no torso skin, sat up to 8.9 mm inside the ridge at its hem (448 vertices).
- Before fitting a body, list every race that wears its mesh and extract each one's own body; measure each piece's gap
  over all of them, not only the body in the workbench. `other-bodies.md` §1 says this for skin pieces; it holds for
  any piece over unmasked skin.
- Fix: `tools/clear_second_body.py` keeps each vertex's own-body gap (4 mm at most) over the second body, the push
  smoothed at 20 mm so the cloth spans the ridge: 4,743 vertices moved, up to 15.4 mm; one vertex still reads inside,
  beside a 1 mm sliver triangle of the tiefling mesh (a ray test puts it outside). It is a step of
  `tools/refit_mosh_pit.py`. On a human of that build the lower back stands a little further off.
- Other pieces over TIF_FS at rest, left alone (not reported in game): the glove 1,522 vertices up to 2.8 mm inside
  (her hand differs), the arm strap 2 and dark strip 5 vertices under 1 mm; the belt, loops, yoke and shorts are crossed
  by the tail, as any trousers are.
- In game, 1.0.0.15: "the shirt looks perfect now". The arm pieces I had left alone did show: "the arm wraps and gloves
  have some clipping in places, as if they are a bit too small". A piece inside a second body at rest is a fault
  to fix before the test, even by under 1 mm: skin-tight pieces have no margin in motion. Don't leave it for the user to find.
- Arm pieces, 1.0.0.16: strap, buckle, strips, bracelets and bangles cleared with sigma 10 mm (up to 5.1 mm, 0 inside).
  The glove needed three changes to the tool: sigma 3 mm (at 20 mm the push mixed neighbouring fingers); the own
  body's gap held as well (a push along the tiefling's normal sank the glove 1 mm into the human hand between
  fingers); and a last pass that sets what is still inside on the second body's surface (claw tips). 0 vertices
  inside after it, but her claw tips still show between the glove's fingertip vertices in a render.
- Evidence: Mosh Pit 1.0.0.16 and Outfit Pack 1.0.0.11, installed 2026-12-01; passed in game on Karlach (`docs/validation.md`, "Mosh Pit Outfit on Body Type 3").
- For the skill: fold the "every race that wears the mesh" check and `clear_second_body.py` into `other-bodies.md` §1 and §4.
- Status: folded into the skill's references/other-bodies.md §1 and §4 (2026-12-01)

### 2026-12-01 · Release · A test build of a member outfit does nothing while the Outfit Pack is enabled after it
Mosh Pit 1.0.0.14 added Body Type 3; in game Karlach still drew the vanilla camp clothes. The build was right (each
template listed the HUM_FS visual, as Derethee's does). The Outfit Pack was enabled and loads after the single mod; it
carries the same root templates (3c2ca817, 5b90f428, 6c026858) with Body Type 1 only, and the later mod's template wins.
Before a member's test build goes in game, read the profile's mod list: if the pack is on, rebuild and install the pack
too (and sync its Toolkit project), or the test shows the pack's old copy. A symptom that looks like "the race map is
wrong" on a body the build added is this first.
- Evidence: `modsettings.lsx` order (Mosh Pit Outfit second, djgLXXII Outfit Pack seventh); the pack's file list; pack
  rebuilt as 1.0.0.9 with the three `HUM_FS_ARM_MoshPit*` GR2s and installed. Not yet confirmed in game.
- Status: folded into docs/windows-workflow.md ("Publish through the Larian Toolkit") and the skill's references/release.md §3 (2026-12-01)

### 2026-12-01 · Other bodies · Carrying an object-first outfit to Body Type 3: one refit, four option changes (Mosh Pit)
The Mosh Pit pieces were built as objects (tubes, wound strips, rings), not laid on the skin, and still carried to
HUM_FS through the body map in 26 s. Four things needed their own rule; each is a general case:
- A ring round a limb can't stay rigid on a thicker limb: the bangles sat 1,307 vertices inside her wrist [measured].
  They follow the wrist as cloth. Hardware keeps its size only where nothing has to pass through it.
- Loose cards between two layers ride both: the fringe carried on the hem alone crossed the pocket bags (48 pairs);
  `--carriers=MP_Fringe:MP_Cutoffs+MP_PocketBags` left 0. As `--rigid` the cards merged into one solid (they lie
  closer than RIGID_GROUP) and went 308 vertices inside the body.
- A strap threaded through its buckle: 226 crossing pairs after the refit, 0 after `tools/seat_rigid_parts.py
  --parts=MP_ArmBuckle --on=MP_ArmStrap --ride=MP_ArmStrap:0.004,0.030`. The tool crashed Blender when `--ride` named
  the `--on` piece (the object was appended twice); fixed.
- The crotch slivers folded the shorts (20 pairs): `--untangle=MP_Cutoffs`, as on the gnome.
The two wound arm strips touch at 36 triangle pairs (31 on Body Type 1, by design); the export's joint count is per body.
- Evidence: `tools/refit_mosh_pit.py`; `projects/mosh-pit/review/refit-fs.json`; sheets in
  `projects/mosh-pit/review/body-type-3/`. Skinned with `skin_mosh_pit.py -- --body=HUM_FS` (pose crossings at or
  under Body Type 1's except the belt in the sit pose, `stage4-weights-hum_fs.json`), exported, built as 1.0.0.14 and
  installed 2026-12-01; not yet seen in game.
- Tooling: the export and LOD scripts write `review/export-check.json` and `review/lods.json` whatever the body, so a
  second body overwrites the first's reports. Kept here as `-hum_fs` copies by hand; the names should take the body.
- Status: folded into the skill's references/other-bodies.md §3 (2026-12-01); the report names per body are still to do

### 2026-12-01 · Planning · Stockings under heels belong to the footwear item (Harlequin Outfit)
A stocking that covers the calf is the surface that carries a heel's reshaped leg, so it can't sit in the body item
while the heels are a separate item: worn apart, one of the two is wrong (tiptoe legs with flat shoes, or a flat
calf in heels). The user picked the stockings in the boots item, as Queen's Garments keeps its heel legs with its
shoes; the garters stay with the body item and end in clips on the bare thigh.
- Evidence: the user, 2026-12-01: "Go with A, stockings in the boots item"; entry "How Queen's Garments makes heels" (2026-11-25)
- Status: folded into the skill's references/footwear.md §1 (2026-12-01)

### 2026-11-30 · Cloth · A narrow skirt against the body's colliders; a rough test of three wrap skirts (Mulhorandi Priestess)

HUM_F's own cloth colliders are two fat columns round the legs: 198-218 mm from the axis at the sides (the hips' skin is
at 186, the knee's at 124), 150-155 at the front of a thigh (skin 104-114), and 148-165 round the belt line at z 1.05
(skin 81-164) [measured, `tools/create_mulhorandi_test.py`'s OUT lines]. So a skirt that hangs plumb from the hips lies
inside them nearly everywhere (2,308 of 3,285 vertices, up to 53 mm deep), and by the Sock Hop rule it could only be
skinned. Pillar's panels work because they hang clear of that set (entry below). Test bundle
`mulhorandi-priestess-test` 1.0.0.1, installed, not seen in game yet: A close and skinned; B a column 6 mm outside the
colliders, simulated from where it clears them (z 0.99-1.01), 3 cm wider a side at the hem; C close, on a proxy painted
like Pillar's (held 10 cm, eased over 25), spring 25.
- In game, 1.0.0.1 (the user): "`C` is clearly the best"; the dither shader does read as see-through (the underwear is
  "slightly visible" through it). So close cloth inside the colliders can ship on a graded proxy at spring 25; this
  narrows the Sock Hop rule to full skirts. Asked for: the belt higher on the hips, over the underwear (1.0.0.2, +5 cm).
- See-through: the builder now takes `CHAR_BASE_AlphaTest_2S_Dither` (same four maps; vanilla wears it on
  `HUM_F_CLT_Shirt_F`, `Shirt_H`, `Apron_A`). B has alpha 0.6 all over and C five bands (0.30-0.90) to read its cut; A
  has real 4 mm weave holes on `CHAR_BASE_AlphaTest_2S`. Blended glass can't be cloth (`glass_objects` refuses it).
- `check_cutout` needs a visible share of clear texels: a 32 px block at 2048 reads as 0.0% and is refused; 140 px passes.
- A relative `--render` folder is resolved against Blender's own folder; pass an absolute path.
- The image API refused an edit that exposed the lower breast (output moderation); show such details as clay instead.
- The game's thong, as the user's example for the brief (not to copy): `HUM_F_CLT_Elves_Underwear_A` (extracted to
  `reference/game/vanilla/underwear/`). Waist line at z 1.11-1.13 all round; front triangle 305 mm wide at 1.10, 135 at
  1.02, 73 at 0.98; back a 36 mm triangle over a 12-17 mm strip; 1,308 vertices with its top [measured]. Every race's
  underwear item is named "Underwear"; the humans', C and succubus sets are fuller.
- A brief under a skirt, quickly: cut our own Aerobics leotard's shell flat (z 1.042) and add cords. The user asked for
  the leotard's crotch shape, and reusing a piece that passed in game gave the leg line and turned edges at once; the
  first try, a sheet projected from the pelvis by rays, had stray shards and a notch at the cleft. The elf thong's
  cloth is only 1.047 high in the front middle; its string rides up to 1.11-1.13 at the hips and behind [measured].
- In game (the user): band 4 of five, alpha 0.75, is the sheer they want; so the dither shader grades see-through by
  alpha. A brief must mask `Private_Parts` as well as the panties: left out, the nude body's labia showed past the
  brief once the character's own underwear was off (1.0.0.6; fixed in 1.0.0.7, not yet seen).
- A stiff band over the bust from each height's convex outline: HUM_F's nipple tip is at (.086, .157, 1.392), not
  the breast's foremost vertex (.065, .159, 1.369), and stands 2.8 mm out of an outline sampled by rays 2.5 degrees
  apart, so it showed through a panel 3.5 mm off. Measure the body's own vertices against the sampled outline and
  swell the panel there (`bandeau` in `tools/create_mulhorandi_cloth.py`). Fold under the breast z 1.325, armpit 1.425.
- In the Bash tool a heredoc whose text holds an apostrophe failed to parse twice; write such patches with Write.
- Rigid pieces keep their own shape (the user, twice on the top): the suede band laid on the chest's outline read as
  cloth where the source shows dense plates; rebuilt as two single-curved plates (a rectangle off a cylinder, tilted and
  yawed, pushed out until the inside clears the skin's nearest point) with a link bar and a metal back band. The band
  is the taut outline blurred 14 degrees round, not the skin's line; the outline's first three harmonics alone made a
  hoop 35 mm off the ribs. Both were wrong for a band that holds the top on: the user, "it would be tight otherwise the
  entire thing would fall off". It now lies on the taut outline of the torso's own vertices within its height, 1.2 mm
  off, each point lifted until its inside clears the skin.
- A collar laid round the neck from profiles (rays from a pivot in the neck, each azimuth's outline bridged, arc length
  outward): three traps cost six runs. (1) The inner edge by distance from the neck's axis fails behind, where the back
  drops as a wall: set it by height there (past 150 degrees from the front). (2) A cut-off that compares each ray with
  the last depends on the step; compare with the farthest point so far. (3) Rays 1 degree apart jump 3 cm where the
  chest runs along them and cut the profile short (squashed tiles on one side); use 0.25. Smooth the surface across
  neighbouring profiles before adding relief (`tools/create_mulhorandi_jewels.py`).
- A flat sandal, as the game builds its own (the user: "There exist sandals in the game so don't guess at the
  structure"; my first try hid the sole in the floor under an unmoved foot). `HUM_F_ARM_Camp_Footwear_Sandals_A_1`,
  `B_1`, `C_1` (extracted to `reference/game/vanilla/sandals/`) each hold the sandal (2,842-3,043 vertices) and the
  body's own feet as a second mesh (1,537 vertices), lifted 12 mm (lowest skin 5 mm over the floor, the bare foot's 7
  under it) and unmoved at the feet region's top (z .099); the sole runs from the floor (A: 4 mm under) to 8-10 mm,
  102-110 mm wide and 267-282 long on a foot of 89 x 249 [measured]. Ours: `feet` masked, `meshlib.skin_piece` on
  region 150 lifted 12 mm fading over z .060-.095 (join moved 0), a 9 mm sole. HUM_F's toes don't part: a toe post sits
  6 mm in them at (.090, .116). The crown's band takes the Aerobics headband's line and inner face from its own mesh.
- A ring of vertices at radius 0 (each belt disc's middle) made zero-area faces; the GLB was fine, but for an item
  with cloth the builder reads the GR2 back as glTF, and Divine refused it (`Accessor[6] ... out of bounds`, 8,853
  vertices against 9,431 written). Items without cloth are not read back, so the same mesh passed there. One middle
  vertex and a fan fixed it. Cord end caps with eight corners need triangulating before export (tangents).
- First whole build: `tools/export_mulhorandi.py` loads the pieces from the four workbench scenes, rebinds them to one
  rig, and writes six items in flat colours (bundle `mulhorandi-priestess` 1.0.0.1, installed, not seen in game).
- 1.0.0.1 in game on Shadowheart: "overall it looks great. I like the design." Faults: rigid cuffs 0.5 mm off the
  wrist's outline cut into the wrist (now 3.5 mm, 18 mm above the joint); a collar laid exactly on the taut surface
  read as too soft (profiles straightened to a quadratic, lifted clear, weights half shared); a band run to a plate's
  edge by blending radii met it at an angle (a cubic from the edge along the plate's own tangent). The shorter front
  ease did not change the kneel and sneak clipping; the user checked Pillar and its strip is too narrow to show it.
- Test jewellery in the game's own arm-raising moves, not a turned shoulder bone: `Shoulder_*` alone turned 90
  degrees showed 0 on the collar, while `CMBT_Skill_JumpFlight_01_Ascend` put 2,448 of its 6,024 vertices under the
  skin, 27 mm deep (the shoulder blades lift with the arms). A collar weighted to chest and shoulder blades alone, or
  half to one shared set, fails so; on the skin's own weights with shoulders and neck, 4 mm off, the worst is 3.5 mm
  on 96 vertices. A rigid band beside a joint takes the bone above the joint only: with a quarter of `Wrist_*` the cuff
  cut 4-5 mm in at any 40 degree wrist bend, with none 0 (`tools/check_mulhorandi_jewels_poses.py`).
- UVs from the way a piece was built: each builder appends one (island, u, v) per vertex and `mulhorandi_lib.set_uv`
  lays it in the island's rectangle (a closed ring's last face goes past 1). The maps are then painted per island in
  metres (`tools/texture_mulhorandi.py`), no bake. Two traps: a face laid as a line in UV (plate edges, box sides,
  band edges) has no tangent, and for an item with cloth Divine again refused to read the GR2 back; and a 3e-4 nudge
  was not enough, since UVs are stored as half floats (6e-4 on faces under 3e-7 of area passed). A dye's map tone must
  be at least as bright as its target colour or the solved colour clips at 1 (linen .62 -> .85).
- Nipples behind a rigid plate: no mask slot hides them (the nipple is the body's own skin; `Nipple Covers` is a
  separate cover and was already masked). The plate's inside was 1.9 mm from the tip, so "closer" could not help; they
  showed past the plate's edges, where a rigid plate stands 20 mm off. A free search for the seat nearest the tip ran
  to its limits (6 deg out, 40 back) and changed the look; kept within a few degrees of the approved seat, and a soft
  backing pad on the breast behind the plate does the hiding (1.0.0.5). In game the user: "Remove the teal pad, that
  doesn't look good. The closer plates fixes the issue"; so the 8 degrees more lean was enough and the pad was my
  over-reach. A connector between two leaning plates leans with them (it stood upright), and the user liked its links
  enough to want the back band made of the same (1.0.0.6).
- Sandal straps read as loose pieces lying on the foot in game (1.0.0.6): they sat a bead's radius and more off the
  skin, and nothing tied the ankle strap to the sole. Press a strap's middle 1 mm from the skin (it sinks in), run a
  side strap from the sole's rim to the ankle strap each side of the heel, and put a bead where straps meet. A
  connector between two plates goes behind them, its face on their backs; laid on top it looked stuck on.
- Status: folded into the skill's references/cloth.md §1, §6, §7, references/accessories.md §1, §9, §10, references/skinning.md ("Rigid items"), references/close-fitting.md §3, references/footwear.md §1, §3, references/uv-layout.md and references/texturing.md (Pitfalls), references/failure-modes.md, references/blender-recipes.md §6, SKILL.md (Working with the user; stage 1) and docs/windows-workflow.md (the dither shader) (2026-12-01)

### 2026-11-30 · Reference · How Queen's Garments' Pillar loincloth moves (example for Mulhorandi Priestess)

The user named the Pillar Bikini as the nearest example for the Mulhorandi Priestess wrap skirt: note how it moves,
do not copy it. What `HUM_F_Queen_Lingerie_Pillar_Body_Queen` holds [measured with `tools/dump_gr2.ps1`]:
- Two hanging panels, front and back, each 15 cm wide (x ±0.075), from y 1.10 to 0.48 (62 cm). Both hips are open, so
  the legs pass either side of the cloth and never push it.
- The cloth (`Body.Skirt.Fabric`, 4,220 triangles) is its own proxy: mesh 9 is the same mesh as mesh 5.
- Paint: held (0) above y 1.00, graded 0 to 1 over about 25 cm (y 1.00 to 0.75), free below; 882 of 2,286 vertices
  are between 0 and 1.
- The belt (`Body.Skirt`) is a separate rigid mesh; a brief (`Body.Panties`) is worn under the cloth.
- Cloth values: `AnimDriveSpringForce` 25, damping force 0, `Damping` 0.02, stretch limit 1.2, compression 0.8, no
  wind, no self collision, no `ClothColliderResourceID` of its own.
- Material: `CHAR_BASE_AlphaTest` (cut-outs, not blended see-through).
- Evidence: `reference/game/mods-lsx/eqlngerie/.../[PAK]_EQLngerie/6d361924-3436-4944-a516-0aec073a2d86.lsx`, the GR2
  beside it in `reference/game/mods/eqlngerie` (ignored)
- Status: folded into docs/third-party-mod-study.md ("A loincloth that swings: Pillar") and the skill's references/mod-patterns.md (Plan) (2026-12-01)

### 2026-11-30 · Toolkit and release · Larian's terms on an edited game mesh, read; the thumbnail and icon scripts renamed
The user asked for both follow-ups of the fold. Larian's BG3 Fan Content Terms (https://baldursgate3.game/bg3-fan-content-terms/,
last updated 31 July 2025) license the Toolkit's tools and "any graphical assets ... provided by LARIAN STUDIOS" solely
for creating Mods for the Game, and list models and textures among what a Mod is; nothing forbids an edited game mesh
in a mod. The licence is limited, revocable and for BG3 mods only, under Wizards' Fan Content Policy. mod.io's terms
(6.3) ask that content "is yours or you have the right to use it". Not read: the game's EULA, mod.io's Acceptable Use
Policy. My reading, not legal advice. The scripts: `tools/compose_thumbnail.py` (was `compose_mosh_pit_thumbnail.py`;
`--spec` is now required and Mosh Pit has `projects/mosh-pit/thumbnail.json`) and `tools/fit_icons.py` (was
`fit_mosh_pit_icons.py`). Both covers come out pixel-identical. Older entries below keep the old names.
- Evidence: the terms page; `tools/compose_thumbnail.py`; this session's pixel comparison
- Status: folded into the skill's references/modelling.md ("Start from a garment the game already wears"), references/release.md §1 and docs/modio-thumbnail-template.md (2026-11-30)

### 2026-11-30 · Toolkit and release · A second outfit's thumbnail through the same script; the listing read against the last build
Hello Owlie's mod.io thumbnail came out of `tools/compose_mosh_pit_thumbnail.py` with a per-outfit spec
(`--spec=projects/hello-owlie/thumbnail.json`); Mosh Pit's own output is byte-identical with no spec. One paint pass
over the user's screenshot, two candidates, $0.14. What the screenshot hides, the painting invents: the game's button
prompts covered the boot soles, and both candidates gave them a tread the model lacks. Filling the listing found the
summary and the jacket's tooltip still saying "padded", builds after the padding went (1.0.0.17); the summary is the
Mod Manager text, so the fix needed a build. The picture's character used Faces of Faerun (Aloija), not Elven Head
Pack: check which head mod a picture shows before crediting.
- Evidence: `projects/hello-owlie/thumbnail-brief.md`, `projects/hello-owlie/publishing/modio-listing.md` (review
  questions 5 and 6), `docs/validation.md`, "Hello Owlie Outfit: Toolkit identity"
- Status: folded into the skill's references/release.md §1 and §2 and docs/modio-thumbnail-template.md ("Assembled by script") (2026-11-30)

### 2026-11-30 · Working with the user · Find an example before building a new kind of garment
The user, at the Hello Owlie fold: "if we have a new garment item that we've never crafted before, it would be prudent
to look for an example first before grinding away trying to get something to look correct. In almost every instance
when I supplied an example that had a similar shape, you nailed it."
- Evidence: this conversation; the jacket's three routes (entries below)
- Status: folded into the skill's SKILL.md (Lessons; stage 1) and references/modelling.md ("Start from a garment the game already wears") (2026-11-30)

### 2026-11-30 · Release · Hello Owlie's icons through the image API, first pass
The user: "Gift Bag sounds good. and use the gpt-image API to generate the icons." Four calls (three items and the
bag), $0.26, each on `tools/refpack_call.py --background=transparent` with the item's own reference render attached and
the Mosh Pit shared prompt; fitted by `tools/fit_mosh_pit_icons.py`. All four passed the checks on the first try and
read apart at 64 px. In 1.0.0.22 (installed; not yet seen in game). Brief and what differs from the models:
`projects/hello-owlie/icon-brief.md`; sheet `projects/hello-owlie/review/icons-v1.png`.
- A reference render for a combined item (two collections, two preview materials) needs only both collections
  painted with their own previews: `tools/render_hello_owlie_icon_refs.py`.
- The container's colour was set against the set, as the skill says: the items are pale pink and white, so the bag is
  a deeper raspberry pink.
- Status: folded into the skill's references/release.md §1 (2026-11-30)

### 2026-11-30 · Working with the user · Hello Owlie 1.0.0.21 passed in game
The user: "Everything looks good. I have viewed it on half-elves, elves, drow, humans, and tieflings." Summary of what
passed and what is open: `docs/validation.md`, "Hello Owlie Outfit 1.0.0.21". The day's path for the jacket: generated
tubes (kept as "better" than) a Marvelous Designer drape (failed in game), then one of Larian's own jackets found
through a camp-clothes mod the user pointed at, which worked once I stopped adding to it (padding, a two-sided shader,
a separate zip, removed "hidden" faces were each mine and each caused a round). Starting from a garment the game
already wears, and changing as little of it as the design needs, is the route to try first for a fitted garment.
- Status: folded into the skill's SKILL.md (Lessons, "Find an example") and references/modelling.md ("Start from a garment the game already wears") (2026-11-30)

### 2026-11-30 · Distance versions · Fur shells are kept whole at every distance (their own mesh)
The user on Hello Owlie 1.0.0.20: "I am noticing some artifcating or distortion in the boot 'fur' at extreme
distances." The boots were one mesh, so `make_lods.py` simplified the fur with the boot: a core with see-through fibre
shells 3 and 6 mm out, at tolerances of 0.75, 1.75 and 3 mm, which is the shells' own spacing. In 1.0.0.21 the cuff fur
and pom-poms are their own mesh (`_Fur`, same material) and `art/lods.json` has `"keep": ["Fur"]`: 7,220 triangles at
every level, the boot's far level 11,004 in all (was 6,578). Not yet seen in game.
- Not settled by this: the boots' far level still reports a texture slide of 669 mm at the 99th percentile on the
  Body mesh (it was 702 with the fur in), so some collapse there crosses UV islands too. And if the fur still
  flickers far away with its mesh untouched, it is the alpha-tested fibres at small mip sizes, not the levels.
- Rule: layered see-through shells (fur, fibres) go in a mesh of their own with `keep`, or the far levels fold the
  layers into each other. Read `texture_mm` in `review/lods.json` at each level: a 99th percentile in hundreds of mm
  means triangles collapsed across islands.
- Status: folded into docs/windows-workflow.md (distance versions, `keep`), the skill's references/footwear.md §3 and references/failure-modes.md (2026-11-30). Passed in game in 1.0.0.21; the Body mesh's far-level texture slide is not settled

### 2026-11-30 · Working with the user · Hello Owlie 1.0.0.18 "looks good"; two small touches in 1.0.0.19
The user on 1.0.0.18 (her right half mirrored, underarm restored, no padding, one-sided jacket): "okay, i think you've
about it. it looks good." Then, "only if these are easy changes": light stitching round the collar's edges, and the
shorts' tears as small heart cut-outs showing the pink. Both in 1.0.0.19 (installed, not yet seen in game).
- **Collar stitching** is painted (`tools/texture_hello_owlie.py`, "collar stitching"): a row 5 mm in from where the
  outside meets the underside above 144 cm. By distance alone it also landed on the chest under each lapel's tip;
  it is limited to the rim's own outside faces and their neighbours. Third time on this jacket that painting by
  distance took the layer underneath (zip, zip again, stitching): pick the FACES first, then measure on them.
  DROPPED in 1.0.0.20. The user on 1.0.0.19: "This looks great, but the stitching on the collar isn't consistent.
  there are gaps and isn't symmetrical on both sides... We can drop this if you feel it will be problematic". The rim
  came out as 27 separate lines, each with its own stitch phase, on a layout of about 290 islands that differs side
  to side though the mesh is mirrored. A stitched edge needs one continuous path per edge and a layout that mirrors;
  this jacket has neither. Off by default (`--collar-stitching`).
- **Hearts** (`tools/create_hello_owlie_shorts_details.py`, `HEART_RIPS`): the tears were real holes with a ragged oval
  outline; the outline is now a heart 20 x 18 mm (size mine), read by angle from its centre (a heart is star-shaped
  there), with no threads across, so `HO_RipThreads` is gone and the skin and export lists skip a missing piece.
  Not "easy" in steps (the top's weights, UVs, textures and export all rerun, then the combined item's), but scripted.
- The top's new layout left no room for the maker's badge patch at 7 texels a mm; it fits at 6
  (`--badge-tpm`, now the default). The lettering is a little coarser.
- Workbench backup before the hearts: `reference/game/workbench/hello-owlie-pre-hearts.blend`.
- Status: folded into the skill's references/texturing.md (Pitfalls: faces first; a stitched line) (2026-11-30). The hearts and the badge's 6 texels a mm stay in the project's scripts

### 2026-11-30 · Modelling · The "hidden inner layer" round the armhole was the underarm; mirror a good side; what the Sugewa cardigan does
The user on Hello Owlie 1.0.0.17: "that area still has issues. the other side looks fine. can you simply copy the
model's right side onto the left?... When the female model stretches her arms upward you can see hole in that area",
and: "You also could take a look at the `Sugewa Cardigan` item for some guidance around the arm area".
- **The hole was mine.** In 1.0.0.13 I removed 333 faces round each armhole as a "hidden inner layer". They were the
  sleeve's underarm and the body's side under it: each faces the other across the armpit, so the nearest-skin test
  called them lining and the "is there a wall behind it" test agreed. Rendered with the arms raised (check_garment's
  `arms-raised`), both armpits were open (`projects/hello-owlie-jacket/review/base/armpits-before.png`). Now every
  face round the armhole is outside and none is removed (`armpits-after.png`). Before deleting anything as hidden,
  look at it in the pose that opens that place: arms raised for an armpit, a deep bend for a crotch or elbow.
- **Mirrored.** Larian's coat differs side to side (it buttons one way). The build now cuts it at the middle and
  copies her right half (rig `_R`, workbench x < 0) onto her left with the weights on the opposite bones; snap
  vertices within 0.5 mm of the middle first, or the export refuses zero-area slivers. The user's left and right were
  correct: check a side against the rig's bone names, not the picture.
- **Sugewa's cardigan** (`HUM_F_CLT_SUGEWA_Cloak`, Cloak slot; converted to
  `reference/game/mods/AYU_BDO_Sugewa-gltf/game/`): one wall, 2,895 triangles, no lining, no arm mask, shader
  `CHAR_BASE_AlphaTest_2S_Dither`. It is clean at the armpit in the idle and with arms raised because it is LOOSE: the
  sleeve stands well off the arm and the underarm joins the body low and wide, so nothing folds onto anything. A
  fitted set-in sleeve (Larian's) folds through itself there and needs a one-sided shader; a loose single wall can be
  two-sided. Not applied to our jacket yet: if the armpit still shows in 1.0.0.18, loosen the underarm as Sugewa does.
- 1.0.0.18 built and installed, not yet seen. Stage-5 gate: 213 overlapping cells (scattered, armpits and collar); the
  exporter's check passed.
- Status: folded into the skill's references/modelling.md ("Start from a garment the game already wears"), references/texturing.md (Pitfalls) and references/failure-modes.md (2026-11-30)

### 2026-11-30 · Working with the user · Hello Owlie's jacket: the padding is dropped; Larian's own thickness
The user on 1.0.0.16: "I think we need to go back to the drawing board. While the collar looks great now, I think
making the jacket so puffy is causing issues. can we reshape the jack to be the thickness of the model we used to
reshape the collar?" This reverses "our jacket is somewhat stuffed, its not a thin layer" from the same day: the
padding (8 mm body, 12 mm sleeves) is what three rounds of armpit trouble traced back to. In 1.0.0.17 (installed, not
yet seen in game) `--pad` and `--pad-sleeve` default to 0; the lift over the crop top's bust, the cut, the cuffs, the
hem band and the painted zip stay.
- Unpadded, Larian's sleeves cross the arm's skin (182 triangle pairs at rest): Larian hides the arm under its coat.
  So the item's `mask_slots` gained `upperarm` and `lowerarm` (`docs/outfit-art-workflow.md`: |x| 0.21-0.42 and
  0.38-0.50 m); not `wrists` (to 0.58 m), since the cuff ends at about 0.56. Whether the skin shows at the cuff or the
  shoulder is for the game to tell.
- The jacket's own crossings in the idle: 170 (padded 194-210); with the top 144 (211).
- The stage-5 gate reported 13 overlapping cells (two spots: lining at a lapel, the back of a sleeve by the armpit);
  the exporter's own check passed. Left as it is for this test build.
- When a property the user asked for ("stuffed") keeps causing faults, say so and offer dropping it, instead of fixing
  each fault in turn. The user reached that conclusion before I did.
- Status: folded into the skill's SKILL.md ("Working with the user") and references/modelling.md (padding; the limb masked) (2026-11-30)

### 2026-11-30 · Materials · Shards at a fold are back faces: a garment that folds through itself needs a one-sided shader
Hello Owlie 1.0.0.15, the user: "no you still have a problem in this area" (pink shards at the front of the armpit,
arm down). Two geometry fixes had not removed them. The user then asked: "Would looking at other garments to see how
they deal with this area would be helpful?" It settled it:
- Larian's untouched `HUM_F_CLT_Jacket_C`, posed in the game's idle, crosses itself MORE round the armholes than ours
  (366 triangle pairs against 154; `Jacket_D` 230, `Jacket_E` 124, `Shirt_B` 86). The fold through itself is normal.
- Rendered with back faces culled, our armpit is clean in the idle; with both sides drawn, the shards are there. The
  shards are the BACKS of triangles that come through the fold. Larian's partial lining (collar, front edges, hem) is
  what a one-sided garment needs and no more.
- So the jacket is one-sided again and the top stays two-sided: the item's `material.json` has shader
  `CHAR_BASE_AlphaTest`, `two_sided_suffix: "_Body"`, `layer_suffix: "_Jacket"`. Built as 1.0.0.16, not yet seen in game.
- I had set the jacket two-sided at the texture stage "because the lining is partial", with no evidence that a gap
  showed. Check a garment taken from the game on the shader the game draws it with, and compare a fault with the
  untouched source in the same pose before changing the mesh: that comparison took one run and would have saved three
  builds. The pose check's counts are no guide here either: 154 crossings invisible, on the right shader.
- Seen in passing, not fixed: in the sprint the mascot patch on the back shows bands (the jacket's back coming through
  it as the back bends).
- Status: folded into the skill's references/texturing.md (Pitfalls), references/skinning.md ("What the counts don't tell") and references/failure-modes.md (2026-11-30)

### 2026-11-30 · Working with the user · Hello Owlie's items changed: top alone, and top with jacket; no underwear-slot jacket
The user, on 1.0.0.13: "I want to remove the jacket as a underwear item and instead have a combined top and jacket and
then top only. I believe players would prefer it that way. Perhaps combining the top and jacket will help reduce the
clipping issues". Done in 1.0.0.14 (installed, not yet seen in game):
- Project `hello-owlie-jacket` (folder, module and UUIDs kept) is now the camp body item "Hello Owlie Top, Shorts and
  Jacket": the top's pieces as its Body mesh on a copy of the top's maps, the jacket as its Jacket mesh on `Jacket_`
  maps. The builder got `layer_suffix` for this (`docs/windows-workflow.md`; 101 unit tests pass).
- One item has one default per dye channel, so the jacket is drawn with the top's colours, and its hearts moved from
  Accent_Color to Leather_Primary (the top's accent is a much lighter pink). The texture stage no longer writes that
  project's material.json.
- Cost: the top's four maps are in the pak twice (once per item): 68 MB -> 108 MB. Sharing a texture across two
  projects of a bundle is not supported yet.
- Lesson on intake: the slot question ("its own item in the Underwear slot" was my recommendation, agreed 2026-11-29)
  was settled before anything was worn in game. Ask again how the pieces should be offered once the first build is
  in the user's hands.
- From 1.0.0.13: "the coat's front appears to be clipping into the arm" at the armpit. Combining the items did not
  change the jacket's mesh. Cause (the idle, rendered from the screenshot's side with the white band marked): the
  padded body's top corner at the armpit stood out in front of the padded sleeve with the arm down. Larian's coat
  closes there; the padding opened it. Fix in 1.0.0.15: the padding thins to 15% within 3 cm of the armpit and is
  full by 9 cm (`ARMPIT_PAD`, mine). The jacket's own crossings in the game's loops fell with it and with the armhole's
  inner layer gone: idle 340 -> 210, sprint 395 -> 238. Small pink-on-pink slivers stay in the crease. Padding a
  fitted garment: thin it wherever two padded surfaces fold onto each other (armpit, elbow crease), before any build.
- Status: folded into the skill's SKILL.md ("Working with the user"; stage 1) and references/mod-patterns.md (Plan, two garments in one item) (2026-11-30)

### 2026-11-30 · Modelling · A jacket started over on one of Larian's: cut, lifted, padded, banded; judged in the game's loops
The user, after the MD jacket failed: "completely start over with the jacket giving what you've learned", and "our
jacket is somewhat stuffed, its not a thin layer". `tools/create_hello_owlie_jacket_base.py` builds it from
`HUM_F_CLT_Jacket_C` (Ramona's coat), keeping Larian's surface, both walls, weights and UVs. Not yet in game; the
user has seen only the clay. What was learned building it:
- Larian's coat is double-walled (outside and lining; 32 open edges in 4,568 welded vertices) and has 14 crossings of
  its own. It runs 2-3 cm INSIDE our crop top's bust: it was cut for a flat shirt.
- Tell the walls apart by the skin's normal at the nearest point, not by the line from the skin to the face: inside the
  bust that line points inward and the walls came out swapped (235 crossings with the top until fixed).
- Move a whole panel as one smooth field, not vertex by vertex: the fronts go forward by a field over (x, z), the same
  for every layer on that line. A largest-lift-nearby rule tore the front edges.
- Judge a lift on face and edge middles too: triangles 2 cm across cut a bust their vertices clear (490 crossings).
- Padding: the outside wall out along the cloth's own evened normal, 8 mm on the body and 12 on the sleeves; none where
  something lies on the wall (lapel, collar), or the wall goes through it at the fold (244 crossings, then 20).
- New ends (rib cuffs, hem band) grow from the cut edge; the cuffs take Larian's weights at the nearest place of its
  coat, the band the cut edge's.
- `tools/check_hello_owlie_jacket_anims.py` poses the jacket in the game's idle, walk, run, sprint and sneak and counts
  crossings beside the earlier jackets. Idle, own / top / skin: new 360 / 247 / 603 (5,464 triangles); first generated
  2,347 / 521 / 963 (30,480); MD 3,360 / 1,464 / 2,239 (39,005). Counts and sheets:
  `projects/hello-owlie-jacket/review/base/`. This check would have told the MD jacket from the others before a build.
- The user on the clay (rest, idle, sprint): "the clay models above look fantastic". Then the rest of the shape: the
  jacket's own 20 rest crossings cleared (`mdlib.untangle`, 2 rounds), the mascot patch (3 mm cells; 4 mm left 2
  crossings on the padded back) and the zip. All three objects: 0 crossings at rest, own and with each other.
- A zip on a double-walled front: find the edge from the shape (per level, the point nearest the opening) and lay the
  tape on what a ray from the front hits beside it, 2 mm off the cloth. "Where outside meets lining" gave 6 points,
  and the nearest forward-facing face was the facing behind the edge, so the tape went inside the jacket.
- UVs and textures (the user: "Yes, move on"): the stages' tag-based (non-MD) jacket code took the new jacket with a
  `base` property on the object, band 103 and cuffs 107. Sleeve from body by Larian's own weights. Gate clean, but the
  unwrap folded 3,131 of 4,563 faces and fell back to projection, 292 islands (the MD jacket: 42), with Larian's UV
  seams marked or not. Not yet tried: keeping Larian's UVs for its own faces and only repacking. Shader back to
  `CHAR_BASE_AlphaTest_2S` (the lining is partial: 1,203 triangles to the outside's 3,103). Sheet:
  `projects/hello-owlie-jacket/review/base/textured.png`.
- The user on the first textures: "lower the white heart pattern so that it wraps aroud the torso, under the arms and
  around the back? I don't like how it just cuts off." Cause: the sleeve was told from the body by weights, and
  Larian's shoulder weights run down the body's sides, so the white stopped at a vertical edge front and back. Now one
  level band to 139.5 cm (armpit height, mine), the torso below it body whatever its weights; the owl overlaps the line.
  A colour boundary by weights follows the rig, not the garment: check it against the armhole before showing.
- Export stopped twice on "1 faces collapse to a point or line in UV space", which the UV gate (polygons) had passed:
  a six-sided end cap split by the exporter, then a 0.003 mm2 sliver in the mascot patch at 3 mm cells. Keep new
  faces to quads and triangles, and dissolve slivers in anything `ho_patch` makes. Built and installed as 1.0.0.8
  (`docs/validation.md`, "Hello Owlie jacket built on Larian's coat").
- 1.0.0.8 in game (the user's screenshot, a drow): "That looks so much better." The zip: "the zipper teeth appear to be
  hanging off into space", and it should run "all the way up to the end of the collar". Two lessons:
  - A trim made of parts (tape, teeth, pull) takes its weights per STATION along its path, every vertex of a station
    the same; weighted each by the jacket vertex nearest itself, teeth and tape followed different vertices and came
    apart in game though they touched at rest. The tape's own edge sits AT the cloth's edge and the teeth start from it.
  - "The end of the collar" was the lapel's tip, not the collar's top: I ran the zip up the opening to the neck and the
    user marked the right path in red (up the front edge, then out along the lapel's lower edge). On a turned lapel the
    front edge continues as the flap's free edge, on its other face. When a path on a garment is ambiguous, show the
    path on a picture before building it. The flap's edge is found from the front as a step in depth (2 mm or more
    going up); the tape stops 6 mm short of the tip (narrower than the tape there) and 14 mm under the corner.
  - Triangulate a tape that twists: its quads folded in UV when the exporter split them. Built as 1.0.0.9.
- The user on 1.0.0.9: "The zipper tape is huge. You might want to make it 1/4 the size" and "the zipper pull is
  hanging off into space". The tape was 11.5 mm from the edge to its far side (a size carried over from the earlier
  jackets, never measured against the source); now 2.9 mm. A narrow tape is laid flat in the plane of one hit at its
  far side, the plane evened along its length: read row by row it took the rounded rim's tilt and twisted, and at the
  hem band's joint its planes crossed. The pull is a slider and tab made from the tape's own stations above the hem
  band; hung from one point 3 cm below the hem it read as floating. Built as 1.0.0.10. Hardware sizes: check against
  the source picture before the first build, as any other object's own property.
- The user on 1.0.0.10: "Having the zipper tape and teeth as a separate object isn't working. it's not following the
  coat edge correctly and there are gaps and open space. I am thinking can we simply 'paint it on'?" Three builds of a
  separate zip object failed in game on a garment whose edge is thick, rounded and layered. Since 1.0.0.11 the zip is
  painted (`tools/texture_hello_owlie.py`, "zip painted"): stage 3 only writes the edge's path (`zip_path`), and the
  texture stage paints teeth within 2.6 mm of it and a rib tape to 6.6 mm, with relief. Measure the distance in the
  front view (x, z): in 3D the padded outside stands 8 mm in front of the edge's own line and the band missed the
  front panel. This is the user's own exception to "real depth, not painted", for a trim that must hug an edge: a
  thing ON an edge can't leave it when it is in the edge's own texture. No pull is painted.
- 1.0.0.11 in game: "That looks way better", then, from under the lapel: "the zipper is running up the chest and not
  the edge of the lappel". Painting by distance in the front view takes every layer on that line: the chest under the
  flap has the flap's x and z, and a 3 cm depth window took both. For a layered part, bound the depth to the layer
  (here: no more than 3.5 mm behind the flap's face) and stop each length where the next layer starts. Check a painted
  trim from the angles a player can reach (from below, here), not only from the front: `render_hello_owlie_textured.py`
  shots take a sixth value, the camera's elevation (`lapels_under`). Built as 1.0.0.12.
- The user on 1.0.0.12: "I think the zipper is good enough now... something odd going on with the arm pit area. not
  sure if its clipping or what. but we are getting close to finish. over all good results". Cause, found by posing the
  game's idle and listing the jacket's own crossings by wall and rest place, then rendering that spot with the lining
  coloured: Larian's coat has an inner layer round each armhole, weighted more to the arm than the panel over it; with
  the arm down it came through the padded outside (26 outside-by-lining crossings at the front of the armpit). Tried
  and useless: relabelling walls by smooth patches (turned the collar's visible faces into lining), and giving the
  inner layer the outside's weights (the outside itself creases there). Fix: remove the inner layer round the armhole
  (211 faces; it is never seen, the two-sided shader draws the outside's back). Also: a "lining" face with no other
  face within 15 mm behind it is a single wall and is relabelled outside (about 290 faces). Built as 1.0.0.13. The
  anim check's counts did not single this out: 340 own crossings in the idle said nothing about 26 that showed. List
  crossings by layer pair and place, and look at the pairs that put an inner layer outside.
- Open: Larian's terms for shipping an edited game mesh, and where its GLB may live (AGENTS.md keeps Larian assets out
  of Git).
- Status: folded into the skill's references/modelling.md ("Start from a garment the game already wears"), references/skinning.md ("What the counts don't tell"), references/texturing.md (Pitfalls), references/garment-details.md §4 and references/failure-modes.md (2026-11-30). Open still: Larian's terms for an edited mesh

### 2026-11-30 · Reference · A camp-clothes mod with no meshes is a catalogue of Larian's own garments
The user pointed at FearTaylor's Camp Clothes (`ftccnospells_*.pak`, 717 root templates, no meshes) as a source of
jackets to start from. Each template's Equipment → Visuals lists visual resource IDs per race; the HUM_F ones resolve in
`Shared.pak`, `Public/Shared/Content/Assets/Characters/Humans/[PAK]_Female_Clothing/_merged.lsf` (Armor and SharedDev
banks beside it), to a GR2 in `Models.pak`. "Ramona Flintsplitter" = `HUM_F_CLT_Jacket_C` (+ `HUM_F_CLT_Pants_A`),
"Mandii Harvestmoon" = `HUM_F_CLT_Shirt_B`. Larian's women's jackets: A (sleeveless long vest, 8,020 tris), C (open
long coat, notched collar, cuffs; 10,082 tris in one skinned mesh, 25 bones, no cloth-sim mesh, plus a separate shirt
mesh), D (coat with a cloth-sim skirt), E (cropped, hem at 1.07 m, stand collar, closed front; 6,851 tris). All are
smooth: the folds are in the normal map. Our MD jacket was 44,506. Extracts and clay sheets:
`reference/game/vanilla/jackets/` (not in Git). Not yet tried as a base.
- Status: folded into the skill's references/modelling.md ("Finding one") (2026-11-30)

### 2026-11-30 · Working with the user · The MD jacket failed in game; the generated one was better
Hello Owlie 1.0.0.7 (the jacket made from the Marvelous Designer drape n2) failed in game. The user: "no that's a complete
total mess. The non-MD version was better than this." It passed every offline check (0 crossings at rest, 0 garment-check
fails, clean renders at rest and in the arm poses). Offline checks didn't predict how it looked in game. The user's detail: very crumpled and distorted ("fine if it looked natural"), an opening in the right
arm showing the skin, the collar a crumpled mess. Likely, not checked: unlined sleeves on a one-sided shader cull wherever
a fold turns its inside out, and a heavily wrinkled A-pose drape distorts when skinned to arms-down. Get the
user's screenshot before deciding what went wrong (the drape itself, the 50 mm weights, the one-sided shader with the
flat lining, or the layering over the top), and show the
idle pose in game terms before the next MD item goes in.
- Evidence: `docs/validation.md`, "Hello Owlie jacket from Marvelous Designer, 1.0.0.7"
- Status: folded into the skill's references/modelling.md ("Draped from a pattern"), references/failure-modes.md and docs/drape-tools.md (2026-11-30)

### 2026-11-30 · Texturing · An MD drape colours by its pattern pieces; weights smoothed for the pose blur the armhole
On the MD jacket the texture stage reads the pattern piece of each face (`HO_MDPiece`, written by mdlib) for
sleeve, cuff and band, instead of the generated jacket's guesses (more than half the weight on arm bones; the last
8 cm along the arm; below 122.3 cm). The guesses would have broken here: the MD jacket's weights are smoothed over
50 mm [mine, from a sweep: arms-forward crossings 15 mm 4,296, 30 mm 1,611, 50 mm 690, 70 mm 911; dropping the arm
bones from the body panels was worse, 1,304-3,795], so a weight threshold no longer follows the armhole seam. The
pattern is the truth about which cloth is which; read it wherever a garment came from a pattern. The turned shawl
collar shows its lining, found as lining texels above 138 cm facing away from the body (31,082 texels, "collarin").
- Evidence: `tools/texture_hello_owlie.py` (MD branch), `tools/skin_hello_owlie.py` (`JK_SIGMA`), renders
  `projects/hello-owlie-jacket/review/md-tex/`
- Status: folded into the skill's references/texturing.md (Pitfalls: a region split by weights) and docs/drape-tools.md (2026-11-30)

### 2026-11-30 · Tooling · A one-sided item needs back faces culled in Cycles reviews too
`tools/render_hello_owlie_textured.py --one-sided=jacket` makes back faces transparent (Geometry Backfacing into
alpha), as the game's `CHAR_BASE_AlphaTest` culls them. Without it the MD jacket's flat lining (laid on the
outside, wound the other way) would fight the outside in every review render though the game never draws it.
- Evidence: the script's `one-sided` option
- Status: folded into the skill's references/texturing.md (Pitfalls) (2026-11-30)

### 2026-11-30 · Modelling · An MD drape becomes a game piece: weld, shell, lift off the under-layer (mdlib)
The Hello Owlie jacket's n2 drape is now the jacket's mesh (`tools/create_hello_owlie_jacket_md.py` on the new
`.claude/skills/bg3-outfit-blender/scripts/mdlib.py`). What it took, in order:
- **Weld:** MD's thin OBJ export puts every sewn vertex exactly on its partner (0.00 mm on every seam), so a
  merge of equal positions welds it (12,837 → 12,417 vertices). MD's edges with two source vertices are the seams,
  marked as UV seams (409 edges: between pieces, and each sleeve and cuff along its own underarm).
- **MD's own options don't help:** the thick export solidifies each piece alone (a rim on every seam) at the
  fabric's render thickness, ±0.25 mm for quilted knit; `ImportExportOption.weldType` can't be set from Python
  in MD 2025.2 (the enum isn't registered), and `ImportFile` on a .zprj opens a dialog that blocks the listener
  (use `ImportZprj`).
- **Thickness inward:** a lining offset 5 mm [mine, as the generated jacket] crossed itself 5,803 times in the
  sleeves' wrinkles. Thinning by 40% where it crossed helped for three rounds (192) then made it worse (356 after
  twelve); laying the stuck vertices' lining ON the outside (depth 0, wound the other way) cleared the rest
  (107 vertices). That only draws right on a one-sided shader. Sleeves stay unlined (never seen past the cuff).
- **The under-layer MD never saw:** draped on the bare body, the jacket's outside was under the crop top at
  303 vertices (to −7.7 mm). Lifted 2.5 mm clear [mine] along the skin's normal, the top found by casting from
  the skin (a nearest-face test is wrong once a vertex is inside it), the lifts spread through space with a 15 mm
  Gaussian so the turned collar over a lifted patch moved with it: 818 crossings → 0, largest lift 11 mm.
- **Residue:** MD collides cloth VERTICES with the avatar; the body's armpit crest stands up between them
  through 280 sleeve triangles (no vertex inside, the body itself clean, the generated jacket clean). Three
  Blender fixes failed and are recorded in mdlib: moving inside vertices out (305, plus 740 self-crossings),
  relaxing the patch as a membrane (it spans the hollow through the body: 2,573), lifting each crossed triangle
  along its normal (diverged). Thicker sleeve collision in MD (+3 mm, 30 frames, n3) halved it but moved the
  sleeves up to 8 cm: n2 kept, the armpit carried as residue.
- Evidence: `projects/hello-owlie-jacket/review/stage3-jacket.json`; scratch runs 2026-11-30.
- Status: folded into docs/drape-tools.md (2026-11-30); the steps are in mdlib's docstrings

### 2026-11-30 · Working with the user · The fur collar hid a wrong collar; with a right one it goes
The user, on the MD jacket: "truthfully you don't have to put the fur on the collar for this version. the reason
why we did that previously was to cover up the incorrectness I perceived". A trim asked for on a piece that looked
wrong is a patch, not a design pick: when the piece is rebuilt properly, ask before carrying the patch over. (I
had spent several rounds fitting the roll to the MD collar's ragged turned edge before this.)
- Evidence: memory `hello-owlie-decisions`
- Status: folded into the skill's SKILL.md ("Working with the user") (2026-11-30)

### 2026-11-30 · Tooling · Marvelous Designer jacket finished by API on the hand-pressed collar: it hangs like a jacket
The user's aim, restated: the MD jacket doesn't have to match the source picture. It has to be built correctly and
hang correctly, so later tweaks start from real construction rather than shapes read off a flat picture.
`Documents\MarvelousDesigner-HelloOwlie\ho_md_finish.py` (settings in `finish.json`) loads the user's pressed project
(`ho-jacket-md-06-pressed-f200.zprj`). By API it adds the sleeves, rib cuffs and a rib hem band from
`projects/hello-owlie-jacket/review/drape-trial-pattern.json`, sews 15 seams and drapes for 300 frames. Sheet:
`projects/hello-owlie/reference/trial-md-jacket-vs-source.png`. Project: `ho-jacket-md-07-finish-g.zprj`.
Measurements are from `measure-finish-g.json`:
- **The hand fold is once per design.** `MovePatternPoint` (hem 4 cm down), new pieces sewn on and a fabric
  change all kept the roll lines' FoldData (360/50). The collar still lies folded: 91–95% of the collar fronts show
  the inner face.
- **Fabric decides the hang.** With sleeves and band on, canvas still flared like a cape and turned the rib band
  up. Quilted knit and fleece let the fronts fall straight and the rib sit snug, while French terry was close to
  canvas. Quilted knit was picked: it matches the quilted panels. With it the sleeves sit 0.9 cm off the arm
  (median), the back 2.1 cm off the body and the back hem 3.3 cm. The open fronts fall straight from the bust and
  stand 9–10 cm off the body at the hem. That is how an open jacket falls, since the rib can't pull in an edge that
  isn't closed.
- **A mirrored piece needs a mirrored partner.** A cuff left unmirrored under a mirrored sleeve sewed on twisted
  (inside out at the seam). Mirror the cuff like its sleeve and sew it with mirrored coordinates.
- **Extra sleeve length gathers into a rib cuff instead of reaching further.** Sleeves +8 cm put the cuff 2.3 cm
  short of the wrist joint, and +11 cm only got it to 1.5–2 cm short. The rest bunches on the forearm.
- **The A-pose lifts the hem.** The band sits at 122–129 cm, against 114.5 cut (hem 118.3 + 3.8 cm band). Moving
  the cut hem down 4 cm barely moved it. The back swags between the raised arms and the sleeve caps bunch at the
  shoulder. My guess, not tested: the deep armhole (16.5 cm below the shoulder point) drags the side seams up with
  the arms.
- **API quirks.** `MovePatternPoint(piece, k, x, y)` takes board millimetres and counts vertices only. Bézier
  handles aren't numbered, so k is the line index in ExportPatternJSON. Once points move, an OBJ's UV centre is no
  longer the box centre, so the measuring pass pins the hem row.
- **Importer fix.** `tools/import_md_drape.py`'s torso-axis facing test turned the sleeves inside out, and a
  per-piece test against the body surface misjudged the hem bands (10 cm off the body, near-zero score). It now
  makes one decision for the whole garment (`--md-facing=garment`, default), since MD writes one winding when every
  piece is drawn clockwise. `--md-facing=piece` keeps the old per-piece test.
- **Armhole fix, same day: the back's sag needs both a higher underarm and tapered side seams.**
  `ho_md_finish.py` gained `ua_up`/`ua_out` (move the side seam's top vertex) and `taper` (move each hem side
  corner in, with the rib band cut to 82% of the new hem). The sleeve top's width is solved so its seam matches the
  new armhole length (`GetLineLength`), and the cap height stays 5 cm. With **i2** (underarm up 2 cm, taper 5 cm)
  the back hangs flat. Back hem 2.2 cm off the body (was 3.3), sleeves 0.7 cm off the arm, cuffs 0.5–1.2 cm above
  the wrist joint. Armhole 16.7 cm (was 18.5), bicep 31.9 cm (was 35.7). The taper alone (i3) kept the sag, a 2 cm
  rise alone (h1) only lowered the hem, and a 2 cm rise plus 2 cm out (h3) was worse and lopsided. Lowering the
  underarm 3 cm (h2) widened the sleeve until its outline crossed itself: MD raised a modal "Pattern Boundary is
  intersected while meshing", which the user had to close. Sheet:
  `projects/hello-owlie/reference/trial-md-jacket-armhole-vs-before.png`. Project: `ho-jacket-md-07-finish-i2.zprj`.
- A hem min/max spread doesn't measure a sag: the hem rises at the side seams under raised arms either way. Judge
  the back from a render.
- Only vertices move by API. When the underarm rises, the armhole's Bézier handles stay put, so keep the rise
  within about 2 cm or the curve hooks at its lower end.
- Still open: the folded collar's back corners lie on the shoulder tops, and on the wearer's right one creases
  where it meets the sleeve. A narrower collar (less flare) should clear it.
- **Collar narrowed (the user: "Yes, narrow it"), and a correction to the armhole result.** `collar_top` moves the
  collar's outer corner along the ray from the side neck point (9, 155.5) through the roll line's end
  (10.67, 157.5). The roll lines can't be moved by API, so the corner must stay on that ray or the line would end
  outside the piece. j1 (corner at 12.75 × 160 cm; back outer edge 25.5 cm, was 28) cleared the shoulder crease
  and kept the fold (90% of the collar fronts turned). j2 (12.33 × 159.5) did too.
  **But the flat back of i2 was luck.** The same i2 cut rerun (i2b) showed drag lines from the armpits to the back
  hem, and j1 and j2 drapes continued for 900 more frames (`cont.py`, j1c/j2c) all kept a sag. MD runs are not
  repeatable, so judge a cut on two runs or a long settle, never one 300-frame drape. The raised A-pose arms pull
  the back's sides up; the higher underarm and the taper only soften it. Sheet:
  `projects/hello-owlie/reference/trial-md-jacket-collar-vs-before.png`. The workbench copy holds j1c
  (`ho-jacket-md-07-finish-j1c.zprj`). Next step not yet decided: a posed preview (weights from the body) to see
  whether the sag survives the arms coming down, or a drape in the game's idle pose that is then un-posed to the
  bind pose.
- **Posed preview (the user: "Posed preview first"): the back's sag doesn't survive the arms coming down.**
  `tools/preview_md_drape_idle.py` (new) gives the drape and its lining copy preview weights the way
  `skin_hello_owlie.py` weights the jacket. Those are the body's weights at the nearest skin, with no head or neck
  bones, evened over 15 mm. It renders rest and HUM_F `IDLE_Still_Peace_01` frame 0, backface culled. On j1c, in the
  idle the back hangs flat and the hem is level, so the sag is the raised A-pose arms, not the cut. This is a
  visual judgement, not measured. Sheet: `projects/hello-owlie/reference/trial-md-jacket-idle.png`.
  New: the sleeve tops fold over at the shoulder and show their inside, a little at rest and more in the idle. The
  flat 5 cm cap made for raised arms has spare cloth when they drop. This also corrects the "collar corners" reading
  of the pink patches at the shoulder tops above: they sit at the armhole (about 20 cm out), not at the collar's
  corner (12.75 cm).
- **Sleeve tops fixed (the user: "Yes, fix sleeve tops"): the sleeves had been sewn on face-flipped.** What
  folded was a ridge standing up along the sleeve seam on top of the shoulder, one side showing its inside. A six-angle
  close-up found it (`shoulder_views.py` in the session scratchpad). The face count against the nearest body point
  wasn't trustworthy here, because the torso is nearer than the arm in the armpit. Building each sleeve and its cuff
  as the other side's mirror (`sleeve_swap`) removed the ridge, and a rerun held. A sleeve top's two halves are the
  same shape, so mirroring only flips its face. With n2, which also has the shoulder point at 18 × 149.5 cm (was
  21 × 151.5, `sp`) and a 7 cm sleeve top (`cap_h`), the sleeves sit 0.6–0.8 cm off the arm (median), the cuffs end
  0.3–0.6 cm above the wrist joint, and the collar fronts are 92–95% folded. The ridge didn't come from a taller
  sleeve top alone (7 or 9 cm, `cap_h`), a sleeve top 5 mm shorter than the armhole (`cap_ease` −0.5), or a finer
  mesh (6 mm, `particle`), which only made it sharper. Rule: in MD the face a piece shows comes from the side it's
  drawn on. A seam between two pieces whose faces disagree stands up as a ridge or twists, and a mirrored piece's
  partner must be mirrored too: cuff and sleeve, sleeve and body. Sheet:
  `projects/hello-owlie/reference/trial-md-jacket-sleeves-vs-before.png`. Project:
  `ho-jacket-md-07-finish-n2.zprj`, now in the workbench copy. In the idle preview the right front swings out at the
  hem and shows its inside, likely the rough preview weights (the body's at the nearest skin), not the cut.
- How the user wants hand steps in MD: "if it's simple operations in MD then I'm okay doing them. but if it
  requires discrete adjustments I'd rather not have to do those". A one-shot action such as Fold Arrangement is
  fine; fine-grained point or handle tweaks are scripted.
- Status: folded into docs/drape-tools.md (2026-11-30)

### 2026-11-30 · Tooling · Marvelous Designer drape of the cut-in-one collar: it stands, it doesn't roll open
The Hello Owlie jacket's trial pattern (`tools/drape_hello_owlie_jacket.py` sizes) went into Marvelous Designer
2025.2.143 through the md-mcp listener: the back and both fronts, each cut in one with the 6 cm funnel collar, with
side, shoulder and collar-side seams sewn and the fronts open. There were no sleeves, bands or lining layer. It
was draped on HUM_F in the rest pose. **Result: the collar stands straight up and does not roll open.** The fronts
flare forward like a cape and the whole shell rides up. Sheet:
`projects/hello-owlie/reference/trial-md-drape-vs-source.png` (clay: `trial-md-drape-clay.png`). Canvas preset,
10 mm particles, 200 frames [measured, `tools/import_md_drape.py` + a measuring pass]:
- Collar: centre back 164.0 cm (cut 161.5). The front corners rose to 162.4/162.9 cm (cut 158.5) and 0% of the
  collar front turns lining-out. In the source the fronts fold back from the collar top to about 146 cm.
- Hem: back 126.5, fronts 130–131 cm; the centre-front corners reach 133–134 cm, 19–20 cm forward of the body axis
  (cut 122.3). The front edges are 4–7 cm apart from 135 to 158 cm. Body gap at 125–150 cm: median 2.1 (fronts),
  3.4 cm (back).
- Twill, denim and quilted knit gave the same shape. Twill crumpled the collar, and the stiffer presets only tip
  the collar corners outward. MD's own snapshots: `Documents\MarvelousDesigner-HelloOwlie\shots\`.
- The probable cause of the lift (not tested): the A-pose arms push the 6 cm-deep drop armholes up, the hem follows,
  and the fronts swing out.

MD and MCP quirks, in the order they bite:
- **The Claude desktop app is MSIX-packaged.** md-mcp, started by it, writes `%LOCALAPPDATA%\marvelous-designer-mcp`
  into the package's private copy (`...\Packages\Claude_*\LocalCache\Local\...`). MD can't see that copy, so every
  mutating tool failed with `FileNotFoundError ... receipt.json.tmp`. Fix used: MD's own Python created
  `operations`, `checkpoints` and `cache\simulation-samples` in the real folder. The server then reads MD's
  receipts through the merged view. A lasting fix: register the server with `MD_MCP_DATA_DIR` set to a folder
  outside AppData.
- The listener speaks one JSON line on 127.0.0.1:7421 (`{"id","method":"execute_python","params":{"code"}}`;
  `result` is read back). A 15-line socket client ran whole build scripts unwrapped, with far less output than
  the MCP tools.
- `import_avatar` refuses on 2025.2 ("OBJ avatar object type mapping requires verification"). `import_api.ImportOBJ`
  with `ImportObjectType=0, scale=1000, axisX/Y/Z=0/1/2` imports the +z HUM_F OBJ (metres) in mm: 1826.7 mm with
  the head. `bAddArrangementPoints=True` generates 78 arrangement points on an OBJ avatar (Body_Front_1..5_L/R,
  Body_Back_Center_1..5, Shoulder, Neck_Collar...).
- `CreatePatternWithPoints` takes mm with y up, and its lines come back in the order given. Type-3 points are cubic
  Bézier handles, so a quadratic's control converts by the 2/3 rule (armhole 18.46 cm, as in the script). MD keeps
  a piece's winding as drawn, and the drape didn't change with it. A pattern drawn in blue in MD's view is the
  selection, not a back face.
- `AddSeamlinePairGroup(pa, la, pb, lb, True, True)` joins start to start. Lines were found by their end
  coordinates and checked with `inspect_sewing`.
- `SetArrangement` on Body_Front_2 / Body_Back_Center_2 put the shell about 2.8 cm under its pattern heights, 5 cm
  off the body. On the back points, pattern +x becomes world −x.
- An exported OBJ's UVs are the pattern coordinates, centred on each piece and scaled 0.0236/mm across and
  0.0474/mm up, so every draped vertex can be traced to its pattern point.
- `fabric_api.ExportFabric` opened an error dialog ("couldn't export to json") and blocked the call until the user
  closed it: don't use it. Fabric physics can't be set through the API, so only presets can be compared.
  `ExportZPrjW(path, False)` saves. `ImportZprj` (ImportZPRJOption, bAppend False) reloads, and it replaces the
  fabric list. `SetCamViewPoint(0..6)` plus `ExportThumbnail3DW` takes view snapshots. CPU, normal quality: 200
  frames in 1.5 s.
- Files (outside the repo): `Documents\MarvelousDesigner-HelloOwlie\` holds `ho_md_lib.py`, `ho_md_build.py` (the
  pattern, seams and placement), `ho-jacket-md-00b-placed-cw.zprj` (placed), `ho-jacket-md-03-cw-V2_Woven_Canvas_1.zprj`
  (draped), `measure-canvas.json`. Workbench copy: `reference/game/workbench/hello-owlie-md.blend`.
  `tools/refpack_clay.py` gained `--clay-cull` for the pink inner copy.
- Status: folded into docs/drape-tools.md (2026-11-30). The route was dropped for Larian's coat, so its open questions are closed
- Correction (same day): the "0% lining-out" figure above came from a broken test, which turned every face away
  from the body before checking it. The re-measure uses each piece's own outer side, judged on its body panel. It
  also gives 0% at the collar front and lapel, so the conclusion stands.
- Follow-up, the collar recut so it can lie flat (the user: "the collar is sitting up, where it should be lying
  flat"). `Documents\MarvelousDesigner-HelloOwlie\ho_md_collar.py` widens the collar's outer edge: the collar side
  edge runs out to x = 12 or 14 cm (it was 10), so the back's outer edge is 24 or 28 cm against the 18 cm neckline.
  It also adds roll lines: on each front from the break (0, 146) to the stand at the collar side, and across the
  back. In canvas, all three variants (A: flare 12, no lines; B: flare 12, stand 2.5, lines; C: flare 14, stand 2,
  lines) **still stand**. The centre-back edge sits at 163.1–164.1 cm and the lapels show 0% lining. Gravity
  doesn't fold a stiff collar by itself, just as with real cloth: the fold has to be pressed in.
- The API can't press it. `CreateInternalShapeWithPoints(piece, pts, False)` draws the line, and its
  `FoldData {iAngle 180, iStrength 5}` appears in ExportPatternJSON. But writing the edited JSON back with
  `pattern_api.ImportPatternJSON` pinned one core, blocked the listener and then crashed MD: don't use it. The
  sewing FoldData has no setter either, and OBJ morph targets aren't offered for garments (Alembic morphs only an
  avatar). Fold Angle and Fold Arrangement are GUI-only in 2025.2. MD's online API docs list 119 calls that
  2025.2 lacks (2026 has partial-edge sewing, `AddSeamlinePairGroupPartial`), but none of them folds cloth or sets
  a fold angle, so upgrading doesn't remove the hand step.
- **Pressed, it lies down.** The user folded variant C's three roll lines once with Fold Arrangement, set them to
  fold angle 360 and strength 50, and saved. The user didn't want this hand step and would rather avoid it next
  time. After 200 more frames in canvas the fold held: centre-back fold at 159.6 cm, outer edge 157.0 (it had
  stood at 164.0). The inner face shows on 94% of the collar fronts and 75% of the lapels (both were 0%). The
  front collar points lie at 151.5–152 cm, 13.5 cm either side of centre. Front edges are 8.4 cm apart at
  155–158 cm. The hem and the body gap didn't change.
  Sheet: `projects/hello-owlie/reference/trial-md-pressed-vs-source.png`; project
  `ho-jacket-md-06-pressed-f200.zprj`.
  Against the source it lies too wide and flat, like a sailor collar across the shoulders: 14 cm flare and a 2 cm
  stand are too much fall. Next: less flare and a taller stand, for a narrower roll.
- Avoiding the hand step: (1) pressing once per design and then changing sizes only with `MovePatternPoint`, which
  should keep the internal lines and their fold data (unverified); (2) doing the drape in Blender's cloth, where
  the starting shape can be built already folded along the roll line. The MD result gives the target numbers.

### 2026-11-30 · Tooling · Marvelous Designer MCP installed (Laboon2501 fork) for the drape stage
After FashionCraft stalled, the user installed Marvelous Designer **2025.2** (Enterprise Network Offline,
2025.2.143; embedded Python 3.11). Chose `Laboon2501/MarvelousDesigner-MCP` (MIT, v0.3.0) over its parent
`ysk424/marvelous-designer-mcp`. Both use the same in-MD Python bridge on 127.0.0.1:7421, but the fork keeps the
MD window responsive between calls (the parent freezes it for the whole session). It also has about 42 tools,
including whole-edge sewing, OBJ avatars with set axes and scale, mesh measurement, checkpoints, operation IDs
for timed-out calls and `doctor`.
- Install: `uv tool install git+https://github.com/Laboon2501/MarvelousDesigner-MCP.git` puts `md-mcp.exe` in
  `~\.local\bin`. Registered like FashionCraft at local scope: `claude mcp add marvelous-designer -s local -e
  MD_MCP_TIMEOUT=600 -e PYTHONUTF8=1 -- ...\md-mcp.exe serve`.
- `md-mcp install-plugin` could not auto-register: `C:\Users\Public\Documents\MarvelousDesigner\Plugins\
  pluginSettings.json` doesn't exist until a plugin is added, and that folder was empty. Manual route: in MD,
  Plugins > Plug-in Manager > +ADD. MD's file picker doesn't show the hidden `AppData` folder, so the plugin folder
  was copied to `C:\Users\Public\Documents\MarvelousDesigner\Plugins\md-mcp\`; the launcher finds `md_addon` next
  to itself, and `data-dir.txt` keeps logs in `%LOCALAPPDATA%`. Pick `...\Plugins\md-mcp\scripts\md_start_listener.py`;
  re-copy after upgrading the package.
- In the user's own PowerShell 7.6, `md-mcp doctor` failed with "uv trampoline failed to canonicalize script
  path"; the same exe ran in Claude Code's shell. Workaround: `& "$env:APPDATA\uv\tools\marvelous-designer-mcp\
  Scripts\python.exe" -m marvelous_designer_mcp doctor`.
  Then Plugins > Plug-in > md_start_listener after every MD start.
- The fork is verified only on MD 2026.0.315. The official API changelog in the docs index (`md-mcp update-docs`,
  670 entries) goes up to 2025.1.201, so the API should exist on 2025.2. Check with `doctor` and
  `inspect_md_api` once the listener runs.
- Known limits (fork README): partial-edge sewing is unverified; `pattern_arrangement` is not a verified
  world-space transform; FBX/AVT avatar import is unverified (use OBJ). A call that opens a modal dialog can
  still hang the bridge.
- Evidence: this session's `md-mcp doctor` and `update-docs` output; the fork's README (read 2026-11-30)
- Connected 2026-11-30: `doctor` reports the listener ping, the scene read (MD 2025.2.143, embedded Python 3.11.8)
  and "runtime API: OK". Compatibility shows "UNVERIFIED" only because of the version difference. The window stayed
  responsive with the listener on.
- Status: folded into docs/drape-tools.md (2026-11-30)

### 2026-11-30 · Tooling · FashionCraft 0.2.5 on HUM_F: the body drapes, the sleeves don't start; trial stopped
The Hello Owlie jacket pattern (`tools/drape_hello_owlie_jacket.py` sizes) went into FashionCraft through its MCP
server. Back and two fronts, each running up into the 6 cm funnel collar, were cut from corner points, then
`bend_segment` curved the armholes (-2.15 front, -1.97 back [measured off the trial's Béziers]), the collar top
(+0.48) and the sleeve cap (+1.08, cap 18.9 cm on an 18.3/18.4 cm armhole). Side, shoulder and collar-side seams
were sewn, fronts open. What worked, and the quirks, in the order they bite:
- The avatar must face +z. A HUM_F OBJ written with Blender's default axes faces -z, and FashionCraft's front
  view, anchors and `set_sleeve` then put the jacket's front on her back. A good avatar is Blender (x, z, y), faces
  reversed, which keeps x as the wearer's left (`Documents\FashionCraft\HUM_F_rest_front_plusZ.obj`, body vertices
  within 1 µm of the workbench, with a head [measured]). Agents can't import an avatar: the user does it
  (File > Import avatar). Mapping back to Blender: (X, Y, Z) → (X, Z, Y), in metres.
- `create_piece` renumbers the outline: edge_1 starts at the topmost point, not the first one given. Read
  `piece_detail` before bending or sewing.
- The GPU solver exploded every piece into spikes within a second (strain over 7,000%), even plain cotton and even
  a sleeve whose seam started closed. CPU (`simulation_settings gpu=false`) draped the same garment cleanly.
- With the CPU solver the shell (fronts, back, collar) hung from the shoulders and its side, shoulder and collar
  seams closed. The fronts swung wide open and the collar fell flat, in light cotton (no fit read yet).
- Sleeves never started round the arm. `set_sleeve` and FashionCraft's own `draft_garment shirt` both refuse on
  this avatar ("The sleeves cannot start clear of this avatar's arms"), in rest pose, in the preset T-pose and with
  the upper arms raised 25° by `pose_joints`. On the -z avatar it "worked" but wrapped the tube in front of the arm.
  Shells placed with `place_piece` on `upper-arm-*-outer` lie over the arm, and the sleeve slid off behind it
  before the underarm seam closed. `place_piece` maps the board's top toward the hand there: turn the sleeve 180° on
  the board first.
- State goes bad after pose changes: pieces switched off (`pattern.deactivate`) can't be switched back on ("OGC
  initial intersection", the same face pair wherever the pieces are moved), and `garment.reset_2d` refuses (pinned
  positions). Only reopening a saved project (the user's job) clears it. Save before every pose change.
- `place_piece` on a switched-off piece always passes its start check, because switched-off cloth isn't checked.
The user stopped the trial at that point (2026-11-30), so there is no drape, export or comparison sheet. Projects:
`Documents\FashionCraft\hello-owlie-jacket-fc-trial.json` (on the -z avatar) and `-v2.json` (+z avatar, sleeves
as shells). If it is tried again: reopen v2, keep the pose at rest, CPU, gravity 0 until the seams close, then
gravity on; drape the body and collar without sleeves first, since that answers the collar question.
- Evidence: this session's FashionCraft check results (seam gaps 101 mm at the back armholes with the twisted
  sleeves; 12 of 12 seams open, strain 7,559% on GPU; 6 of 12 closed on CPU in 30 s)
- Status: folded into docs/drape-tools.md (2026-11-30)

### 2026-11-30 · Tooling · Pattern-and-drape in Blender's own cloth: first try crumpled; FashionCraft added for this stage
`tools/drape_hello_owlie_jacket.py` cuts the Hello Owlie jacket as flat panels (back and fronts with the funnel collar
cut in one, drop-shoulder sleeves, rib cuffs and hem band: `projects/hello-owlie/reference/trial-drape-pattern.png`),
places them round HUM_F by a harmonic map in cylinder coordinates, and sews them with Blender's sewing springs, the
pattern as the cloth's rest shape key. Run 1 (90 frames, 51 s) came out crumpled
(`projects/hello-owlie/reference/trial-drape-roll0.png`, `projects/hello-owlie-jacket/review/drape-trial-roll0.json`):
3,899 vertices (too coarse: the hex fill kept too few interior points), compression down to -91% (the first placement
squashed the panels and the solver never recovered), seams up to 50 mm open, the collar pulled up to 175 cm along the
neck stand-in. The placement, not the pattern, failed. The user then installed FashionCraft (MIT, local, v0.2.5 alpha:
2D pattern, sewing, GPU drape, OBJ/GLB export, avatars from OBJ/GLB) and asked for its MCP server; added at local scope
(`claude mcp add fashioncraft -- ...\FashionCraft\fashioncraft-cli.exe mcp`). Its tools need the window open and
Settings > AI agents switched on; a session started before the add doesn't see them.
- Evidence: the files above; FashionCraft docs `docs/agents.md` in its repo (read 2026-11-30)
- Status: folded into docs/drape-tools.md (2026-11-30)

### 2026-11-30 · Reference · The picture is the garment worn; read construction from it, not surfaces
From a garment-reconstruction research report the user supplied (`garment-reconstruction-deep-research-report.md`,
their Downloads; citations unverified) and the user's diagnosis of the Hello Owlie collar: "you are looking at the
collar as this attachment to the jacket where in reality it's simply part of the structure / cut of the jacket and
it's folded open." A garment has three states: as cut (panels, seams), as made (rest pose on the body) and as seen
(posed, pulled, lit). Read only design facts from the picture; sort its lines (seam, built-in fold, pose fold,
silhouette, shading); rate each feature by evidence; work coarse to fine. Left out: the ML systems, image-to-3D
services, paid pattern tools, the optimiser maths. Next: a pattern-and-drape trial on the jacket.
- Evidence: this conversation; the jacket entry below
- Status: folded into `.claude/skills/bg3-outfit-blender/SKILL.md` (Lessons), `references/modelling.md` (First:
  what object is it?), `references/reference-matching.md` §1, `references/folds.md`, `references/failure-modes.md`
  ("Reading a reference"), `docs/reference-pack-workflow.md` step 1 (2026-11-30)

### 2026-11-29 · Modelling · A padded jacket: three tubes joined, panels taut in profile, the collar its own cloth carried up
Hello Owlie's open bomber (`tools/create_hello_owlie_jacket.py`). The body tube (the crop top's method, 14 mm off the
skin) and a `Limb` tube per arm are joined by a voxel union (5 mm), smoothed, cut by planes (hem, neck, wrists, two
leaning front edges), thinned to 14,000 triangles and given its lining inward. What the user corrected:
- "the type of material in these jackets will be rather thick and shouldn't flow over the bust ... it should rather
  puff out a bit": each column from hem to shoulder is the upper hull of radius against height, plus 7 mm at mid
  height [mine]. A relaxed tube alone still dips in above and under the bust.
- "you're making it [the collar] a separate thing when in reality is integrated into the jacket itself, as the collar
  splays open": the shell's own neck edge is carried up row by row to a top oval, before the thickness, so lining and
  front edges run through it; it shortens to nothing at each front end. Meet the top oval by LENGTH along it: by angle
  round the neck the tops bunched where the neck edge runs along the shoulder (34 crossings).
- Traps: a sleeve must start from a true ring 5 cm down the arm, carried back into the body, or the union tears at
  the armhole; the body tube closes to a point above the hem at mid-back, so carry the band's ring down as a second
  closed piece; along a cut edge, offset the lining in the cut's own plane or it folds over the closing strip.
- Evidence: `projects/hello-owlie/reference/trial-jacket-clay.png`, `projects/hello-owlie-jacket/review/stage3-jacket.json`
- Status: nothing to fold: that jacket was replaced by one cut from Larian's coat, and its method (tubes joined by a union) is not one to repeat (2026-11-30)

### 2026-11-29 · Modelling · Measure the body's foot before trusting a painted boot's length
Hello Owlie's padded boot, built at the painted length, ended 0.5 cm in front of the body's toes (foot 24.8 cm: toe
14.6 forward, heel 10.3 back; boot upper 15.1 / 12.1). The user saw it in clay: "the foot looks rather short. does
the model's foot comfortably sit inside the boot?" Lengthened 2.5 cm [mine] to 3.0 cm of room; to be judged in game.
- Evidence: `tools/create_hello_owlie_boots.py` (`KEYS["front"]`), `projects/hello-owlie/reference/trial-boots-toe.png`
- Status: folded into the skill's references/footwear.md §2 (2026-11-30)

### 2026-11-29 · Modelling · A patch cut from artwork alpha needs a blurred field; hanging hardware on a taut line
- `tools/ho_patch.py` cuts a raised patch to a drawing's outline. Alpha is nearly on or off, so a cell-by-cell cut
  lands half way along every edge: a staircase. Blurred over about three cells, the half-level line is the outline.
  In the mirror-handed workbench a picture seen from the front has right = +x and out = +y (a first boot patch landed
  on the heel).
- Garters (`tools/create_hello_owlie_garters.py`): the strap is the upper hull of what it must clear between its two
  ends (taut), and rings and hearts are rigid pieces set in that line's frame. Raise a ring over a band by the limb's
  taper across the ring's height, not by a fixed gap.
- The user, 2026-11-29: anything that sits out "has real depth and not 'painted on' look" (eyelets became raised
  rings, quilting is shape, zip teeth are blocks).
- Evidence: `projects/hello-owlie/reference/trial-garters-clay.png`, `trial-crop-top-clay.png`
- Status: folded into the skill's references/garment-details.md §4 (2026-11-30); real depth was already in SKILL.md

### 2026-11-29 · Packaging · A collection mod reuses each outfit's own item identities
The user wants a second mod gathering every released outfit, for players who don't want to add each outfit mod
on its own. A `collection.json` lists outfit bundles; the builder merges them and gives the chest one container
of the collection's own, which holds each outfit's bag. The user chose "Same items": stats names, template UUIDs,
bag templates and handles carry over unchanged, so a save keeps its items when a player switches between the
collection and the single mods. Installing both is harmless at the same version (the lower mod in the load order
wins), but an older single mod can override newer art, and the player gets each outfit's bag twice. The listing
should say to use one or the other. First build: 5 outfits, 16 items, 5 bags, 250 MB [measured].
- Evidence: [collection.json](../projects/outfit-pack/collection.json), `load_collection` and
  `collection_treasure` in [bundle.py](../bg3outfits/bundle.py), three `test_collection_*` tests
- Status: folded into docs/windows-workflow.md (the collection paragraphs under the bundle section; "Publish through the Larian Toolkit"; the Nexus section) (2026-12-01). Named "djgLXXII Outfit Pack" (project outfit-pack) on 2026-12-01; it goes to mod.io and NexusMods, and Nexus gets only the pack; Toolkit identity `OutfitPack_d75db774-a05e-0415-ab40-570968b1eae2`

### 2026-11-29 · Reference · A pack with an optional layer: paint the outfit with and without it, and fix the mascot count in words
Hello Owlie's source wears an open jacket over the top. Each view was painted twice, without the jacket and with
it (front, back, both sides: 9 pictures, $1.08 of the $10 cap), so the top's straps, sides and back are seen and
not guessed. No height marks were sent; the approved front and back as extra images kept the heights. The source's
dozen mascots came down to the three the user asked for by naming the places and saying "exactly" and "NO mascots
anywhere on the jacket". Faults seen: sleeve colours differ arm to arm and view to view; a flat patch is painted
as a thick disc edge-on in side views; small rips come out as star marks.
- Evidence: `projects/hello-owlie/reference/pack/objects.md`, sheets `projects/hello-owlie/reference/trial-*.png`,
  prompts in `reference/game/hello-owlie/refpack/prompts/`
- Status: folded into docs/reference-pack-workflow.md (step 3) (2026-11-30)

### 2026-11-29 · Tooling · Make 4K BG3 window captures DPI-aware
The BG3 MCP screenshot helper's 960 × 540 preview showed only the upper-left quarter of this 4K client. A native
capture set per-monitor DPI awareness before reading the window bounds and recovered the full 3840 × 2160 frame.
The MCP party query still confirmed the selected character by name.
- Evidence: [Shyndra Starchant turnaround capture notes](../projects/mosh-pit/art/promo/MoshPitOutfit-ShyndraStarchant-360-Tpose-prompt.md#input-order)
- Status: folded into `docs/screenshot-turnaround-workflow.md` §1 (2026-11-29)

### 2026-11-29 · Toolkit and release · A thumbnail with no chained edits: one paint pass over a render, the rest by script
The user's trouble with image-model thumbnails was degradation over many edits. Mosh Pit's cover avoids edits
altogether. Minthara was rendered in Blender wearing the real outfit (her head, hair and presets from the game; the
`bg3-character-render` skill's scripts took a new character with three ids and three preset ids). One API call
painted that render as key art with a camp behind her ($0.13 for two variants; both kept all five badges, the four
buckles a boot and the glove's side). The cover was then assembled by script on Derethee's cover as the plate.
- Poses: a world idle made for the character (`ELF_F_Rig_WRLD_DFLT_CUST_Minthara_Annoyed_01`) has more attitude than
  the camp idle, but looks at the floor throughout; the head was turned to the camp idle's about its own joint.
  Larian's key-art pose (`KeyArt_ELF_F_Rig_Minthara_Pose_A`) is a weapon swing and hides the outfit.
- "Pale warm-white hair" came back blonde in both variants; a script took the hair's saturation out. Say "white".
- Clearing a plate's lettering with a darkest-neighbour fill left ghosts; painting the band new did not.
- The docs said never to send a companion render to the image model; the user chose this route, so the rule now says
  it is theirs to choose.
- Evidence: `tools/compose_mosh_pit_thumbnail.py`, `projects/mosh-pit/thumbnail-brief.md`,
  `reference/game/minthara-promo/` (local: `prep_minthara.py`, `render_minthara.py`), `docs/modio-thumbnail-template.md`
  ("Assembled by script"). The user's verdict on the cover is pending.
- The user rejected the Minthara cover ("no I don't like that", no reason given) and supplied an in-game screenshot of
  their own drow in the outfit. The same single paint pass over the screenshot kept her face, pose and every piece in
  both variants; only the painting changed, the script reran. A screenshot of the real thing is the better reference.
- Status: folded into the skill's references/release.md §1 ("A cover with no chained edits"), docs/modio-thumbnail-template.md ("Assembled by script"), the bg3-character-render skill's SKILL.md (stage 4, poses) and references/character-data.md §1 (2026-11-29); the cover is published

### 2026-11-29 · UVs · A badge patch on an item textured by place needs only its lettering mapped back
Mosh Pit's belt takes the maker's badge beside its centre-back loop: the loop (18 mm wide) covers the back middle, so
check the loops before choosing the place. The belt's leather, stitching and wear are all read by position in the
world, so moving the patch to free room at 10 texels a mm changed nothing but its sharpness; only the lettering's
coordinates go back through the recorded move. Pick the patch by whole stations along the belt, not by a window in
x: the belt is a cone there and a window cut the rows raggedly (50 faces, not a multiple of 4).
- Evidence: `tools/uv_mosh_pit.py --badge`, `tools/texture_mosh_pit.py` ("the maker's badge"),
  `projects/mosh-pit/review/stage5-uv-top.json` ("badge"), `docs/validation.md` (Mosh Pit, 1.0.0.9).
- Status: folded into the skill's references/uv-layout.md ("Adding a part to a finished item") and shared/badge/README.md (2026-11-29); passed in game 1.0.0.12

### 2026-11-29 · Textures · Frayed edges from a painted strip on green
The user found the script-drawn thread cards the one thing that looked "a bit odd" in game (1.0.0.5). Variant:
the image model paints a length of the frayed edge (12 cm of denim hem, 6 cm of the top's cut edge; cloth along
the top, threads hanging, everything else pure green), and the strip is laid along the cards at its own scale,
mirrored tile after tile, green keyed out. The strips came back level and clean at the first call ($0.05 each).
Threads far paler than their cloth cannot be reached inside the cloth's dye: at full tone the denim fringe came
out teal. Past the cut they take the cream channel, with the picture's own colour as a cast.
- Evidence: `tools/texture_mosh_pit.py` (`cards_painted`, `--fray=painted`), `projects/mosh-pit/review/stage6-fray-ab.png`;
  1.0.0.6 installed, the drawn version kept in `reference/game/mosh-pit/fray-drawn/`. The user's verdict pending.
- Status: folded into the skill's references/painted-textures.md ("4. Frayed edges from a painted strip") and references/failure-modes.md (2026-11-29); passed in game 1.0.0.7

### 2026-11-29 · Export · A face with a corner on a straight edge must be triangles in the model
The boot tread's end walls were five-sided faces with one corner on the straight edge between two others. The
model's own checks passed (0 crossings); the exporter's split of the 78 faces made 59 zero-area triangles, 27
faces with no UV area and 4 crossings, and the export refused. Fanned from that corner as three triangles in the
create script: 0 of each. Run the export once at stage 3 on any piece with faces of more than four corners.
Also: a cast buckle builder is in `tools/mp_objlib.py` (`cast_buckle`); the user wants every metal buckle cast,
not a frame of flat bars.
- Evidence: `tools/create_mosh_pit_boots.py` (`end_wall`), `projects/mosh-pit-boots/review/export-check.json`,
  build 1.0.0.5 installed 2026-11-29 (not yet seen in game).
- Status: folded into the skill's references/modelling.md ("Traps when placing on a surface grid") and references/failure-modes.md (2026-11-29)

### 2026-11-29 · Textures · Painted wear on a whole outfit: one set of views a material, and what it cannot do
The paint-over method ran on three materials: denim (shorts, front and back), the top's cloth (front and back) and
the boots' leather (four sides), each view 1536 x 1152 at 2.4 px/mm, $0.07. One function reads them all back:
per set, the material, a test for which render pixels are that material, and the views (angle, centre height).
A second pass asked for "full strength, as distressed as image 2 and no tamer" and "no new rips, holes, patches"
came back stronger and added nothing. Still tamer than a painted source: the model keeps a render's evenness.
Thread cards drawn one straight thread a cell read as a comb; a lean, a waver and a taper per thread, checked
across neighbouring cells, read as fray. A cast buckle is a bar of oval section swept round a rounded rectangle
with small dents, not a frame of flat bars: the user called the flat one "too perfect".
Open: a thin pale line along the top's cut edges in the Cycles preview; halving the turned edge's tone did not
remove it, so it is not the tone. Judge it in game before chasing it.
- Evidence: `tools/texture_mosh_pit.py` (`PAINT_SETS`, `cards`), `tools/create_mosh_pit_shorts_details.py` (the buckle),
  `projects/mosh-pit/review/stage6-textures-v4.png`, `reference/game/mosh-pit/refpack/calls.jsonl` ($2.09 of $10).
- Status: folded into the skill's references/painted-textures.md ("2. Painted wear") and references/modelling.md (cast hardware) (2026-11-29); the pale line was not seen in game

### 2026-11-29 · Modelling · A surface lookup must step in the surface's own units; a block of cells must clear the hole in every column
The shorts' shell is addressed by (u, v): u in mm round the waist edge, v in mm down each column. Across the seat
14 units of u span 108 mm, so a nearest-point search that took a unit for a millimetre put a rip's outline 44 mm
off and its frame folded (388 crossings). Scale each step by the surface's length per unit: 3 mm off, 0 crossings.
Rows also sit at different v from column to column on a bulge: choose the cells to cut from every column the hole
spans, not the middle one. The front pieces were placed with the old search and approved, so they keep it.
A hole through a patch laid on the cloth (a pocket) is cut in both: the patch's cells out, a frame to a slightly
larger hole, its edge turned in. In the texture, such a rim is not an outline: no stitching round it, frayed pale.
- Evidence: `tools/create_mosh_pit_shorts_details.py` (`uv_near`, `tear`, `BACK_RIPS`), `tools/texture_mosh_pit.py` (tears),
  `projects/mosh-pit/review/stage6-textures-v3.png`. Workbench backup `mosh-pit-pre-back-rips.blend`.
- Status: folded into the skill's references/modelling.md ("Traps when placing on a surface grid") and references/failure-modes.md (2026-11-29)

### 2026-11-29 · Textures · Painted wear: the image model paints over a flat render, and the change is read back
A flat-colour render of the shorts (emission only, front and back, 2.4 px/mm) went to the image model with the
source crop and "paint-over, keep every outline". Both paintings kept the outlines to the pixel scale that
matters: the change could be read back per pixel (painting blurred 0.4 mm over the render's 2.5 mm local mean,
only where the render shows denim, each texel from the view it faces). Blurring both by 2.5 mm lost the scratches
and whiskers. Fading also needs colour: a cast toward grey at the same brightness (lum(dye) / dye), or pale wear
stays blue. The model adds things: two rips on the back pockets that are not in the mesh came back as paint.
Emblem artwork the same way: one flat, straight-on picture a button, laid on the disc by position; symbols too
small to read in the source are the model's own. Cost: $0.07 a painting, $0.06 an emblem.
- Evidence: `tools/texture_mosh_pit.py` ("painted wear"), `projects/mosh-pit/review/stage6-wear-ab.png`,
  `reference/game/mosh-pit/refpack/prompts/wear-shorts-*.txt`. Preview only; the user's verdict pending.
- Status: folded into the skill's references/painted-textures.md ("2. Painted wear", "3. Artwork") and docs/reference-pack-workflow.md ("What the image model is for") (2026-11-29)

### 2026-11-29 · Textures · Material swatches from the image model, read in world space
Four flat swatches painted from the source picture (denim, leather, cotton, the top's cloth; 1024 px, asked for at
20 cm a frame) carry a whole outfit's materials. Each is flattened (slow drift divided out), cross-faded at its
edges to tile, and read from three sides in world space, so the weave runs up and down and carries across UV
seams. The swatch gives tone, a colour shift held to ±12% [mine] inside the dye, and relief. Its relief has to be
small: 0.09 mm a standard deviation tilted the leather's normals 12°; 0.03 mm gives 4°. Stitching, seams, edge
wear and see-through thread cards still come from the mesh. A full item at 4096 runs in about 40 s.
Also: a face attribute written before a weld can come back all 0 (MP_Emblem); find the part by position.
- Evidence: `tools/texture_mosh_pit.py`, `projects/mosh-pit/review/stage6-texture-*.json`,
  `projects/mosh-pit/review/stage6-textures-v1.png`. Preview only; not yet seen in game.
- Status: folded into the skill's references/painted-textures.md ("1. Material swatches"), references/texturing.md ("Sources") and references/failure-modes.md (2026-11-29)

### 2026-11-29 · Modelling · Weld a piece built face by face, and count its islands
Pieces built from helpers that give every face its own corners (a `quad`, a `slab`) came out unjoined: the Mosh Pit
belt unwrapped as 1,130 islands, and straps, pockets and boots had shaded face by face in every clay render, which
read as "faceted" before anyone knew why. Welding by position (1 micrometre) and marking the hard edges by angle gave
3 islands and smooth pieces. Crossing checks hide the fault, because they treat faces at one place as neighbours.
- Evidence: `tools/mp_objlib.py` (`weld`); `docs/reference-pack-workflow.md` trial log (stage 5)
- Status: folded into the skill's references/modelling.md ("Checks after every rebuild", connected parts) and references/failure-modes.md (2026-11-29)

### 2026-11-29 · Modelling · A worn band must not inherit the body's facets
Bands built on the convex hull of rays to the body came out many-sided, because the game's body is (about two dozen
flat faces round a thigh); the user saw it at once ("not circular but are polygonal"). Low-pass the taut outline round
the limb (8 harmonics) and move it out by its worst shortfall (under 2 mm): a smooth oval that still clears the skin.
The same applies to anything laid on the body by rays or nearest points: smooth the piece's own curve, then check it
against the true skin.
- Evidence: `tools/mp_objlib.py` (`Limb.ring`); `projects/mosh-pit/reference/trial-wraps-round.png`
- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit", stage 1, stage 3 gate), references/modelling.md ("First: what object is it?") part 4 and references/failure-modes.md (2026-11-29)

### 2026-11-29 · Method · How every garment is built from now on (the user: "record these learnings. this is important")
One day on the Mosh Pit Outfit replaced the way pieces are made. The rules, each from the user's own correction, with
the evidence in `docs/reference-pack-workflow.md` (rules and trial log):
1. **Intake is an object inventory agreed with the user**: every thing to construct, the object it is, seen or
   invented, which item (`projects/<slug>/reference/pack/objects.md`).
2. **Name the 3D object first; never wrap view heights round a body.** A leg opening, a waist, a hem, a neckline, an
   armhole are a tube cut by a flat cut: three numbers, fitted to the pictures, the misfit reported.
3. **A separate thing is made separately, then put on**: "an object is a separate thing that exists outside of the
   other thing it gets worn with". The belt is a flat strap 917 mm long, then worn; the emblems are discs, then pinned.
   Show the piece as made, with a ruler, beside the worn view.
4. **Cloth hangs; it does not stick to the skin.** "some outfits yes the material can be skin tight, like the leotard.
   but most clothing will hang." Build the whole tube first, closed even where a limb leaves the body, taut across
   hollows; then cut the openings. Thick cloth shows no nipple outlines.
5. **The reference is a guide, not a template.** The design must match; exact edge positions give way to a sound
   object.
6. **Measure an object's own property on the built mesh before calling it right** (a belt's width and flatness, an
   edge's turns and bend); never from a chart or by eye.
- Evidence: `tools/create_mosh_pit_cutoffs.py`, `create_mosh_pit_shorts_details.py`, `create_mosh_pit_crop_top.py`,
  `tools/refpack_*.py`; the entries below dated 2026-11-29
- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit", stage 1, stage 3 gate), references/modelling.md ("First: what object is it?"), references/close-fitting.md, trousers.md, accessories.md, footwear.md, reference-matching.md and failure-modes.md (2026-11-29)

### 2026-11-29 · Toolkit and release · Sync the Toolkit with every test build of a published mod
Once a mod has a Toolkit identity, `outfit.py deploy` and the Toolkit workspace drift apart: the deployed test pak
holds the new build, the workspace the last sync. Publish Local packs the workspace and writes over the deployed pak
of the same name. The user ran it after testing Aerobics 1.0.0.27 (deployed, never synced) and got the 2026-11-25
content as 1.0.0.26, with the tested work gone from the Mods folder. Sync (`outfit.py toolkit <slug> --apply`, game
and Toolkit closed) in the same step as each deploy of a published mod, so a Publish Local always packs what was
tested; `references/release.md` §3 says the Publish Local pak is what gets tested, which the deploy habit skipped.
- Evidence: `docs/validation.md`, "Aerobics Instructor Outfit in game, 1.0.0.26 and 1.0.0.27"
- Status: folded into the skill's references/release.md §3, SKILL.md ("Working with the user") and references/failure-modes.md (2026-11-29)

### 2026-11-29 · Modelling · A belt is a flat band; make the edge it hangs from a flat cut first
The rebuilt Mosh Pit belt ran a fixed distance under a waist edge that was still a traced curve, so it arced and
looked uneven; the user: "What is a belt? Its an elliptical cylindrical band." The reference's belt top fitted one
tilted plane to within 2 mm (112.2 / 114.1 / 115.7 cm front, sides, back). With the waist edge made that plane, the
same band is flat and even. Before fitting a curve to an edge, test the readings against a plane.
The user then had the whole outfit restarted with this method; the first build is shelved, not deleted
(`tools/deprecated/mosh-pit-v1/README.md`). Skill pointers to its scripts need correcting at the next fold.
- Evidence: `tools/create_mosh_pit_cutoffs.py` (`WAIST_PLANE`); `docs/reference-pack-workflow.md` trial log
- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit", stage 1, stage 3 gate), references/modelling.md ("First: what object is it?") parts 1-2, references/trousers.md and failure-modes.md (2026-11-29); the skill's pointers to the shelved first-build scripts are still to correct

### 2026-11-29 · Textures · A pressed badge on a near-white part: choose its darkening as built
Sock Hop's badge finish (letters 0.20 darker) was on black. On the Aerobics belt's white keeper the same 0.20 drew the
letters at 0.90 of the face as the game reads the BM (linear), and they all but vanished in the as-built render; the
approved preview had shown them at 0.79. Darker 0.40 gives 0.79 as built (1 - 0.79 ** 2.2). On a light part, measure
the letters-to-face ratio on the `--as-built` preview albedo against the look the user approved, not the BM.
Reshaping a piece also moves the BM's AO round it: check a re-texture's changed texels by 3D position before calling
the rest unchanged.
- Evidence: `projects/aerobics/review/stage1-plan.md` §27; `keeper-badge-finishes.png` (A: 0.79) [measured];
  `stage6-keeper-badge.png`
- Status: folded into the skill's references/texturing.md §2 (the maker's badge), references/uv-layout.md ("Adding a part to a finished item": the AO moves) and references/failure-modes.md (2026-11-29)

### 2026-11-29 · UVs · Add a piece to a finished atlas without moving the rest
`tools/uv_aerobics_keeper.py` rasterises every other piece's UV triangles into a 2048 grid, dilates it by the
margin, and places the new piece's islands first-fit (with a quarter turn when the box won't fit) at their groups'
absolute densities. Every other island keeps its UVs, so the re-texture left NM, PM and MSK identical on all their
texels. Like Sock Hop's `--badge` and `--scarf`, but for a whole reshaped piece. Blender's Python has no PIL: rasterise
with numpy (barycentric test per triangle, integral-image dilation).
- Evidence: `projects/aerobics/review/stage5-uv.json` (fill 41.3 to 45.2%, gate clean), plan §27
- Status: folded into the skill's references/uv-layout.md ("Adding a part to a finished item") (2026-11-29)

### 2026-11-29 · Modelling · Name the 3D object first: a cut-off leg is a tube cut by a plane
Four ways of wrapping picture heights round the Mosh Pit thigh (front and back keys by x, a curve by angle, a
single-peaked smoothing, a drawn two-sweep arc) each left something the user saw at once: a dip at the side, lobes at
the back, an upward sweep in front. Their correction: "What are shorts? They are pant legs that are cut off ... You
need to create the shorts as 3D first and then adjust to fit our 3D model." Defined as one plane through the leg's
tube (three numbers), the hem is straight-with-an-arch in front, straight-with-a-sag behind and a diagonal from the
side, all from one object, at 0.94 cm rms from the pictures. Before measuring any edge, say what object makes it. The user then made it the rule for every piece: "this is how
EVERYTHING should be built. Look at a 3D model of the thing you're trying to dress first."
- Evidence: `tools/refpack_hem_keys.py` (order -2), `tools/create_mosh_pit_cutoffs.py` (`PACK_HEM["plane"]`);
  `docs/reference-pack-workflow.md` trial log; `projects/mosh-pit/reference/trial-shorts-clay.png`
- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit", stage 1, stage 3 gate), references/modelling.md ("First: what object is it?") part 1 and references/trousers.md (2026-11-29)

### 2026-11-29 · Modelling · Draw an edge with a few numbers and fit them; never smooth a trace into an edge
The Mosh Pit shorts' hem was traced from pictures, joined and smoothed three ways, and each time the user saw kinks,
lobes or "straight lines". A hem defined as one high point, one low point and an ease between them each way round
(six numbers, least squares against the trace) fitted the same data to 0.44 cm and gave a single arc at once: the
built edge bends 0-0.9 mm per 10 mm along the back. The user's own picture of it was a GIMP path with a few handles.
An edge is a design curve; measurements choose its parameters. Check the built edge's bend along its length.
- Evidence: `tools/refpack_hem_keys.py` (order -1); `docs/reference-pack-workflow.md` trial log;
  `projects/mosh-pit/reference/trial-shorts-clay.png`
- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit", stage 1, stage 3 gate), references/modelling.md ("First: what object is it?") part 1 (2026-11-29)

### 2026-11-29 · Modelling · An edge curve gets one high and one low point, and a test that counts its turns
After the hem was read by angle, the clay render still showed a lobe under each cheek: the curve had a 1 cm bump at
the inner thigh, fitted from edge-on readings across a stretch no view sees. The user: "Once again we get these odd
kinks and warps along the edge". A closed hem is unimodal; anything fitted to it must be forced to be (drop readings
no view sees squarely, bridge straight, fill extra bumps), and the built edge must be tested as each view shows it,
by counting turns of 3 mm or more. Don't call an edge smooth from a chart: run the turn count on the built mesh.
- Evidence: `tools/refpack_hem_keys.py` (order 0), `tools/refpack_hem_check.py`; `docs/reference-pack-workflow.md`
  trial log; `projects/mosh-pit/reference/trial-shorts-clay.png`
- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit", stage 1, stage 3 gate), references/modelling.md ("First: what object is it?") parts 1 and 5 and references/failure-modes.md (2026-11-29)

### 2026-11-29 · Toolkit and release · Use two references when a set gets separate icons
The finished Aerobics set icon supplied the pink terry and lighting for the separate bands. Each isolated
game render supplied the shape and camera. Compare all three at 64 px to check that the oval, the pair
of tubes and the combined set read as separate items.
- Evidence: [Terry Headband and Terry Wristbands icons](../projects/aerobics/review/icon-validation.md#terry-headband-and-terry-wristbands)
- Status: folded into the skill's references/release.md §1 (2026-11-29)

### 2026-11-29 · Modelling · A hem round a leg is read by angle; front and back keys by x kink at the side
The Mosh Pit shorts generator took its hem as front and back outlines by |x| and blended them by the ray's direction.
Near the outer side many angles share one |x|, so a smooth measured curve (100.0 cm on the front-outer thigh, 95.2 on
the back-outer, both at |x| 175 mm) became a 4 cm drop within a few centimetres of arc: the dip the user circled, and
the likely source of the side kinks in every earlier hem (turnaround, Sugewa, back-arc candidates). Read by angle
about the leg's centre, the same curve runs as one diagonal.
- Evidence: `tools/create_mosh_pit_cutoffs.py` (`--hem=pack`, `PACK_HEM`, `hem_solve`); `tools/refpack_hem_keys.py`;
  `projects/mosh-pit/reference/trial-blockout-over-views.png`
- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit", stage 1, stage 3 gate), references/modelling.md ("First: what object is it?") part 1 and references/failure-modes.md (2026-11-29)

### 2026-11-29 · Reference · A masked image-model edit repaints the whole picture; fix colour faults by script
Asked to change only what shows through two rips (a mask over them, low complexity), Sunburst repainted the whole
pair of shorts and kept the fault. For a fault that is only a colour, recolour the pixels by script and leave the
rest byte for byte; keep model remakes for faults of shape, and re-measure the whole view after one.
- Evidence: `docs/reference-pack-workflow.md` trial log; `tools/refpack_recolour.py`;
  `projects/mosh-pit/reference/trial-front-rips-fix.png`
- Status: folded into the skill's references/reference-matching.md (opening) and docs/reference-pack-workflow.md (2026-11-29)

### 2026-11-29 · Export · Splitting an item can leave a piece on one bone
Selling the Aerobics headband on its own (beside the headband-and-wristbands set) left a mesh whose every vertex
follows `Head_M`. Joined to the wristbands it had been safe; alone, the builder refused it ("Divine drops its
weights"). The export now gives one inner-face vertex at the back of the head 2/255 of `Neck_M`, as on the Y2K
lenses: it strays at most 0.9 mm in a 60° head turn, between the band and the skull. When a piece leaves a joined
item, check its bones again. The wristbands, on the forearm and wrist bones, needed nothing.
- Evidence: `tools/export_aerobics.py` (`SECOND_BONE`); build 1.0.0.26, the headband GR2 skinned (flags 16, bones
  `Neck_M`, `Head_M`); `projects/aerobics/review/stage1-plan.md` §26
- Status: folded into the skill's references/skinning.md ("Rigid items") and references/failure-modes.md (2026-11-29)

### 2026-11-29 · Reference · Trace a hem by climbing from bare skin, and test a join round the limb, not view by view
Tracing the painted Mosh Pit shorts by colour ("lowest blue pixel in the column") jumped by centimetres on rips,
stitching and pockets, and a windowed reading reported a 3 cm drop at the side seam that wasn't there: the views
agree within 1 cm at the outline. Climbing each column from bare skin to the first 6 mm of cloth (cream skipped, for
a pocket bag) gives a steady trace. Whether front and back "marry" can't be read from two views side by side: map
each view's trace onto the limb's outline cut from the body, weight each by how squarely it faces the surface, and
look at the one curve and where two views disagree.
- Evidence: `tools/refpack_hem.py`, `tools/refpack_hem3d.py`; `docs/reference-pack-workflow.md` trial log;
  `projects/mosh-pit/reference/trial-hem-round-thigh.png`
- Status: folded into docs/reference-pack-workflow.md (trial log, the tools' docstrings) and the skill's references/modelling.md ("First: what object is it?", part 1: a trace is evidence, the edge is an object) (2026-11-29)

### 2026-11-29 · Reference · New reference-pack process on trial: the picture first, numbers measured from it
The user gave Claude direct access to an image model (OpenAI, `gpt-image-2.6-sunburst` and `-flare`, cap $10 an
outfit) and asked for a process from one front-only source image to everything Blender needs for Body Type 1, written
down so it isn't lost: "the old brief we used will be deprecated if this proves successful". The process: front view
painted on our own body render and approved first; side and back pinned to the front's heights; the back offered as
options for the user to pick; every edge traced and compared by script; a rough 3D block-out for what outlines can't
show; edge table, fit diagram and target curves written from the traces; one audit sheet approved before modelling.
- Evidence: `docs/reference-pack-workflow.md` (steps, setup, open questions, trial log)
- Status: folded into the skill's SKILL.md (stage 1, References) and references/reference-matching.md; adopted by the user 2026-11-29 ("I agree with our new process and will plan to use this going forward"); docs/outfit-reference-brief.md marked superseded (2026-11-29)

### 2026-11-29 · Reference · An image model can't measure its own pictures: audit the pack before modelling
The user turned down all three back-arc candidates and asked why the cutoffs had been hard to match to the reference
when the image model had the body's measurements. In two days the Mosh Pit pack gave 12 "Brief:" entries below, each
found only after building to one picture and setting it beside another: the fit diagram 2-5 cm off the turnaround
(waist, side hem, pocket bags, thigh pieces), the spec's words against its numbers, detail sheets against the worn
views, the boot sheets against each other. The brief's STEP 3 asks the model to measure its images and remake any that
disagree; it can't do that reliably. The spec's ease (0.25-0.45 cm at the leg openings) built the bikini fit the
pictures don't show. The source was one frontal illustration, so every back edge is the model's invention. No outline
shows a hollow, so the seat's form came from our generator, not the picture. And the turnaround (1808 x 870, about
2.3 mm a pixel) is the model's own figure, registered by hand per region. The fitter's own notes say the fit diagrams
(01, 02), the flats and the badge art were drawn directly from the spec's numbers and the rest by the image model, so
the diagram and the pictures were two separate guesses that nothing reconciled. Lesson: measure the whole pack against the body
at intake, by pixels, list every disagreement in cm, and let the user pick a source per edge before modelling.
- Evidence: the 12 Brief entries of 2026-11-28; `projects/mosh-pit/reference/spec.md` ("Source and transfer", the edge
  table's ease); `docs/outfit-reference-brief.md` STEP 3; `C:\src\bg-outfit-fitter\outfits\indigo-punk-cutoffs\references.md`
  ("Final check", last paragraph)
- Status: folded into the skill's references/reference-matching.md (opening) and docs/reference-pack-workflow.md ("Why the old way failed") (2026-11-29)

### 2026-11-28 · Modelling · Lowering one half of a leg opening makes a peak where it meets the other half
The user asked to lower the back of the Sugewa-cut cutoffs, keeping the same smooth arc, until the original back
pockets fit. Scaling the back's rise over the centre keeps its curve exactly, and from behind every step stayed smooth.
From the side it didn't: the front still rose to 100.7 cm at the hip while the back came down to 97.3 (50%) or 96.6
(40%), and the hem rose to a peak at the side seam. At 70% the step at the side is 1.9 cm, about the turnaround's 1.8,
and reads as a gentle wave. Look at the side views whenever one half of a hem moves. A pocket outline that would
need a lower hem can come up by its bottom points instead, as shown in the 70% row with the pockets 1.6 cm shorter.
- Evidence: `projects/mosh-pit-top/review/stage3a-cutoffs-v2-back-arc-steps-sides.png`, `-back-arc-pick-sides.png`;
  `tools/create_mosh_pit_cutoffs.py` (`--hem-back-rise`), `tools/create_mosh_pit_cutoffs_details.py` (`--pocket-raise`)
- Status: nothing to fold: replaced by the object-first method (references/modelling.md, "First: what object is it?"; docs/reference-pack-workflow.md): a leg opening is one flat cut, so its two halves no longer move apart (2026-11-29)

### 2026-11-28 · Modelling · To match a cut in another mod, measure it on the same body and feed the numbers to our generator
The user, after renders of Sugewa's shorts on our HUM_F: "I think the structure of Sugewa is exactly what we want but
use our texture and tear tufts." Its mesh is a port from another game and can't ship, so the cutoffs take its numbers,
not its vertices. Two measurements are enough. For the leg openings, weld the glTF by position (it splits vertices at
UV seams), walk the open boundary loops, split each leg's loop at its centre's y, and read h by |x|. For the ease, cast
a ray along each body normal to the first hit on the shell and take medians by region. Run the same probes on our shell
too, because ours doesn't land on its targets: about 0.5 mm under at the hips (the fairing) and 0.7 over in front (the
membrane). Its two legs differed by up to 1.6 cm in front, so average them. A new hem moves everything laid out against
the old one. The back pockets would have hung 1.6-2.1 cm below Sugewa's higher outer hem, and the looser hips folded
the yoke's end over itself (7 crossings at |x| 150). Check the details against the hem after every hem change.
- Evidence: `docs/third-party-mod-study.md` (Sugewa, "The seat and leg openings"); `tools/create_mosh_pit_cutoffs.py`
  (`--fit=sugewa`, `--hem=sugewa`); `tools/create_mosh_pit_cutoffs_details.py` (POCKET, YOKE_END under those options)
- Status: folded into the skill's references/reference-matching.md §8 (step 2) and references/trousers.md §3 ("Shorts in stiff cloth") (2026-11-29)

### 2026-11-28 · Modelling · A hem under a bulge follows the body's crease, not a line traced from a picture
The cutoffs' back hem came from the turnaround's back view: a straight rise from 93.0 cm at the centre to 95.0 at
|x| 100. The user, over a clay render of the bare body: "look at the model of the naked butt. the lower jeans need to
follow that structure." The gluteal fold on HUM_F runs the other way near the centre: 94.9 beside the cleft, 93.2-93.5
under the middle of each cheek, fading into the thigh past |x| 110 [measured]. `meshlib.crease_line` finds it per
column (the concave corner of the rear profile from level rays). The cutoffs' `--hem-back=crease` puts the cut on it
out to 100 mm and blends to the picture's keys by 150. The cloth then has to tuck under the cheek: with the back fall
at 0.6 it hung below the fold like a pouch (hem 12 mm off); at 3.0 it followed the underside (7 mm), and the seat
above didn't change. Render the bare body in clay with a raking light when the user talks about a body part's form;
it settled in one picture what two rounds of reference overlays hadn't.
- Evidence: `projects/mosh-pit-top/review/stage3a-body-seat-clay.png`, `stage3a-cutoffs-v2-seat-crease.png`;
  `tools/create_mosh_pit_cutoffs.py` (HEM_BACK, CREASE_FULL / CREASE_OUT)
- Status: folded into the skill's references/modelling.md ("Review and gate": the bare body in clay with a raking light, ml.crease_line) (2026-11-29); the crease-following hem itself was replaced by the flat cut ("First: what object is it?")

### 2026-11-28 · Modelling · A long membrane relax bridges the cleft: the seat reads as one flat panel
The user on the v2 cutoffs: "the area of the bottom of the shorts is more of an arc. your renderings look more flat."
The hem heights already matched the turnaround within a few mm, so the outline wasn't the cause. Level slices of the
body and the shell showed it: at z 0.975-0.99 the body's cleft is 32-41 mm deep, and the shell crossed it with a dip
of 4-6 mm. Two cheeks became one flat panel, so there was no lower curve per cheek. The reference's back and
three-quarter views show the centre seam sunk between the cheeks. A narrower slab for the back crotch seam (15 or 8 mm
instead of 35) did nothing above 96 cm at first, because `midline_fall` profiled the back with its own fixed 35 mm
slab and pushed the seam back out. With the same slab in both, the shell dips 9-11 mm (15 mm slab) or 13-15 mm (8 mm)
below the crests. Where the deep seam met the yoke's bridged centre column at the hip ring it dented the cloth, so the
slab widens back to 35 mm over the seam's top 12 degrees. Slice the body and the garment before changing a shape
setting for a "flat" or "boxy" complaint; a render doesn't show which way the cloth is wrong.
- Evidence: scratch slices `sec-cur-vD.png`, `sec-DEF.png` (2026-11-28; plot from `sections.py` in the session
  scratchpad); `tools/create_mosh_pit_cutoffs.py` (`seam_profile`, `midline_fall`, SEAM_SLAB_TOP)
- Status: folded into the skill's references/trousers.md §3 ("Shorts in stiff cloth") and references/modelling.md ("Review and gate": slice before changing a setting) (2026-11-29)

### 2026-11-28 · Modelling · Before an A/B on a shape setting, check which constraint binds
The user wanted the cutoffs' seat "more convex to follow the lower butt cheeks". Three back fall rates (0.15, 0.35, 0.6)
rendered nearly alike: the back hem only went from 17-18 to 13-15 mm off the thigh. The fall wasn't what held it out;
the membrane bridged under the cheeks up to the hem's 25 mm cap. Capping the back hem at 10 mm (with the fall at 0.6)
tucked the cloth under each cheek. A 6 mm cap gave the same result, because the edge's own 7 mm ease set the floor.
Print which limit each vertex ends on (target, cap, floor, midline gap) before choosing what to vary.
- Evidence: `projects/mosh-pit-top/review/stage3a-cutoffs-v2-seat-abc.png`; `tools/create_mosh_pit_cutoffs.py`
  (`--fall-back`, `--hem-max-back`, `--seam-slab-back`)
- Status: folded into the skill's references/modelling.md ("Review and gate") (2026-11-29)

### 2026-11-28 · Modelling · Stiff cloth falls below a bulge: a fall floor per column, not a membrane on the skin
The Mosh Pit cutoffs were a membrane held 5-9 mm off the skin, so below the seat they followed it in and their hem
hugged the thigh under the buttock. The user: "they look like a bikini. Too high up and tight around the buttocks ...
the material is jean material so they need to have more thickness to them ... jeans aren't that type of material."
`meshlib.fall_floor` (with `column_pairs`) gives each vertex a least radius along its own horizontal ray. Cloth may
draw in no faster than a rate per m of drop below anything above it in its column (waist top down the pelvis, on down
the leg). It runs every third relaxation step, in the 3D leg pass and after each fairing round. Rates [mine]: front 0.25,
sides 0.20, back 0.15, inner thigh free (5.0); the Y2K jeans' grid used 0.10 / 0 / 0.075 for a leg that hangs to the
shoe. With the Y2K ease (7 mm, seat 9), the back hem stands 17-18 mm off the thigh (the old cap was 9 mm). The side
view now drops plumb from the seat, as the turnaround's does.
- Evidence: `projects/mosh-pit-top/review/stage3a-cutoffs-v2-vs-turnaround.png`; `tools/create_mosh_pit_cutoffs.py`
  (FALL, `--fit=denim`)
- Status: folded into the skill's references/trousers.md §3 ("Shorts in stiff cloth"), references/modelling.md ("Shells relaxed along fixed rays") and SKILL.md (meshlib row) (2026-11-29); not closed as replaced, because the saved shell (tools/create_mosh_pit_cutoffs.py) still uses ml.fall_floor

### 2026-11-28 · Modelling · A seam held fixed through a relaxation needs the same fall, or a groove forms beside it
With the fall on the free vertices only, the fixed crotch seam stayed 7 mm off the mons while the cloth beside it stood
out: a groove down the centre front from 98 to 102 cm, where the raised fly then crossed the shell (12 triangles).
`midline_fall` in the cutoffs script brings each seam point forward (back) to the cone hull of the body's front (back)
profile within the seam's slab, plus its offset. Two wrong turns first. Moved along the seam's own rays, which point
steeply down under the crotch, the seam sagged below the hem, and three faces folded on one side only (the mirror check
caught them). Applied under the crotch, where the seam runs nearly level, the slab took the inner thighs for the front and
moved it 56 mm. Move such points horizontally at their own height, and only on the seam's steep runs (here full to 12
deg from the front and from 160, none past 24 and 145).
- Evidence: `tools/create_mosh_pit_cutoffs.py` `midline_fall`; the `OUT seam fall` line (front 10-12 mm, back 2-7 mm)
- Status: folded into the skill's references/trousers.md §3 ("Shorts in stiff cloth") (2026-11-29)

### 2026-11-28 · Review · Clay renders draw alpha cards solid: hide them
In a Workbench clay render the cutoffs' fringe cards (alpha-cut in game) drew as a solid 2 cm grey band round each hem.
It read as a wide turned-up cuff and hid where the hem and bags really are. Hide alpha cards in clay reviews and say so,
or draw them with their cut-out texture.
- Evidence: scratch render before and after; `stage3a-cutoffs-v2-vs-turnaround.png` has them hidden
- Status: folded into the skill's references/modelling.md ("Review and gate") and references/failure-modes.md (2026-11-29)

### 2026-11-28 · Reference · Read the reference notes before adding hardware the pictures show
Images 07 and 08 show bright dots at the cutoffs' pocket corners, and they look like rivets. `references.md` already
says: "The close views render some pocket corner stitches as bright rivet-like dots. Those marks should follow the spec
and technical flats". The spec adds no rivets, so they are bar tacks for the texture. This corrects the Brief entry below,
which listed the dots as rivets.
- Evidence: `projects/mosh-pit/reference/references.md` (images 07 and 08), `spec.md` item 3
- Status: folded into the skill's references/reference-matching.md §1 (2026-11-29)

### 2026-11-28 · Review · Compare a finished item with the reference at the body's scale, not stage by stage
The Mosh Pit cutoffs passed each stage against the fit diagram, then failed the user's eye in the first full-outfit render
("everything looks great except for those shorts"). Laid beside the turnaround at 0.5 mm a pixel (turnaround px to mm as
for the pocket bags), they sat 2-2.5 cm low at the waist and 2.5-3 cm high at the side hem: a 10 cm side seam against the
turnaround's 13.5. The back pockets were 9.5 x 5.6 cm against 11 x 8.5, their tops 1.5 cm low. Make that sheet when stage
3 is first shown, from all four sides, with height lines every 2 cm.
- Evidence: `projects/mosh-pit-top/review/cutoffs-vs-turnaround-to-scale.png`, `cutoffs-vs-reference-closeups.png`
- Status: folded into the skill's references/modelling.md ("Review and gate") (2026-11-29)

### 2026-11-28 · Modelling · A pocket bag is a real pocket: it runs up inside to the opening, and rips over it show it
The user, of the cutoffs beside images 07 and 08: "the exposed pockets are underneath the tears in the jeans and aren't
just attached at the bottom". Each front pocket bag hangs from the scoop inside the front panel and past the cut hem, so
a tear over it shows its white cotton, and skin shows only through tears away from it (spec item 3). Ours stopped at the
fit diagram's line just above the hem, so the rips showed the dark inside of the shorts.
- Evidence: images 07 and 08; `tools/create_mosh_pit_cutoffs_details.py` BAGS
- Status: folded into the skill's references/trousers.md (opening: pocket bags are pouches hung inside from the pocket opening, a rip over one is a real opening onto it) and docs/reference-pack-workflow.md (step 1, what lies behind an opening), where the 2026-11-29 method fold already put it; nothing added (2026-11-29)

### 2026-11-28 · Reference · Brief: the fit diagram put the shorts' waist 2-2.5 cm low; the spec's wear and rivets disagree with the pictures
Against the turnaround, the fit diagram's cutoffs waist is 2-2.5 cm low (front centre 108.2 against about 110.5; back 111
against about 112.5) and its side hem 2.5-3 cm high, the same kind of gap as its thigh tapes and pocket bags. The spec says
"light horizontal abrasions" and "no exposed decorative rivets"; images 07 and 08 draw large layered tears, a heavy
stonewash (luminance spread p90-p10 of 53-56 against the render's 34), white fringe up to 2.5 cm and bright dots at
the pocket corners (bar tacks per references.md, not rivets: see "Read the reference notes before adding hardware").
- Evidence: `projects/mosh-pit-top/review/cutoffs-vs-turnaround-to-scale.png`; images 03, 07, 08
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Review · A whole outfit in one textured render
`tools/render_sock_hop_poses.py` draws several workbench collections at once (`item=MP_Top,MP_Wraps,MP_Boots`), each with
its own stage-6 previews (`textured_<collection>=<dir>`), in any game pose, with `two_sided=1` for the 2S items. The
game's `idle-0.00` frames a full body in a 2.0 m tall view aimed 10 cm under Root_M; the rest pose's arms leave that frame.
Used for the Mosh Pit full-body sheet the user asked for after the wraps' 1.0.0.4.
- Evidence: `projects/mosh-pit/review/full-outfit-1.0.0.4.png`
- Status: folded into the skill's references/blender-recipes.md §5 (2026-11-29)

### 2026-11-28 · Textures · Wound strips and wraps: frames from straight islands, a drawn fray, holes from the frame's extent
Mosh Pit wraps stage 6 (`tools/texture_mosh_pit_wraps.py`; numbers in `projects/mosh-pit-wraps/review/stage6-texture-report.json`):
- **A strip laid straight at stage 5 gives its texture frame for free.** Along = the island's longer UV axis, across = the
  other, measured from the inner face's edge; a stadium profile (round of pi x thickness / 2, flat, round) says where the
  rounded edges are. The free edge is the side whose texels are covered: one ray per texel out along the normal for 6 mm,
  storing the region it hits, then the covered layer's edge per 1.5 mm bin along the strip, median-filtered.
- **A ragged edge on a strip with its own inner face can't go in alpha.** The inner faces sit right under the outer one
  (islands at 0.1 density), so a cut in the outer face only shows the inner face's straight edge; cut into the round
  alone it is under 0.6 mm (two texels). The fray is drawn instead: a smooth last-warp line, a third of the weft ends gone,
  reach 0.2 + 1.8 x hash^2 mm, the strip underneath in the gaps (dark under ivory, ivory under dark). Regular ends read
  as a comb; make them uneven first.
- **Place holes from the frame's and keeper's extent along the strap, not from the nearest uncovered texel.** That texel
  was on the keeper's side, and the second hole fell off the island. A KDTree of the band's texels gives each piece's
  span along the band; holes go 8.5 and 29 mm past the frame on the side away from the keeper (image 16 [measured]).
- **A knuckle zone is a band across the joint, not a falloff from it.** A distance falloff from the joint's point peaked
  near 0.3 at the surface and zoned 0 texels; `(1 - ss(2, 8, |t|)) x ss(1, 5, (p - J) . back)` zoned 2,965.
- **Library:** `texlib.leather_wear` (scuffs, flecks, two crackle networks; the boots' and belt's settings are its
  arguments), `texlib.aged_metal` (grime, pits, gloss), `drape_wrinkles(axis=...)` for folds along a limb,
  `plain_weave` and `herringbone` (drawn, 2x2 supersampled). The boots and the top's belt now call the first two.
- **Measured reference colours didn't bear out the plan's "tapes a shade darker"**: tapes #D0C4B9 against the wrap's
  ivory #D5C3B6 (images 20 and 18).
- Status: folded into the skill's references/texturing.md §2 (2026-11-29)

### 2026-11-28 · UV · A glove's side seam, saddles at the finger webs, tapered strip ends, outlines that cross
Mosh Pit wraps stage 5 (`tools/uv_mosh_pit_wraps.py`; gate in `projects/mosh-pit-wraps/review/stage5-uv.json`):
- **On a remeshed surface, route a side seam as a path, not by classing faces.** Each glove face classed back or palm by
  its side of the plane through its nearest bone gave a seam that stepped face by face (QuadriFlow's quads don't line up
  with the side) and island outlines that crossed themselves. The fix: one cheapest edge path cuff → each fingertip in
  turn → cuff, each edge paying 1 + 30 x min(1, its distance off the target plane / 3 mm) [mine]; then clear teeth (a
  face cut on three sides, the cuff edge counted: the path takes its free side).
- **A finger web is a saddle, and no unwrap flattens a seam turning back on it.** 390 degrees round the ring-middle
  web's lowest point [measured]; one half took 329 there. Angle-based, conformal and minimum stretch (20 and 200
  rounds) all folded the lobes at the slot's end (13-827 cells). A local re-solve with the rest pinned
  (`uvlib.unfold_islands`) cut 86 cells to 21, not 0. What worked: the seam's target line moved toward the palm near each
  web, so the seam crosses below the saddle in a broad U and the back half keeps the web whole. Sensitive: shift 2-4 mm
  by fade 6-15 mm gave 0-21 cells; 4 mm over 15 mm gave 0 [measured, mine]. Dead ends: darts from the edge into the
  island (30 pairs, worse); moving one-face spikes across (18 cells, worse).
- **An outline that crosses itself mis-packs every island near it.** Tessellated, it fell into pieces packed apart, so
  the island moved and scaled wrongly (glove halves over each other, scale spread 1.85). `uvlib.pack_outlines` now packs
  such an island (tessellation area off by over 1%) by its own faces.
- **Don't lay a wound strip's end turns straight.** `meshlib.limb_wrap` clips a strip to a level line, so its first and
  last turn taper from a 3 mm sliver to full width. Straightened at the mean width they stretched 0.7-2.7x, and the
  bracer's first turn is 81% in sight. Only the turns between are laid straight now; the ends unwrap free.
- Status: folded into the skill's references/uv-layout.md (steps 2 and 6) and references/failure-modes.md (2026-11-29)
### 2026-11-28 · Skinning · Arm pieces in the game's loops: residue at the crooks and the fist, and the stand-ins
The Mosh Pit wraps (glove, strap, striped wrap, bracer, thigh tapes) through 1,238 frames of 16 HUM_F loops, plus 43
synthetic poses. Rest has no crossings; every pose crossing sits where the body crosses itself in the same frame:
- **Count the body's own crossings inside a limb.** The arm-into-body baseline (arm against torso) misses the crook and
  the fist. Group the body's triangles by their first vertex's strongest bone (upper arm against forearm; fingers against
  the hand; calf against thigh) and count pairs not sharing a vertex: crooks 24-55 pairs, the fist 485-727 in sneak, jump,
  sprint and assist, calf into thigh 76-194 in the crouches, the two hands 92 in flowers. A layered or denser piece
  crosses several times more pairs at the same place, so compare where, not how many.
- **The game's fist is tighter than skinlib's.** `sl.hand_poses` "fist": glove into body 82 pairs, skin 1.4 mm out. The
  sneak's fist: 2,338 pairs, skin 3.1 mm out (inspect 3.4). Test anything on the fingers in the sneak, jump and sprint
  loops. The elbow is the other way: synthetic 130 degrees, the game's 109 at most.
- **"Skin out past the nearest glove face" counts contact.** Between pressed fingers the nearest face is the next
  finger's. None of the 3.4 mm shows from outside, the palm or below (stage4-wraps-poses.png). Read it with renders,
  or measure against the glove face over each skin point.
- **A thick layer stretches more than the skin at a joint's point.** The wrap's outer face, about 5 mm out, stretched up
  to 3.1 times at the point of the elbow (flowers) where the skin under it stretched 2.1; within 6 cm of the joint the
  wrap's 99th percentile was 0.1-0.2 over the skin's. The strips' steps flatten there into a smooth cap.
- **Posed renders: `poserender.py`** (moved from four outfits' copies). A shot aimed at a joint follows the piece's 64
  nearest vertices. A fixed clip cut posed hands open; `near=None` clips 4 mm in front of the piece, which cuts the thigh
  away from a palm view. Elsewhere keep a fixed clip, or the body round the piece gets holes.
- Evidence: `projects/mosh-pit-wraps/review/stage4-wraps-poses.json` (by loop, body baselines, stretch against the skin),
  `stage4-wraps-poses.png`; `tools/check_mosh_pit_wraps_poses.py`, `tools/render_mosh_pit_poses.py`
- Status: folded into the skill's references/skinning.md ("Test in poses", steps 3 and 4) and SKILL.md (poserender, stage 4 row) (2026-11-29)

### 2026-11-28 · Modelling · A glove over the hand: an offset shell, remeshed, and what an exact offset gets wrong
The Mosh Pit glove is the first piece over fingers that stay drawn (no mask covers one hand only). The method, and its
traps, in the order they bit:
- **One shell, not five tubes.** At the webs the fingers come within 1.9-3.4 mm of each other, so tubes 1.5 mm off each
  would cross. The level set of the skin's distance (`ml.distance_grid`, 1 mm grid) joins them at the webs as leather
  does. `ml.surface_nets` needs its `SHEETS` table (crossings paired round each cube face's inside corners), or the
  webs come out non-manifold (10 edges, 20 pinched vertices).
- **QuadriFlow refuses edges under 0.1 mm** ("needs to be manifold"): scale the nets ×100, remesh, scale back.
- **Its faces are one size, and a finger is barely bigger.** 7-9 mm faces put six or seven round a finger, each side
  chording 0.8 mm inside: 729 of 1,813 skin vertices came under 1 mm. Pushing faces out moved 1,066 vertices up to 3 mm;
  doubling the target cost 14.6k triangles and still left 270. What worked: cut only the sides whose middle comes within
  1.2 mm of the skin (round a finger, not along it, so a quad becomes two), three rounds, 9.0k triangles, then a push
  of at most 0.5 mm. Cutting by sag below the level set cut every valley chord too (28k triangles).
- **Measure clearance along the skin's normals, from under the skin.** The nearest glove face between two fingers can
  be the next finger's, facing away; pushed by that reading, the shell ran away to 29 mm.
- **Faces with two sides on the edge go flat** once the edge is laid on its plane (folded 100-154°). Take the lone
  corner out of a quad, drop such a triangle, and hold inner vertices a few mm under the plane.
- **An exact offset copies the body's facets.** The forearm is about 20 flat faces round; its offset is flats joined
  by arcs, and the cuff's edge, sampled every 3.3 mm, read as a 19-sided tube. Low-pass the edge loop
  (`ml.smooth_loop`, 8 harmonics). Blurring the distance field instead pulled the tube 1.4 mm in and left it uneven.
- **An offset of a hollow is sharper than the hollow.** The wrist's crease came out as pinched dimples over smooth
  skin. Relax one way only (vertices may move out, never nearer than the offset) across the wrist: hollows fill, the
  rest stays.
- Evidence: `tools/create_mosh_pit_glove.py`; `projects/mosh-pit-wraps/review/stage3e-glove.json`, `stage3e-glove.png`
- Status: folded into the skill's references/modelling.md ("A shell over a hand") and references/failure-modes.md (QuadriFlow) (2026-11-29); the rebuilt glove is the body's own triangles, smoothed, not the level set

### 2026-11-28 · Modelling · A cuff over another layer's end: read the layer from outside, ramp its step
The Mosh Pit bracer lies over the striped wrap's end. Three tools in meshlib, and one bug:
- `limb_outer` reads a layer's outer face by rays from outside, toward the axis (the first hit is the face a cuff
  meets; a ray from the skin outward meets the layer's lining first).
- `ramp_under` raises each angle's profile of that field to a cone, no steeper than a slope (1 in 4 here). Followed as a
  step, 6 mm over 1 cm at the wrap's end, the cuff's strip crossed itself 176 times: each turn's rows fell at different
  t on the steep ramp, so two lapped layers took different corners of the curve. Leather bridges the step anyway.
- `limb_wrap` and `limb_band` take the gap as a function of t (4 mm at the wrap's end to 3 at the hand, the plan's
  numbers); `ball_end` closes a wire in a ball (the arcs); `torus` makes a ring.
- `limb_axis` measured t from where its sampled range began when the range didn't contain the zero joint (np.interp
  clamps): every t on the bracer was 55 mm off and the wrist girth read 228 mm, not 141. The range now always spans 0;
  the 3c report came out byte-identical.
- Evidence: `tools/create_mosh_pit_bracer.py`; `projects/mosh-pit-wraps/review/stage3d-bracer.json`
- Status: folded into the skill's references/modelling.md ("Bands, wraps and cuffs round a limb") and SKILL.md (meshlib row) (2026-11-29)

### 2026-11-28 · Reference · Brief: the bracer's detail sheets put the ring mid-cuff; the turnaround at three quarters
Images 19 (the bracer alone) and 10 (its ring view) draw the ring at 0.5 of the cuff; the turnaround's front view at
0.75, between the third and fourth arcs. Built from image 19 it sat 3 cm above the turnaround's; moved to the
turnaround's, as the thigh-tape entry below advises. The spec counts "six working small spots"; image 19 draws a ball
at each end of four arcs, eight (built as drawn). Image 19's side view ends the arcs 80-87 degrees round from the front;
an earlier reading of "about 200 degrees" overall ran them past the ring. For the brief: a detail sheet that shows a
piece alone should keep its hardware where the worn views put it, and the spec's counts should match the pictures.
- Evidence: `projects/mosh-pit-wraps/review/stage3d-bracer-vs-turnaround.png`; images 03, 10, 19; docstring of
  `tools/create_mosh_pit_bracer.py`
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Modelling · A wound wrap through a joint: a bent frame, true widths, and three ways laps go wrong
`ml.limb_axis` gives a frame along a bent limb's centre curve (section centroids, smoothed, e0 carried without
twisting), and `ml.limb_wrap` winds interleaved strips in it at their true width on the surface. Through HUM_F's elbow
(19 degrees) the bend's inner side would narrow strips by a third if widths were taken along t. Three faults on the
Mosh Pit wrap, and the library fixes:
- Over a bend's outer side the surface runs longer than the centre line, so 24 mm strips at a 20 mm spacing stopped
  lapping over the elbow's back and touched (64 crossings). `min_lap` keeps 2 mm of t under the next crossing.
- Where the strips slant, the crossings bunch and overlap more (at 42 degrees, 9 mm square to them, not 4). A lift
  ramp of fixed length then runs into the next lap and the lifts stack turn on turn: 6-11 mm at kappa 6, and the
  strips folded. Each ramp now ends before the crossing above starts.
- The mesh draws the lift straight between a section's rows (3.8 mm apart), above the smooth curve: laps checked against
  the curve crossed (248 at kappa 4). Laps and the top turn now read the lift as meshed.
48 sections a turn looked the same as 64 at three quarters of the triangles; 4 rows across a strip crossed.
- Evidence: `tools/create_mosh_pit_arm_wrap.py`; `meshlib.limb_axis`, `limb_wrap`; `projects/mosh-pit-wraps/review/stage3c-arm-wrap.json`
- Status: folded into the skill's references/modelling.md ("Bands, wraps and cuffs round a limb") and SKILL.md (meshlib row) (2026-11-29)

### 2026-11-28 · Reference · Brief: the wrap's pictures draw level bands and slanted ones, and a wound strip can't do both
The turnaround draws the striped wrap's crossings level in its front, back and outer views, and image 18 draws them
level in its front view but slanted in its side view. A strip wound round an arm rises a full pitch every turn
somewhere. Gathering the rise on the inner side, at the edge the front and back views see, came closest (kappa 4:
level from the front and the outside, one diagonal on the inner side); spread round (kappa 2) it tilted the front's
bands about 10 degrees. For the brief: for a wound piece, ask which side the turns rise on, and have every view agree.
- Evidence: `projects/mosh-pit-wraps/review/stage3c-arm-wrap-vs-turnaround.png`; images 03, 10, 18
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Review · Place a piece along a limb with the limb straightened, fingertip to fingertip
The turnaround's arms hang lower than the body's, so heights don't carry over. Read off the wrist and the glove's cuff,
the forearm strap seemed 1.7-2.7 cm below the elbow joint, and I built it at 2.7. Turned so each forearm runs straight
up, scaled by hand length and set fingertip to fingertip, the turnaround puts its centre 0.2 cm below the joint, 2.5 cm
higher; the two arms' outlines (the narrowing above the elbow, the forearm's widest point) line up, which is the check
that the alignment holds. Mark the body's joints scaled by the view's foreshortening (0.961 for this forearm in front view).
- Evidence: `projects/mosh-pit-wraps/review/stage3b-strap-vs-turnaround.png`; `tools/compare_mosh_pit_arm.py`
- Status: folded into the skill's references/reference-matching.md §3 (2026-11-29)

### 2026-11-28 · Skinning · HUM_F's forearm skin follows the elbow's blend for 3 cm below the joint
Elbow bends of 60-140 degrees (Elbow_R turned about the forearm x front axis), the body's own weights: skin 0-5 mm below
the joint strays 4-7 mm (median; up to 21) from the forearm's rigid move, the vertex ring about 17 mm below 10-19 mm,
and from 30 mm down it moves rigidly (0.0 median, under 0.6 mm). Skin edges in a 29 mm strap's span squash to 0.26-0.55
of rest centred on the joint, 0.69-0.90 centred 27 mm below. Only a band whose upper edge is 30 mm below the joint sits
on skin that doesn't change shape. So a stiff band near a joint either keeps that distance, bends with the skin, or
lets the skin through: decide it at stage 4 and in game.
- Evidence: [measured] 2026-11-28, `mosh-pit.blend`, skinlib.bone_mats + deform, Kabsch fit to the skin 45-200 mm below
  the joint
- Status: folded into the skill's references/skinning.md ("Sort every piece into one kind": a stiff band near a joint) (2026-11-29)

### 2026-11-28 · Modelling · A buckle frame's corners must be rounder than its rims are wide
`ml.buckle_frame` sweeps each bar round a corner of radius corner - bar / 2, so the bars' inner edges run at corner - bar:
4 mm corners on 4.5 mm rims folded into themselves (108 crossings on the forearm buckle); 5 mm cleared them. The
library now refuses such a frame.
- Evidence: `tools/create_mosh_pit_forearm_strap.py`; `meshlib.buckle_frame`'s assert
- Status: folded into the skill's references/modelling.md ("Rigid hardware") and references/failure-modes.md (2026-11-29)

### 2026-11-28 · Reference · Brief: the spec's words and numbers disagreed on the forearm strap
The spec's words have the strap begin "about one fifth of elbow-to-wrist distance" (its upper edge 4.7 cm below the
joint), but its heights (133.8-132.0 cm) and diagram 01 put it at the elbow, and the turnaround agrees with the heights. A spec that gives each position one way, as a distance from
a named joint along the limb, would leave nothing to reconcile.
- Evidence: `projects/mosh-pit/reference/spec.md` line 59; `projects/mosh-pit-wraps/review/stage3b-strap-vs-turnaround.png`
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Reference · Brief: the fit diagram put the thigh tapes and wrap up to 5 cm under the turnaround's
The Mosh Pit spec read the thigh pieces' heights off diagram 01's front view. Measured on the turnaround (front and back
views, column by column), the right tape's outer side is 2 cm lower than the spec's, the left tape is level side to side
where the spec slopes it 4 cm, and the crossed wrap sits 2.4-5.2 cm higher. The diagram's side views disagree with its
own front view by about 2 cm too. Image 11 (the pieces on the body) draws each piece alone in the same frame, so the
wrap sits as high as the tape there: good for shape, useless for position. The turnaround also draws the wrap's X in
the front, back and side views, which two passes round a thigh can't all give (they cross twice). Lessons: take
positions from the turnaround, and check every height in the spec against it before modelling, not after a test; fit
rings to its outlines rather than reading them by eye (my first reading put the wrap's centre lines crossing at the
front, where only the outlines cross). For the brief: the fit diagram must match the turnaround's heights; a detail
sheet that isolates pieces should keep them at their worn heights.
- Evidence: `projects/mosh-pit-wraps/review/stage3a-thighs-vs-turnaround.png` (A spec, B fitted); `HEIGHTS` and the
  docstring in `tools/create_mosh_pit_thigh_wraps.py`
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Modelling · Bands round a limb are in meshlib; laying one band over another
`ml.limb_band` builds a band round a limb from a ray-cast skin field (moved from the Aerobics sweatbands with
`fill_periodic`, `smooth2d`, `fit_above`, `ring_part`, `outward`, `loop_lengths`; the Aerobics report came out
identical). Its centre line is any function of the angle, so tilted and saddle rings come free. Laying a second pass over
the first (the Mosh Pit crossed wrap) took three fixes before 0 crossings: lift over the lower band's span at the
neighbouring angles too (a sloping edge moves 2-3 mm between angles: 248 crossings), widen the lift by one of the upper
band's rows (a face across the step cut the corner: 131), and part the two by 0.3 mm, not 0.1 (opposite shears put the
two bands' diagonals up to 0.15 mm apart: 20).
- Evidence: `ml.limb_band` docstring; `projects/mosh-pit-wraps/review/stage3a-thighs.json`
- Status: folded into the skill's references/modelling.md ("Bands, wraps and cuffs round a limb") and SKILL.md (meshlib row) (2026-11-29)

### 2026-11-28 · Tooling · Rerun a chain of create scripts from its outermost script
The Mosh Pit cutoffs are built by a chain: the belt script runs the details script, which runs the shell script, and
the belt script then rebuilds the belt loops over the belt. Saving a change to the pocket bags from the details script
alone put back the loops as the details script makes them, and the export refused 941 crossing pairs between the belt
and her right front loop (x -101, z 1.084). The skin script's docstring already named the belt script as the one to
run. Rule: when create scripts run each other and a later one rebuilds pieces an earlier one made, save from the
outermost script in the chain, and say in each inner script's docstring which script to save from.
- Evidence: `reference/game/workbench/build-mosh-pit-bags-logs/7.log` (the refused export); `tools/create_mosh_pit_belt.py`
  docstring, "The loops are rebuilt here over the belt"
- Status: folded into the skill's references/modelling.md ("Script conventions") and references/failure-modes.md (2026-11-29)

### 2026-11-28 · Reference · Brief: the fit diagram's pocket bags were 4-5 cm shorter than the turnaround's
In the 1.0.0.2 test the user found the Mosh Pit cutoffs "a little too short. the source image they appear lower on the
leg a bit". Measured, the outer hem stood 3 cm over the turnaround's (101-102 cm against 97-99), so I rendered a lowered
hem beside the current one and the turnaround at one scale with height lines. The user kept the current hem: what they
had seen was the pocket bags ("the exposed inner pocket material extends lower in the reference model"). The fit
diagram drew the bags' tips at 95.6-96.4 cm; the turnaround hangs them to 90.6-92.0. Lessons: when the user says a part
looks off against the reference, show the reference and the model side by side at one scale before rebuilding, and
let them point at the part; check each fit-diagram outline against the turnaround, not only against the other diagram
views. For the brief: the fit diagram's outlines must match the turnaround's, the details that show below an edge
(pocket bags, fringe, tails) included.
- Evidence: `projects/mosh-pit-top/review/stage3a-hem-lower-compare.png` (the hem the user turned down),
  `stage3a-pocket-bags-ab.png`; `BAGS` in `tools/create_mosh_pit_cutoffs_details.py`
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Export · Slivers folded in the model pass the export by count, and a 25 m texture spike is layers
- The top's export stopped on 4 triangles wound against their side: the yoke's two wall slivers, 0.15 mm tall, that
  stage 5 had already counted. `exportlib.export_item(..., against={suffix: n})` now accepts exactly that many by
  design, as `joints` does for crossings, so one more fails.
- `make_lods.py`'s texture slide at 25 m read 400 mm at the 99th percentile on the top. The boots read 191 mm and the
  Y2K jeans' parts 752 mm, and both passed in game. The slide is taken at the nearest surface of the level, which near
  a facing, a raised panel or the belt can be another layer at 3 mm tolerance. Read it beside the surface distance
  (top: 2.98 mm max) before treating it as a fault. The Mosh Pit wraps, strips stacked over strips nearly everywhere
  (39,843 of 43,652 vertices within 8 mm of another layer), read 270 mm at 12 m and 400 mm at 25 m with the surface at
  1.44 and 1.96 mm max.
- Evidence: `tools/export_mosh_pit.py` (AGAINST); `projects/mosh-pit-top/review/lods.json`,
  `projects/mosh-pit-wraps/review/lods.json`,
  `projects/y2k-jeans/review/lods.json`
- Status: folded into the skill's references/blender-recipes.md §4 ("Several meshes", "Distance versions"), references/uv-layout.md (step 6) and references/failure-modes.md (2026-11-29)

### 2026-11-28 · Tooling · Windows can hold a PNG Blender has just saved
`texlib.write_png` saved the Mosh Pit top's 21 MB NM.png, then `strip_png_metadata` failed to rewrite it with
OSError 22 (Invalid argument). The rerun went through. Another process, probably the virus scanner, had the new
file open. The strip now retries 6 times with growing pauses before raising.
- Evidence: the first `tools/texture_mosh_pit_top.py` run, 2026-11-28
- Status: folded into the skill's references/texturing.md §3 and references/failure-modes.md (2026-11-29)

### 2026-11-28 · Textures · Three causes of height steps on the Mosh Pit top, and their fixes
Each was traced by counting `height_steps` after each recipe step, then printing a step texel's field values beside
its neighbours'.
- **A turned edge raised on one face only.** The crop top's fold relief was added to the outer face and not the
  facing, and they meet in one island at the fold: 7,865 steps. Raise both faces as a function of the distance from
  the fold: 0.
- **A traced seam that jogs.** The cutoffs' outseam UV cut follows the mesh edges and moves 8 mm sideways within
  10 mm of height. After smoothing over 5 mm, the nearest-sample arc length still jumped 4–7 mm between texels
  0.26 mm apart, and the pucker ridges, phased by that length, stepped 0.3 mm. A seam that should run straight is
  now drawn straight (rays toward the middle at the cut's mean depth) instead of traced. A line's bends need a
  radius above its field's reach.
- **Past a line's end, the side is noise.** Which side of a line a texel is on (`kd_sided`'s sign) flips at
  random beyond the line's ends, so one-sided welts and rows jumped where the outseam and inseam meet the raw cut.
  Fade one-sided features over ±1 mm of the arc length's ends. Decide the side by sign, one side per line, not by
  height: an inseam runs level through the crotch.

After these, 46 of 2.5 million denim texels step (the hem lip behind the crotch). Another 870 are the threads left
across the rips, which are steep on purpose, like stitching.
- Evidence: `tools/texture_mosh_pit_top.py` (`side_line`, `Canvas.front_of`, `seam`); scratch
  `steps_diag.py` runs, 2026-11-28
- Status: folded into the skill's references/texturing.md §2 and references/failure-modes.md (2026-11-29)

### 2026-11-28 · Textures · Construction lines from mesh edges are texlib functions
The Mosh Pit cutoffs were the second garment to draw seams from the mesh's own edges (the Y2K jeans the first), so the
steps moved into texlib:
- `edge_seams(obj)` and `edge_kinds(m, faces, seams)` sort edges into UV seams, region borders and free edges, with
  their two regions sorted.
- `lines_of(m, edges, pick)` gives the chains whose edges pass `pick(kind, r1, r2, midpoint, direction)`.
- `smooth_line` and `line_samples` smooth a chain and sample it. Snap the smoothed line back onto the surface.
- `kd_sided_near` is `kd_sided` with `kd_near`'s voxel test first.

Pass a panel's own faces to `edge_kinds` to get its outline without its walls. The Y2K script keeps its own copy, since
it passed in game.
- Evidence: `tools/texture_mosh_pit_top.py` `line_fields`; `python -m unittest tests.test_outfits` 98 OK (2026-11-28)
- Status: folded into the skill's references/texturing.md §1 and SKILL.md (texlib row) (2026-11-29)

### 2026-11-28 · UVs · A raised panel's walls lay out as strips along its outline
shoelib's raised panels stand one quad on each outline edge, each with four vertices of its own, so the edges render
hard. Unwrapped, every wall is an island of one quad: the Mosh Pit cutoffs' pocket edges, coin pocket, fly, yoke and
back pockets have 1,268 walls between them. `uvlib.wall_strips(walls, tops, uvl, density, seg_len)` chains them by
their shared top corners and lays each as a trapezoid side by side. The chain is cut every 0.12 m [mine] and each unit
is mirrored to wind as its panel. `pack_outlines(..., units=)` then packs each unit as one rigid rectangle: 21 units
in place of 1,268 specks, all at density 1.0 (p5–p95 1.00).
- `wound_wrong` counts walls still against the panel after that. The two on the yoke are slivers 0.15 mm tall at
  tight inner corners, folded in the model itself (their normals point the opposite way from the walls beside them).
  They're invisible; anything larger there would be a modelling fault.
- Evidence: `tools/uv_mosh_pit_top.py`; `projects/mosh-pit-top/review/stage5-uv.json` (info, "walls")
- Status: folded into the skill's references/uv-layout.md (step 6) and SKILL.md (uvlib row) (2026-11-29)

### 2026-11-28 · UVs · Fill the map: give high density only to the face that carries the art
The first Mosh Pit top layout filled 54% of the map at 3,726 texels/m. Two islands used high density where nothing
needs it:
- The belt's badge piece is cut from a closed band. At badge density all the way round, its edges and the inside face
  against the shorts took 418 cm² of map at the base density. Two more lengthwise cuts (`ring_cut`'s grid loops) along
  the outer face's top and bottom left 37 cm² of face at 2.7, which is 270 cm² of map.
- Straight bands (rims, waistband, fringe) were pinned with the cloth's grain. Letting them turn, as the tee's do,
  put the 874 mm waistband upright along the map's edge.
Together: 55.7% and 3,791 texels/m with the badge and pin art raised from 2.5 to 2.7 (9.3 to 10.2 texels/mm). Y2K
filled 67%, Sock Hop 62%.
- Pick a badge's cut rows by height, not by flatness. The band bulges across its width, so the rows within 0.6 mm of
  its farthest point were 16 mm of a 43 mm face.
- Check where the loops sit before placing anything on a belt. Plan §5.7's centre-back badge sat under the centre-back
  loop (x −5.5 to 5.5 mm); centred in the gap to the next loop it is at x −66 [mine, to show the user].
- Evidence: `projects/mosh-pit-top/review/stage5-uv.json`; the runs of 2026-11-28 (scratch)
- Status: folded into the skill's references/uv-layout.md (step 6) and references/modelling.md ("Straps on a surface": check the loops before placing a badge) (2026-11-29)

### 2026-11-28 · Export · The export steps are a library: exportlib.py
Every outfit's export script was a copy of the one before (Aerobics, Y2K, Sock Hop dress, Sock Hop shoes). The steps
they share are now `scripts/exportlib.py`: `export_item(project, collections, meshes, unique=, apart=, joints=)` copies,
splits n-gons in UV space, joins, gates UV winding and crossings at rest (with the by-design counts), runs check_garment
in the export scene, writes the GLB and refuses a mesh over 65,535 vertices. A mesh whose name ends in `_Skin` gets a
black COLOR_0 and keeps the body's UVs. `tools/export_y2k.py` and `tools/export_sock_hop_shoes.py` call it now, and
`tools/export_mosh_pit.py` was written on it. Re-exported on the library, all four items' GLBs are the same content as
the shipped ones (`inspect_build.py glb-compare` against the shipped GLB with its LODs dropped: tangents 1e-4). The only
difference is the close-up mesh's `LODDistance`, which make_lods sets afterwards. The shipped files were put back.
- Still copies: `export_dorothy.py` (texture tiling, split_off), `export_aerobics.py`, `export_sock_hop.py` (cloth,
  proxies, backs). Move them onto the library the next time each is touched, and compare the same way.
- Evidence: the four glb-compare runs, 2026-11-28 (scratch); `tools/export_mosh_pit.py`
- Status: folded into the skill's SKILL.md (library table, stage 7) and references/blender-recipes.md §4 (2026-11-29); export_dorothy.py, export_aerobics.py and export_sock_hop.py are still copies

### 2026-11-28 · Build · A partial test bundle loses its bag with the item that owns it
The bag (`loot.json`, delivery container) belongs to one member project; the others say `"delivery": "none"` and go in
it. A test bundle without the bag's owner builds without error and gives an empty TreasureTable.txt: nothing reaches
the game. For the Mosh Pit boots-only test (1.0.0.1) the boots' loot was set to `"direct"` (into the tutorial chest).
Put it back to `"none"` when the bag's item rejoins the bundle. Check the built TreasureTable.txt before deploying.
- Evidence: `projects/mosh-pit/src/Public/MoshPitOutfit/Stats/Generated/TreasureTable.txt` (empty at the first build)
- Status: folded into docs/windows-workflow.md ("Create a project", loot delivery) and the skill's references/failure-modes.md (2026-11-29); the builder still doesn't refuse a bundle whose members all say none

### 2026-11-28 · Reference · Brief: the spec's thread and wear colours disagree with the pictures
- The spec's item 11 says "dark topstitch along shaft quarter, toe/vamp seam and back stay" and the plan put the
  thread on Cloth_Secondary with the lining. Images 12-14 draw every row pale: the welt's dashes nearly white, the
  straps' and seams' a pale tan.
- The palette lists the boot's black (#222223), the rubber, the pewter and a tan thread (#8A7455), but no colour for
  the pale crackle and scuffs that cover the boots. Measured on image 12: #A69F99 to #CEC5BB, a pale warm grey.
- Its "6.3 toe seam, 11.9 upper vamp" are heights with the foot lifted on the drawn platform (plan 5.1) and don't
  say where on the foot the seams run. I read the toe cap and vamp seams off image 14's side view (67 and 87 mm
  behind the toe) and the heel counter off images 13 and 14 (they disagree: 72 and 49 mm ahead of the heel).
For the next revision: ask the spec to give each colour that covers a visible share of the item (wear, crackle,
thread) a palette entry, to check the words against the pictures, and to place seams by distance from the toe or
heel along the foot.
- Evidence: `tools/texture_mosh_pit_boots.py` (TARGET, CAP, VAMP, COUNTER and their sources)
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Texture · Pale wear on a near-black dye needs a channel of its own
The game multiplies BM by the dye, so under a near-black default a texel can't get paler than that dye, however
high its tone. The Mosh Pit boots' pale crackle on Leather_Primary (soot black, plan 5.4) came out as faint dark grey
lines even at tone 0.90 on a 0.40 leather: invisible from a step back. The same cracks, scuffs and thread on
Leather_Tertiary, solved so a crack's core is the reference's #B8AFA8, read as the reference's pale crackle. Ramp a
wear texel's tone from near black (0.04) where it joins the leather, so the channel switch leaves no edge.
- Cost: the wear is its own dye, and a dye sets it. All 108 dyes in the game's bank (Shared.pak
  `[PAK]_DYE_Colors/_merged.lsf`) set Leather_Tertiary. On most it is a dark brown or grey near the dye's main
  leather, so the cracks go dark and fade much as the greyscale wear does. On a few they stand out: near white on
  PurpleRed_01 and the White* dyes, peach on IceCream_04, red (#BC2626) on grey leather on YellowRed_01. The pale
  crackle shows as drawn only undyed. The top item's thread is Leather_Tertiary too, so one dye recolours both.
- The user, 2026-11-28, first: B "if the cracks in A could get dyed some bizarre color", then: "let's go with A but
  with the option of going back to B if I don't like it in-game". `--wear=grey` is the way back.
- Evidence: `tools/texture_mosh_pit_boots.py --wear=tan|grey`; `projects/mosh-pit-boots/review/stage6-boots-textures-ab.png`;
  the dye bank, extracted to `reference/game/dyes/DYE_Colors.lsx` (ignored)
- Status: folded into the skill's references/texturing.md §2 and references/failure-modes.md (2026-11-29); the user chose A (its own channel) with B as the way back, on a Blender preview of the first build's boots; it was never judged in game and that build is shelved

### 2026-11-28 · Texture · Lines that follow no edge, a crack network and a sole's grid are texlib functions
- `tl.level_chains(m, value, faces)`: where a per-vertex field crosses zero, as polylines ready for
  `sample_chains`. A toe cap seam is a plane through the toe box, a heel counter a circle in side view. The seams can be
  moved by editing two points, with no remesh and no rebake.
- `tl.kd_near(samples, pts, radius)`: `kd_query` for the points near a line only (a voxel test first), so a short
  seam over a large piece costs only the texels near it.
- `tl.sole_grid(m, tris, K, stations, ref_k)`: a `shoelib.build_sole` sole's station and profile place per corner,
  with each station's profile arc length. Moved from Derethee's `sole_corners`, which now calls it; on Derethee's sole
  it gives the same s and k at every one of 19,350 corners.
- `tl.crackle(p, cell, seed, warp)`: the distance to the walls of a warped Voronoi tiling in 3D. The walls cut by the
  surface close into polygons, as a dried finish cracks. Where a wall runs nearly along the surface it shows as a
  wide pale smear, which worn boots show too.
- Evidence: `tools/texture_mosh_pit_boots.py`; the sole check run 2026-11-28 (scratch `check_sole_grid.py`)
- Status: folded into the skill's references/texturing.md §1 and §2 and SKILL.md (texlib row) (2026-11-29)

### 2026-11-28 · UVs · A tall boot's upper lays out as one shell cut down the back
The Mosh Pit boot's upper (shaft to the sole line, rolled rim included, 4,035 faces a side) unwrapped MINIMUM_STRETCH
as one island after a single cut down the centre back (x 95.7–98.4 mm): no folds, no uneven islands, face density
p5 0.92 and p95 1.13. The flattened shell looks like a one-piece boot pattern; the instep and toe checker stays square.
The facing (the collar's first row, turned in under the rim) shares the rim's region, so it is found as the collar
faces on the free edge and straightened by face set (`straight_faces`): one strip 417 × 20.5 mm. Whole item at 4096:
6,963 texels/m on the leather, straps and sole side; fill 63% (Sock Hop's shoes: 39.7%).
- Evidence: `tools/uv_mosh_pit_boots.py`; `projects/mosh-pit-boots/review/stage5-uv.json`, `stage5-boots-uv.png`
- Status: folded into the skill's references/uv-layout.md (step 2) (2026-11-29)

### 2026-11-28 · UVs · A UV relayout wasn't reproducible: cut_topology walked sets of BMesh elements
Three runs of `tools/uv_sock_hop_shoes.py` gave three UV hashes. The sock's cuts moved 4–8 edges and the sole's 2
between runs, and the pack moved with them. `uvlib.cut_topology` iterated Python sets of BMesh vertices and edges,
whose order follows memory addresses, so the boundary loop `disc_cuts` starts from changed. Sorted by index, two runs
give the same seams and the same `uv_hash`. The Aerobics footwear and Y2K jeans gave their old hashes before and after.
So a relayout is now a fair test of a refactor. A rerun of the Sock Hop shoes with `--save` would change the shipped
layout (the sock's cut), so rebake after it.
- Evidence: scratch runs 2026-11-28 (sock 8 edges from the old run; sorted runs identical, hash cea7eac9…)
- Status: folded into the skill's references/uv-layout.md ("Gate") and references/failure-modes.md (2026-11-29)

### 2026-11-28 · UVs · The seam helpers and the stage-5 run are uvlib functions now
Moved from the shoe scripts, which each had a copy: `split_spec`, `seam_cost` (was `path_cost`), `line_pen` (was
`back_pen`), `point_pen`, `group_seams`, `cut_each`, `cut_x_mm`, `sole_ring_cuts` (a `shoelib.build_sole` side cut at
the heel and toe stations), and the run itself: `lay_out` (unwrap, refold, straighten, scale, report uneven islands),
`pack_item`, `mirror_item` (unflip, mirror, the group attribute). `uv_sock_hop_shoes.py` uses all of them and
reproduces its hash and seams; `uv_aerobics_footwear.py` and `uv_y2k_jeans.py` use the helpers with identical UVs. The
jeans keep their own `split_spec` (pieces without a twin). The boots' script is 185 lines, docstring included.
- Evidence: hashes before and after, 2026-11-28; `tools/uv_mosh_pit_boots.py`
- Status: folded into the skill's references/uv-layout.md ("Method") and SKILL.md (uvlib row) (2026-11-29)

### 2026-11-28 · Skinning · The game's sneak bends the toes 69°: a 90° toe fan folds a thick sole
The footwear rule's numbers came from the walk, run and sprint. The other HUM_F loops bend the foot further
(`python tools/anim_poses.py <loop.dae> HUM_F` now prints the ankle and toe bends; either foot, degrees):

| Loop | Ankle up | Pointed | Toes | Knee |
|---|---|---|---|---|
| sneak (`STAT_Sneak_Combat_01_Loop`) | 27 | 0 | 69 | 149 |
| sneak walk | 45 | 39 | 30 | 101 |
| jump (cast) | 57 | 61 | 40 | 135 |
| landing / fall | 46 / 45 | 13 / 32 | 23 / 31 | 104 / 151 |
| kneel beside corpse | 0 | 42 | 26 | 158 |
| run / sprint | 24 / 16 | 38 / 40 | 34 / 32 | 101 / 135 |

A smoothstep over s degrees folds past s/1.5, so the Aerobics toe fan (45-135°, 90°) folds past 60°: in sneak the
Mosh Pit boots' 26 mm lugged sole folded at the ball (6,759 sole/sole pairs over the loop, 3,070 upper/sole, 10,089
upper/upper over the vamp). A fan of 20-160° (140°, holds to about 93°) took all three to 0, with no change to the
floor numbers. Test footwear in sneak, not only the run: it's the loop players hold longest.
The front ramp the same way: 10-85° folded the instep in the jump (57° up; 178 upper/upper pairs) and the sneak
walk (45°; 262). 10-100° took them to 0 and 27. Starting it at 5° instead put the shaft's front under the top straps
partly on the foot, and their crossings in the walk and run doubled. Behind, the ramp can't run past the welt's
angle (about 110°): at 30-150° the upper and the sole sheared against each other there (17,234 pairs in the kneel).
The remaining upper/strap pairs are 0.18-0.34 mm deep in the walk, run and sprint (0.93 in the jump), under a pixel.
- Evidence: trials v0/v2 (`tools/check_mosh_pit_boots_poses.py`, loops idle..corpse at 0.2 s, scratch JSONs in
  `temp/mp-boots/`); `tools/anim_poses.py` `ankle_flex`, `toe_bend`
- Status: folded into the skill's references/skinning.md ("Closed footwear"), references/footwear.md §5 and references/failure-modes.md (2026-11-29); from the first build's pose checks in Blender, never judged in game; the rebuilt boots use FootwearWeights' defaults

### 2026-11-28 · Skinning · A tall boot in the kneel and the deep crouch: what weights can't fix
Two faults stay in the Mosh Pit boots after the ramps were widened, and both are the pose's own:
- **Kneel** (`CUST_KneelingBesideCorpse`, foot pointed 42°): the shaft's back wall stands 5.6 cm behind the ankle and
  spans 46° of angle between the welt and z 0.10. Pointing the foot swings the heel counter up into the shaft, the
  back crumples (about 16,000 upper/upper pairs over the loop), and the Achilles comes through it. The bare heel
  crosses the shin there too (218 poses with the bare feet into the body). In the renders the back crumples against
  the buttock, and no skin shows. The ramp can't widen past the welt (entry above).
- **Deep crouch** (sneak, kneel, fall; knee 149-158°): the rim goes up to 49 mm into the back of the thigh, where the
  bare calf goes 37-45 mm in the same frames. The boot adds the rim's 9-10 mm stand-off.
The drawn shin never came through the shaft in the walk, run, sprint, sneak or jump: its margin stayed at 3-4 mm. So
the lower leg needn't be replaced (entry below). The floor: the boots sink 3-14 mm more than the bare foot while it
stands (walk 36 against 22 mm, sneak 15 against 11); the Sock Hop shoe sank 47-64 mm in sneak. In the kneel the
toe box goes 25 mm into the floor, where the bare foot's top lies on it, because the boot is longer and deeper.
- Evidence: `projects/mosh-pit-boots/review/stage4-boots-poses.json`, `stage4-boots-poses.png`; the rim depth from a
  scratch probe (`temp/mp-boots/diag_rim.py`)
- Status: folded into the skill's references/footwear.md §4 and §5 (2026-11-29); shown at the first build's stage-4 gate; the user: "Looks good. Proceed" (2026-11-28), weights saved; that build's approvals no longer stand

### 2026-11-28 · Skinning · A rigid buckle on a bending joint: stiffen the leather under it, not the buckle
The Mosh Pit boots' lowest buckle sits on the outer ankle bone, where the upper's leg share runs from 0.1 to 0.75 across
its 31 × 42 mm footprint (0.65 apart; the three on the shaft: 0). Rigid on the strap's weights at its centre, it
crossed its strap in every pose, idle included (496 pairs over the loop; walk 850, sneak 4,103). Fitted vertex by
vertex to the strap instead, the frame and its prong crossed each other (900 in sneak walk) and the frame bends.
What worked: `sl.stiff_patch` blends the shell's weights to the buckle's own set within 28 mm of its centre, back to
its own by 50 mm [mine]; the straps are fitted to that shell as before, and the buckle takes the set. Every buckle
crossing went to 0, with no other count worse except 110 body pairs in sneak walk. Stiffening the straps as well, or
every buckle's patch, put new strap crossings at the patches' edges (walk 65 to 216). So patch only where the
weights under the part vary (`--patch-vary`, 0.02).
- Evidence: trials v0, v1, v4, v8, v9 (`tools/skin_mosh_pit_boots.py`, `tools/check_mosh_pit_boots_poses.py`)
- Status: folded into the skill's references/skinning.md ("Give one weight function to parts that meet"), references/failure-modes.md and SKILL.md (skinlib row) (2026-11-29)

### 2026-11-28 · Skinning · The angle-round-the-joint footwear weights are a library class (FootwearWeights)
`sl.FootwearWeights(rig, front, back, core, core_t, toes, toe_reach, toe_core)` holds the Aerobics method (its
`from_shin`, `leg_share`, `toes_share`; calling it gives a point's finished weights). `tools/skin_aerobics_footwear.py`
uses it and its seven pieces' weights came out identical, vertex for vertex (dumped before and after, 2026-11-28).
The Mosh Pit boots are its second user. `toes=None` leaves the foot on Ankle alone.
- Status: folded into the skill's references/skinning.md ("Closed footwear"), references/footwear.md §4 and SKILL.md (skinlib row) (2026-11-29)

### 2026-11-28 · Modelling · A strap at the leather's own thickness reads as tape
The Mosh Pit boot straps at the spec's leather thickness (2.4 mm) with square edges looked "rather thin, almost
tape-like" to the user, and the 3 mm deep buckle frames too thin. A strap reads by its edge: the spec's edge table had
already put the straps' tops 4.5 mm over the boot ("0.45 over boot"), which I had read as a stand-off. `ml.strap_n` and
`ml.lay_strap` now take a thickness per row across, so the edge rows can be thinner and bevel the edge. A/B/C sheet:
A 2.4 mm square, B 4.2 mm bevelled with 4.5 mm deep frames, C 5.5 mm with 6 mm frames and image 12's 4.5 mm rims.
Read a spec's ease for a strap as where its outer face is, and bevel every leather strap's edges.
- Evidence: `projects/mosh-pit-boots/review/stage3-boots-straps-abc.png`; `tools/create_mosh_pit_boot_straps.py`
  (`--look`)
- Status: folded into the skill's references/modelling.md ("Straps on a surface") (2026-11-29); the user picked C ("go with C", 2026-11-28) on a Blender sheet of the first build, whose approvals no longer stand

### 2026-11-28 · Modelling · Boot straps in a plane, and the buckle frame in meshlib
The Mosh Pit boot straps (`tools/create_mosh_pit_boot_straps.py`) each lie in one plane: level for the upper three,
tilted 23° for the one over the instep. Rays cast in that plane from the shaft's middle find the outermost surface
(upper or sole) for five rows across. The rows are bridged over dips at 1 in 2 (Sock Hop's strap), and `ml.lay_strap`
settles the strap. Ends are placed by their side-view y on each side, read off the diagram, so the
buckles landed within 1 mm of 01's (S1-S3; the tilted S4 5 mm). The belt's buckle frame moved to meshlib
(`ml.bent_frame`, `ml.bend_radius`, `ml.buckle_frame`); the belt's mesh came out identical, vertex for vertex. Cost:
at the belt's 3 mm sections a 31 × 42 mm buckle with its prong took 1,172 triangles. Sections every 8 mm on the
straight bars, 4 round each corner and an 8-sided prong take 560, and the straps at 4.5 mm stations 634 each
(0.05 mm sag on the shaft's front). The boots came to 42,866 triangles a pair.
- Evidence: `projects/mosh-pit-boots/review/stage3-boots-straps.json`, `stage3-boots-straps.png`; the belt's before and
  after dumps compared 2026-11-28 (scratch)
- Status: folded into the skill's references/modelling.md ("Rigid hardware": bent_frame, bend_radius, buckle_frame, what a buckle costs), references/footwear.md §3 and SKILL.md (meshlib row) (2026-11-29); placing straps by rays in a plane was replaced by straps made flat and worn (references/footwear.md, opening)

### 2026-11-28 · Reference · Brief: the boot straps' tails and the lowest strap
- Tails: the spec gives 1.2-1.7 cm past the buckle; diagram 01 draws 24 mm past the frame and images 13 and 14 about
  3 cm. I took 01's.
- Diagram 01, like 02, draws the lowest strap level; the spec and images 12-14 run it diagonally over the instep.
- 01's back view draws the straps and buckles as if seen through the shaft. Image 13's back view shows nothing crossing
  the back, so the straps end on the inner side a quarter of the depth from the back.
For the next revision: ask for each strap's two ends (where it starts on the inner side, how far its tail runs past
the buckle) as numbers in the spec, and have the back view draw only what shows from behind.
- Evidence: 01's left view traced 2026-11-28 (buckle centres y -44 mm, the lowest -33; tails to -84 and -74);
  `projects/mosh-pit-boots/review/stage3-boots-straps.png`
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Planning · Replacing the lower leg under a closed boot buys pose room, not height
The user offered the Sock Hop route (a reshaped lower leg) for the Mosh Pit boots. Under a closed boot it changes only
what the hidden leg can do. Masking `shins` keeps the shin from poking through a stiff shaft when the ankle bends.
It can't give back the drawn foot's height: the floor and the knee stay put, so the sole's 26-53 mm still comes out of
the upper. The cost is a skin band above the rim, because HUM_F's `shins` region reaches 0.4-2.4 cm above a 35.4-36.7 cm
rim [measured], and that band needs a skin twin per race with its own skin material (the Sock Hop tiefling lesson). My
proposal: keep the leg drawn, and take this route at stage 4 if crouch or sneak shows the shin through the shaft.
- Evidence: shins region top z 0.364-0.371 against the rim (`tools/create_mosh_pit_boots.py`, RIM_*); the user's
  suggestion, 2026-11-28
- Status: folded into the skill's references/footwear.md §1 (2026-11-29); measured at stage 4 (2026-11-28): the shin never came through the shaft in the walk, run, sneak or jump (3-4 mm margin), so no swap unless the game shows otherwise (entry "A tall boot in the kneel...")

### 2026-11-28 · Review · Hide the masked regions in review renders; cut a plan view
HUM_F's bare sole sits 6.8 mm under z 0, so under a boot built on the floor the hidden foot showed pink through every
lug groove of the "sole from below" view. In game `feet` is masked. `render_mosh_pit_review.py --hide=feet` drops those
body faces as the game does. A plan view from straight above shows the thigh, not the boot, and its picture's turn is
undefined (the camera's up axis is parallel to the view). Tilt the view 1° (direction (0, -0.02, 1)) and clip above the
ankle (the view's `cut_z`), with the body off.
- Evidence: `projects/mosh-pit-boots/review/stage3-boots-shell.png` (first render showed the pink; rerun with `--hide`)
- Status: folded into the skill's references/modelling.md ("Review and gate") and references/failure-modes.md (2026-11-29)

### 2026-11-28 · Modelling · Boot shell on shoelib: drawn shaft sections, a lugged sole, and three traps
The Mosh Pit boots' shell (`tools/create_mosh_pit_boots.py`, 33,314 tris a pair, 0 crossings):
- `sl.Solid(leg_tree, hulls=...)` takes one convex section per `SHAFT_Z` (the diagram's lines joined with the leg's
  sections ±15 mm, offset 5-7 mm) instead of the leg's own rays. With the leg's single section the calf above came
  within 3.1 mm of the outer wall. The ray-cast path is unchanged.
- The lugged sole is in the library now (`sl.lug_pattern`, `sl.build_sole(lugs=(pattern, (y0, y1) flat, depth))`), from
  Derethee's boots, which keep their copy.
- A sole profile with fixed heights crosses itself where the sole thins round the toe: 436 self-crossings at y
  0.156-0.164. Scale every height by min(1, height here / full height).
- The smooth union (`K_FILLET`) swells where the foot box's back meets the shaft's back. The heel stood 6 mm too far
  back (28.62 cm long) until `FILLET_FADE` 0.040 faded the fillet there (28.23).
- The collar's roll adds its own height (`ROLL`, 4.8 mm up). Lower the collar line by that much, or the rim lands
  above the spec's heights (it reached h 372 against 366.7).
- Evidence: the script's OUT lines; `projects/mosh-pit-boots/review/stage3-boots-shell.png`
- Status: folded into the skill's references/footwear.md §3 and SKILL.md (shoelib row) (2026-11-29)

### 2026-11-28 · Reference · Brief: draw a boot's tread on the floor, not under the bare foot
Both Mosh Pit fit diagrams stand her on the boots: the tread lies 32 mm under her bare sole (02's outer view: ball
-32, heel -48 mm) and the welt about where the bare sole is. In game the tread is on the floor and the ankle stays put
(`footwear.md` §1), so the sole's height comes out of the upper. Kept to the drawn sole (26 mm under the ball, 53 at the
heel) and the drawn strap heights, the upper between the welt and the lowest strap is about 3-5 cm shorter than drawn,
and the welt rises 27 mm toward the heel. For the next revision: draw footwear with its tread on the bare sole's line,
the foot inside where the sole's top lets it be, and give the sole's thickness as a separate number.
- Evidence: `projects/mosh-pit-boots/review/stage3-boots-shell.png` (the 01 and 02 overlays)
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Reference · Brief: the Mosh Pit boot sheets disagree with each other
Four places where the boot's references didn't agree or couldn't be read:
- Diagram 02 draws the shaft at the ankle 89 mm deep (h 150: y -11.7 to -101); diagram 01 draws it 116 (+3 to -113).
  Images 13 and 14 show a straight shaft, so 01 was used.
- 02's outer view draws the lowest strap level (h 97-130). The spec and images 13/14 run it diagonally across the
  instep (about 23° in side view).
- Images 13 and 14 aren't at the spec's scale: their strap spacing matches it, but the shaft is taller.
- The spec's "Welt ~0.4 fore, ~0.6 heel" gives no unit or reference point.
For the next revision: ask for each footwear item's sections (depth and width at named heights) once, in the spec, and
have every diagram drawn from them; ask that the lowest strap's angle be stated; give every size with its unit.
- Evidence: scratch traces of 01 and 02 (temp/mp-boots/), 2026-11-28; `C:\src\bg-outfit-fitter\outfits\indigo-punk-cutoffs\spec.md`
  item 11
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Skinning · A facing copies the panel's surface, not its nearest vertex
The crop top's armhole facing (9 mm deep, 1 mm inside the panel) took its nearest panel vertex's weights, the tee's way,
and crossed the back panel at the bottom of the armhole in every idle frame: 257 crossing pairs in idle, 154 in walk.
Interpolated from the panel's nearest surface point (`fitted_top_weights(trims="surface")`, as the cutoffs' facings
already were): 140 and 65, the torso through the top in walk gone, and the facing at most 0.9-1.0 mm past the panel,
from 1 mm inside, under the arm [measured]. The tee keeps "vertex" (passed in game; its output unchanged).
- Evidence: `tools/skin_mosh_pit_top.py` (TRIMS); scratch measurement of the facing against the panel in idle, walk,
  run and sneak, 2026-11-28
- Status: folded into the skill's references/skinning.md ("Sleeved tops") (2026-11-28)

### 2026-11-28 · Review · Judge a rigid piece on cloth in its own frame
The loop check put the crop top's cloth 8-10 mm "through" the pins (its plane and nearest-surface metrics, which spike at
rounded edges, as its notes warn). In each pin's own frame (the inverse of its blended matrix) the cloth under a pin
rises at most 1.95 mm in any pose (the badge's rim, arms in a T with the shoulder blades) and 0.85 mm or less under
the small pins, while the faces stand 2.7-3.6 mm over the cloth at rest [measured]: nothing shows. A rigid piece's test
is the cloth's rise toward its face, against rest, not crossings at its 0.25 mm lift.
- Evidence: scratch `pin_rise` measurement 2026-11-28; `projects/mosh-pit-top/review/stage3c-top-loops.json`
- Status: folded into the skill's references/skinning.md ("Test in poses") (2026-11-29); the measurement is still a scratch script, not in skinlib

### 2026-11-28 · Modelling · A badge wider than the cloth is flat: fit its back to the cloth, not a plane
`ml.dome` stands a piece on the plane over its rim's highest point, which suits buttons. Under the Mosh Pit's 7.1 cm
badge the cloth falls 12.9 mm away below the rim's two sides (her breast's curve across, about 52 mm round) and lies
within 0.6 mm of the centre's height at the top and bottom [measured]: a flat disc stands up to 14.2 mm off at its sides,
and a bump under its middle (the nipple outline under the 3.3 cm pin) lies above a plane through its rim. `ml.badge`
fits a quadratic to the cloth under the whole disc, scales its curvature by `bend`, raises it until the cloth clears,
and stands a wall from the cloth to the first ring. Bend 1 gives a 0.8-4.1 mm edge, bend 0.5 gives 1.0-7.9 mm. The four
small pins' cloth is flat to 1.6 mm, and any bend does for them. Shown the three, the user picked bend 1 ("`A` looks
the best to me"; my pick had been 0.5).
- Evidence: `tools/create_mosh_pit_pins.py`; `projects/mosh-pit-top/review/stage3c-pins.json`,
  `stage3c-pins-flat-a.json`, `stage3c-badge-abc.png`
- Status: folded into the skill's references/modelling.md ("Rigid hardware") and SKILL.md (meshlib row) (2026-11-28)

### 2026-11-28 · Skinning · The tee's weights are a library function now (fitted_top_weights)
The crop top needed the Y2K tee's weighting (panels from skin the arm barely moves, smoothing in the armpit and where
the cloth bridges, trims from the nearest panel vertex). Moved to `skinlib.fitted_top_weights` with the tee's numbers
as defaults; the tee's 19,984 vertices come out identical (dumped and compared before and after). Sleeves are optional.
- Evidence: `tools/skin_y2k_tee.py`, `tools/skin_mosh_pit_top.py`
- Status: folded into the skill's references/skinning.md ("Sleeved tops") and SKILL.md (skinlib row) (2026-11-28)

### 2026-11-28 · Reference · Brief: a pin drawn as a front-view circle on a sloping chest
The Mosh Pit diagram draws each pin as a circle of its spec diameter, facing the viewer. On HUM_F the cloth under the
pins faces 45° up (the bridged slope from shoulder to bust). The badge's axis is (0.49, 0.49, 0.72), so a true 7.1 cm
disc there shows from the front as a lens about 71 × 35 mm [measured]. A disc that faces the front can't sit there
either: its outer edge would be 9 cm in front of the cloth at her side (the cloth at x 131.5, h 1424 lies at y 36).
For the next revision: ask for each rigid piece's true diameter and which way its face points (front, up and forward,
outward), and ask Image 1 to draw it at its true size as it would appear on the body's surface. The spec's centres
were still right.
- Evidence: `projects/mosh-pit-top/review/stage3c-pins.png` (the overlay), `stage3c-badge-abc.png`; the axis is
  `ml.badge`'s settled one, printed by `tools/create_mosh_pit_pins.py`
- Status: nothing to fold: a note on the old outfit reference brief, which docs/reference-pack-workflow.md superseded on 2026-11-29 (the pack is now measured before modelling; its "Why the old way failed" cites these notes) (2026-11-29)

### 2026-11-28 · Reference · Brief: what the Mosh Pit reference pack gave, and where the brief fell short
First pack made from the revised brief (fit diagrams on our sheets). What worked: the body fit diagram (01) reads
straight off as millimetres, and the crop top's V, back scoop and hem came out within 0.3 mm of its lines; the spec's
edge table, [seen]/[inferred] marks and pin centres (distance out and height, given unasked) went straight into the
scripts; the flat badge art (22) is to scale, about 52 px a cm; the diagram's five pins match the spec's. Where it fell
short, each now a rule in the brief:
- No shoulder-top heights in the body table, so the straps were drawn at 154.0 inside her trapezius (157.0 beside the
  neck) [measured]. The table now has the top of the shoulder; over-the-shoulder parts lie on the outline.
- The diagram and the spec disagreed and nothing caught it: straps 60.5 mm wide against the spec's 6.6 cm, and the
  belt keeper the spec describes isn't drawn. Step 3 now measures Image 1 against the spec (2 mm, [mine]).
- Fringe strokes and crossing lines on the hems cost a misread key (the back-hem kink, 2026-11-27 entries). Image 1
  now asks for continuous edges only, fringe as one dashed line, and hex values in the key.
- The crop-top close-up (06) adds rips and heavy fraying the spec and turnaround don't have. The spec now lists wear,
  and the images show it only where the spec does.
- Our side: each view's centre column had to be fitted by eye; the formulas are now in the doc.
Not judged yet: the detail diagram (02) and images 09–20 (boots, glove, wraps aren't built).
- Evidence: `projects/mosh-pit/reference/spec.md` (belt item 4, edge table "Top shoulder edges");
  `reference/game/mosh-pit/01-body-fit-diagram.png`; `tools/create_mosh_pit_top.py` and `create_mosh_pit_belt.py`
  docstrings
- Status: folded into docs/outfit-reference-brief.md (box, "Reading the body sheet and a fit diagram drawn on it",
  "Why the brief asks for these"), the fitter's copy and reference/game/brief/ (2026-11-28)

### 2026-11-28 · Modelling · A relaxed top with a V-neck: hold what the membrane would slide, and round the edges
Three faults on the Mosh Pit crop top's first runs (162 self crossings), each found by plotting the half shell:
- The front panel's middle column, free in height, slid up past the V's tip and folded the cloth over into the
  opening. A cut with a reflex corner (the V's tip, 260° of cloth round it) lets a membrane's averaging pull the free
  boundary through it; the tee's crew neck had none. Hold the middle columns' heights, leave their depth free.
- The seams' vertices, free to slide in their planes, drifted to the armhole's corners: the shoulder seam's first
  vertex ended 17 mm from the neck point and its last 0.4 mm from the strap's corner (a 37° "tuck" there). Hold each
  seam vertex's place along the seam; the shoulder seam built over her ridge matched the relaxed one to 1 mm, so fix it.
- A turned edge's facing runs into itself where the edge turns with the cloth outside the turn (the back scoop's end
  rising into the strap, about 60° in a few mm). Round such a turn to a radius well over the facing's depth: here
  21.7 mm for a 6 mm facing, which moved the line about 2 mm.
Also: a point offset along her normal and then reset in x lands too close where she is steep (the neck point came
1 mm off her): step along the held line until it is the offset away. The gate now prints each edge's tuck and
tightest bend radius beside the crossings.
- Evidence: `tools/create_mosh_pit_top.py` (constrain, on_ridge, the neckline's mask, bend_radius, tuck); runs
  2026-11-28: 175 -> 162 -> 53 -> 43 -> 0 self crossings
- Status: folded into the skill's references/modelling.md ("A fitted top that bridges", "Turned edges") (2026-11-29)

### 2026-11-28 · Reference · A fit diagram can draw a strap inside the body: check its heights against her sections
The Mosh Pit fit diagram draws each crop-top strap's top flat at 154.0 cm. On HUM_F the shoulder's ridge (y −36 mm)
rises steeply into the neck there: 155.8 at x 74 mm, 157.0 at x 58 [measured], so a strap at 154.0 would lie inside
her trapezius. The diagram is a flat drawing over her front and back views; where her surface turns away from the
view, a drawn height can't be read off. Before taking a height from a drawing, cut her section there. The V and the
back scoop now run on up to her neck base (x 60 mm, 157.3 with the 4 mm offset) [mine]; the drawn widths and the
armhole's top corner (x 113, 154.4 on her shoulder) are kept.
- Evidence: `tools/create_mosh_pit_top.py` docstring and NECK_X/NECK_H; ridge heights measured from the workbench's
  HUM_F 2026-11-28
- Status: nothing to fold: replaced by the object-first method (references/modelling.md, "First: what object is it?"; docs/reference-pack-workflow.md): fit diagrams are no longer drawn, and heights are not read off a view (2026-11-29)

### 2026-11-28 · Tooling · The fitted-top steps are a library now (toplib)
The third fitted top (the Mosh Pit crop top) would have copied the Y2K tee's fit body and membrane a second time,
so they moved into the skill's `scripts/toplib.py`: the smooth fit body (`FitBody`), the cleavage hulls
(`FrontHulls`), the membrane (`relax`), ring and grid helpers, and the turned edges (`Shell`, `turned_edge`,
`strip_faces`). The tee and the Sock Hop top call it now. Both give the same meshes, bit for bit: every vertex and
face array dumped before and after and compared with `np.array_equal`.
- Evidence: `tools/create_y2k_tee.py`, `tools/create_sock_hop_top.py`; the dumps in the ignored `temp/toplib-check/`
- Status: folded into `.claude/skills/bg3-outfit-blender/SKILL.md` (library table) and `references/modelling.md`
  (2026-11-28)

### 2026-11-28 · Review · A big crossing depth between pieces can be a grazing touch: test inside the solid first
The posed check measures a crossing's depth along the outer triangle's own normal. At a narrow face that overstates
it. A belt loop's 2 mm end cap faces along the band, so the band's top edge brushing it read 11.4 mm "through" in
sneak. A ray-parity test showed the band going 0.4-0.8 mm into the 1.8 mm loop, so nothing came out of its face. The
other measures tried had faults too. The signed distance to the outer piece's nearest surface spiked on pairs with
few crossings, and an "out on the far side" test flipped at rounded edges, where the face normal points neither in
nor out. Keep one depth metric so stages stay comparable. Read a large value from a handful of pairs as a pointer,
and confirm it in the posed views or with an inside-the-solid test.
- Evidence: `tools/check_mosh_pit_cutoffs_loops.py` (`through_mm` the main number, `past_mm` as `near_mm`); stage 3b
  diagnostics 2026-11-28: the band's centre column (x 0.2 mm) 0.66 mm into the centre back loop in sneak-4.40, 0.81
  in run-1.10, no loop vertex inside the band
- Status: folded into the skill's references/skinning.md ("Test in poses") and references/failure-modes.md (2026-11-29)

### 2026-11-28 · Skinning · Loops over a standing-off belt: keep the garment's weights
Belt loops given the belt's weights where they lie over it, and the shorts' weights at their sewn ends, did not
help. At the centre back they crossed the band just as much: that crossing was the metric above, not the weights.
At the front, the shorts came 13.7 mm through the loops in sneak, against 5.0 mm on the shorts' weights alone, and
the skin 24.1 mm against 6.4. A loop is sewn to the garment, so it follows the garment.
- Evidence: stage 3b runs 2026-11-28 (`tools/skin_mosh_pit_top.py` comment after the buckle)
- Status: folded into the skill's references/skinning.md ("Give one weight function to parts that meet") (2026-11-29)

### 2026-11-28 · Modelling · Belt loops: build each as an envelope in an upright plane, not station by station
A belt that stands off the garment (a taut band over a hollow, a tail over the band) needs loops that wrap its edges
and come back down. Laid station by station along the garment's normal, with a ramp off each end, the Mosh Pit rear
loops cut the band's lower edge, which rests on the hip's shelf: there the normal tilts up about 25° into the band,
and settling lifted the ends 3-5 mm off the shorts, or made the strip zig-zag through itself (150 crossings). Built
instead in an upright plane square to the waist, the centreline is the outer envelope of the garment's profile
(with its raised details) offset by the strip's half thickness and the belt's profile offset by its room, each
offset as a circle, the inside corners rounded 1.5 mm: every loop sits 0.5-0.7 mm off what it lies on along its
whole length, with nothing lifted. Two more traps: a belt whose top comes within a few mm of the garment's top leaves
the loop no room to come down (it stood out as a tab), so end it flush at the belt's top; and take the belt's edges
across the loop's width where the belt slopes.
- Evidence: `tools/create_mosh_pit_cutoffs_details.py` `loop()` and its comment; stage 3b runs 2026-11-28 (loop gaps
  by height before and after)
- Status: folded into the skill's references/modelling.md ("Straps on a surface") (2026-11-29)

### 2026-11-28 · Modelling · Rigid hardware gets its own frame; a strap's edges can't kink in its plane
Mapped through the band's own (along, across, out) surface, the Mosh Pit buckle frame bent into a V at the centre
front, where the diagram's belt lines meet in a V (their tables are keyed by |x|). Metal is rigid: build it in a
frame of its own at the strap (here a cylinder round an upright axis through the band's curvature at the front, 258
mm), its back set off the highest surface under its rim. And a strap can't bend in its own plane, so smooth drawn
edge lines that meet in a corner (5° round the waist, about 12 mm at the front) before building it.
- Evidence: `tools/create_mosh_pit_belt.py` (the buckle section, EDGE_SIG); stage 3b sheets v1 and v2
- Status: folded into the skill's references/modelling.md ("First: what object is it?" part 2: a piece with a shape of its own is built in its own frame, a rigid thing stays rigid, a belt is a flat strap and then worn), where the 2026-11-29 method fold already put it; nothing added (2026-11-29)

### 2026-11-28 · Modelling · Smooth a ring as points, not as a radius over angle
Smoothing a belt row's radius r(θ) with a Gaussian over the angle, never moving inward, swelled it where the waist
curves most: 5 mm at the front in 12 passes, because the average of a convex r(θ) is larger than r. Smoothing the
row's points (x, y) instead and keeping the larger of the result and the requirement moves only the bumps: the lift
fell to 2 mm at most, where details lie under the band.
- Evidence: `tools/create_mosh_pit_belt.py` (the rows' smoothing); `ring_lift_mm` 5.05 -> 2.01 [measured]
- Status: folded into the skill's references/modelling.md ("Rings round a body part") and references/failure-modes.md (2026-11-29)

### 2026-11-27 · Skinning · Dead end: a fitted hem that grips the thigh
Where a thigh lifts high (sprint, sneak, kneel), it folds over the front of the cutoffs' leg opening and covers the
hem and fringe, as it does bare skin 2-5 mm out. Blending the last 30 or 50 mm above the hem to the skin's weights
25 or 40 mm lower on the thigh, so the hem would ride on the thigh, made it worse: walk went from no skin through the
shell to 12-14 mm, sit from 6.5 to 19-22, the stretch doubled, and the fringe in kneel didn't change. On skin-tight
shorts the hem keeps the skin's own weights; whether the crease shows is for the game to say.
- Evidence: `tools/skin_mosh_pit_top.py` `_zones` docstring; sheets `projects/mosh-pit-top/review/stage3a-cutoffs-loops.png`
  and `stage3a-cutoffs-crease.png`
- Status: folded into the skill's references/skinning.md (the Dorothy v2 list, "Smooth a fitted shell only where it bridges a crease") (2026-11-29)

### 2026-11-27 · Skinning · Trims past a piece's edge follow the skin; measure "past" along the piece, not off it
The Mosh Pit cutoffs' fringe cards and pocket bags run past the hem onto the thigh, 2-4 mm off the skin. Given the
hem's weights (each fringe column its top's, the bags the nearest hem's), the thigh came through them in the game's
walk and run; past the shell they now blend to the skin of their own leg (only that leg's triangles, or the inseam
fringe reads the other thigh). The blend runs on the distance past the shell's edge measured along the shell (the
offset vector with its normal part removed): measured straight, the belt loops, which stand 5 mm off the band, took
the skin's weights too.
- Evidence: `tools/skin_mosh_pit_top.py` (PAST); fringe walk/run 15.8/18.9 mm -> 0.0/2.0, bags 6.5/11.8 -> 1.8/6.6
  (`projects/mosh-pit-top/review/stage3a-cutoffs-loops.json`, scratch runs 3-4)
- Status: folded into the skill's references/skinning.md ("Blend between kinds by distance") (2026-11-29)

### 2026-11-27 · Skinning · Shorts: smooth the crotch as well as the seat
On fitted shorts the crotch's neighbouring vertices copy opposite thighs, and in run, sprint and sit the shell there
stretched 10-14 times its rest length while the bare skin under it stretched 3-6. Smoothing the crotch zone (z < 0.99,
|x| < 4 cm) with the leotard's seat zone brought it to 2-5 and took the folds out of idle and kneel, with no skin
through anywhere the baseline wasn't. Adding the groin (front, |x| < 6 cm) put the skin 26 mm through in run.
- Evidence: `tools/skin_mosh_pit_top.py` `_zones` docstring; A/B/C runs of `tools/check_mosh_pit_cutoffs_loops.py`
- Status: folded into the skill's references/skinning.md (the Dorothy v2 list, "Smooth a fitted shell only where it bridges a crease") (2026-11-29)

### 2026-11-27 · Review · Loop checks: a baseline at each piece's own offset, and depth only over the outer face
The cutoffs' gate check (`tools/check_mosh_pit_cutoffs_loops.py`) compares each piece with bare skin pushed out by
that piece's offset, with the body's own weights: 5 mm under the shell, 2 mm under the fringe. The fringe is
narrower than the body's triangles, so its baseline takes triangles with any corner under it (all corners found 2).
The skin's own crossings at the front hip crease (27 mm at 5 mm out in sprint, 26 in sneak) set what any cloth there
can do. For pieces crossing pieces, depth counts only the inner triangle's corners that lie over the outer triangle:
past the plane of a belt loop's 2 mm end wall, a shell triangle's far corner read as 15 mm through, while one loop
vertex in all the frames went under the shell, by 0.0 mm.
- Evidence: same script, `through_mm`, `make_base`; scratch diagnostic of loop clearance (rest min 0.29 mm)
- Status: folded into the skill's references/skinning.md ("Test in poses") (2026-11-29); through_mm and make_base are still only in the shelved tools/deprecated/mosh-pit-v1/check_mosh_pit_cutoffs_loops.py

### 2026-11-27 · Reference · Check hand-read outline keys against a pixel trace of the line
The user spotted a kink in the Mosh Pit cutoffs' back hem, her left leg only. One key of the hem table, read by eye
every 25 mm, sat 4.5 mm under the drawn line (95.9 at |x| 100, the line at 96.35), and the curve through it bent
there; her right's keys sat 4-6 mm low at 125-150 without a kink. A trace of the line's colour every 2.5 mm
(the run nearest the keys' curve; runs longer than 4 px are fringe strokes, so their top 2 px are the line), with
outliers dropped and a 5 mm local fit, gave keys every 12.5 mm within 1.4 mm of the line; the hem's column steps
then run -3.0, -3.6, -4.8, -5.7, -6.4, -6.4, -5.6, -4.6 mm with no jump [measured].
- Evidence: `tools/create_mosh_pit_cutoffs.py` (HEM back keys and note), `projects/mosh-pit-top/review/stage3a-cutoffs-back-hem.png`
- Where lines merge (the front hems, where the scoop and bag lines meet them) the trace jumps between lines: keep
  the hand keys there and check them on the overlay.
- Status: nothing to fold: replaced by the object-first method (references/modelling.md, "First: what object is it?"; docs/reference-pack-workflow.md): an edge is a flat cut with a few numbers fitted by script, not keys read by hand (2026-11-29)

### 2026-11-27 · Modelling · Panels on a coarse shell: smooth the copied faces, close the cut slivers
Panels cut from a 1 cm garment shell (`shoelib.ShellPanels.panel`) and the strap settle behind belt loops, from the
Mosh Pit cutoffs' details (`tools/create_mosh_pit_cutoffs_details.py`, review sheet
`projects/mosh-pit-top/review/stage3a-cutoffs-details.png`).
- **Facets show through a subdivided panel.** Subdividing the shell's faces linearly keeps their points on the flat
  faces, and a back pocket lit in the workbench showed each 1 cm face as a diamond. `panel(phong=0.75)` (now the
  default) moves the finished panel's points onto the shell's Phong surface (`smooth_point`, per face, so
  neighbours agree). Taubin normal noise on the back pockets, p50/p95: 1.25/2.47 deg flat, 0.57/1.21 at 0.75,
  1.11/2.41 at 1.0 (overshoot) [measured]. Placing the points during each subdivision instead folded the yoke where
  two cuts meet (17 self-crossings): move the whole cut panel at once.
- **Slivers where two cuts cross a face close together.** Their two walls stand on different normals and cross
  (2-6 self-crossings at the scoop edges' ends, about 0.1 mm edges). `panel(min_edge=0.2 mm)` (the default) closes
  outline edges shorter than that before the walls go up. With it the scoop edges run to 6 mm from the hem's top
  corner, as drawn. Without an end cut they still cross where the strip pinches between the scoop and the hem (38).
- **Polygon rounding.** `sl.rounded` (Chaikin) cuts a quarter of every edge off each corner per pass: on a
  five-corner pocket outline two passes took up to 2.5 cm and the pockets read as ovals. `sl.filleted(poly, r)`
  rounds each corner to a radius and keeps the outline.
- **Belt-loop settle moved to meshlib** (`settle_box_strap`, `round_strap`, from the Y2K trims). The Y2K code mapped
  both end caps' overlaps to the last station, so a touching start cap lifted the wrong end. The library lifts the
  cap's own two stations. Rebuilt, Y2K's front loops move up to 0.15 mm (one step) on 124 of 544 vertices and
  still pass its no-cut assert [measured]. Y2K's script pins `phong=0, min_edge=0`, so its panels stay as released.
- **Loops on a belt that the drawing doesn't fit:** the drawn front loops stood 5 mm higher than the belt allows; they
  are centred on the belt, 4.5 mm past each edge, as at the back [mine].
- **Details per side** when the shell isn't mirror-exact (here 0.14 mm median, 2.2 mm at most on the upper back):
  cut each side from its own faces, no left-first pairing.
- **Fringe cards over a pocket bag:** a per-vertex ray misses a card face spanning the bag's edge. Test with the
  bag's nearest point within the card spacing, then settle any face still crossing (lift its free vertices 0.3 mm
  along the bag's normal until none crosses).
- Status: folded into the skill's references/modelling.md ("Panels cut from the shell", "Straps on a surface") and SKILL.md (shoelib row) (2026-11-29)

### 2026-11-27 · Modelling · Stiff cloth: fair the shell, then read it with reflection stripes
The user (2026-11-27), on the cutoffs: "the material of course is denim so the material needs to be thicker than say
spandex. However, Derethee's shorts came out rather lumpy for some reason." The radial relax holds each vertex at its
target off the nearest skin face, so in contact the shell copies the faceted body's normals vertex by vertex.
- **Fairing:** Taubin rounds (lambda 0.5, mu -0.53) over the free shell vertices after the relax, before the pokes;
  waist top, seam and hems pinned, centre columns on x = 0, legs off the midline, and a vertex that sinks more than
  1 mm under its target comes back to target - 1 mm [mine]. 20 rounds: ripple (distance along the normal to a
  30-round Taubin copy) p95 0.78 -> 0.44 mm, normal noise p95 4.8 -> 2.6 deg, crease angle between faces p95 15 -> 11
  deg. The Derethee shorts' rest mesh: 0.74 mm, 3.8 deg, 12 deg. The fit barely moved (median 6.3 -> 6.6 mm), hems
  and crossings unchanged; 60 rounds added little. `create_mosh_pit_cutoffs.py` (`FAIR_ROUNDS`, `--fair=`).
- **Reflection stripes:** `render_mosh_pit_review.py --panels=zebra` (Blender's reflection_check matcaps, skin
  striped too). On a 1 cm mesh the stripes kink at every edge however smooth the surface is: render a subdivided copy
  (test only) to tell spacing from lumps, and compare with a shipped garment in the same views (`--body=`, other
  workbench). Sheet: `projects/mosh-pit-top/review/stage3a-cutoffs-zebra.png`.
- **Where Derethee's lumps likely came from:** not the mesh, whose rest shape is no lumpier than the unfaired cutoffs.
  Its NM carries drag folds 48 mm apart and drape wrinkles (`docs/validation.md`, "Dorothy shorts v4"), and the
  Aerobics belly lumps were NM wrinkles (entry 2026-11-22 "Match a model mod's folds where its folds are", folded into
  `references/texturing.md` §2). A guess until checked in game [mine]: keep
  broad folds out of skin-tight denim's NM.
- Status: folded into the skill's references/trousers.md §3 ("Shorts in stiff cloth") and references/modelling.md ("Review and gate": reflection stripes) (2026-11-29)

### 2026-11-27 · Modelling · High-cut shorts: a hip ring that rises at the sides
The Derethee shorts end the pelvis tube at a level hip ring (z 1.00) and hang each leg from it. Cutoffs whose outer
hem rises to z 1.003–1.013 would cut above that ring. The same topology works when the ring isn't level:
`z_ring(psi) = 1.00 + 0.04 sin²(psi)` keeps 1.00 at the front and back centre, where the crotch seam meets it, and
stands 2.7 cm over the outer hem. The radial relax, pokes and untangling ran unchanged: 0 crossings, 0 pokes, 0 folds,
17 s.
- Where the drawn hem meets the crotch seam (Mosh Pit's inner back: the seam bridges the cleft at the buttocks'
  underside, z 0.939–0.949, and the drawn hem is at 0.940), the leg has no rows. Keep the hem 10 mm [mine] under each
  column's top and spread the drop over neighbouring columns (`soften_clamp`); it lowered the hem 12 mm right, 5 mm left,
  between the legs.
- Solving a drawn height onto the skin by iteration: start the search under the crotch. From higher up, a ray from the
  leg axis toward the inner thigh runs through the pelvis to the other hip, reads that hip's x and locks the hem there.
- Evidence: `tools/create_mosh_pit_cutoffs.py`; `projects/mosh-pit-top/review/stage3a-cutoffs-shell.json` and `.png`.
  Offsets against the Derethee shorts (passed in game): 12.6% of the area over 10 mm on both, medians 6.3 against 5.3
  (the plan's 6–7 mm).
- Pick the baseline by fit, not by kind. The user (2026-11-27): the cutoffs are "rather skin tight", so the Derethee
  shorts "don't make for a good reference". A skin-tight garment measures against the Aerobics leotard
  (`references/close-fitting.md`) and the spec's ease (0.25 cm), not against looser shorts of the same cut. The same
  method at those offsets (`--fit=tight`: 3 mm, waistband top 2.5, openings 3.5): median 3.2 mm, sides 3.1, 8.7% over
  10 mm (the cleft bridged), 0 crossings; sheet `stage3a-cutoffs-fit-ab.png`.
- Dead end: a closing fit body (a 20 mm ball rolled over the skin) for skin-tight shorts. It fills the gap between the
  thighs (1,191 points unreached at 50 mm lift) and broke the mirror. Plain offsets by zone did the job.
- Status: folded into the skill's references/trousers.md §3 ("Shorts in stiff cloth") and §9 (pick the baseline by fit) (2026-11-29)

### 2026-11-27 · Reference · Reading a line off a fit diagram: trace it, then draw the keys back over it
A garment edge on the fitter's diagrams is drawn with fringe strokes hanging from it and pocket and bag lines crossing
it. Hem keys read by eye from crops were within 1–3 mm on three of the four leg-and-view tables, but the left back was
4–10 mm low from x 75 to 150. Two checks caught it:
- Trace the continuous line: per column, the lowest run that continues within 3 px into the columns 3–4 mm either side.
  Fringe strokes are 1–2 px wide and don't continue. It reads wrong where other lines cross (pocket bottoms, bag rims).
- Draw the keys back over a 4× crop with a 5 mm grid and look. The spec's back midpoint (95.8) then agreed with the
  line (95.9), not the first keys (95.4).
- Evidence: `tools/create_mosh_pit_cutoffs.py` (HEM, its comment); `projects/mosh-pit-top/review/stage3a-cutoffs-shell.png`,
  the overlay rows (`tools/render_mosh_pit_review.py` lays the diagram's lines on the render at its own scale).
- Status: nothing to fold: replaced by the object-first method (references/modelling.md, "First: what object is it?"; docs/reference-pack-workflow.md): the pack's views are traced by script and fit diagrams are no longer drawn (2026-11-29)

### 2026-11-27 · Planning · HUM_F's arm and torso hide regions, and why one-sided pieces can't use them
Read from the body's COLOR_0 green, rest pose, with each region's extent [measured]:
- `Torso` 50: z 1.087–1.530.
- `Shoulders` 30, `upperarm` 65, `lowerarm` 80, `wrists` 58 and `hands` 95 run down the arm:
  - `upperarm` |x| 0.21–0.42;
  - `lowerarm` 0.38–0.50;
  - `wrists` 0.47–0.58;
  - `hands` 0.56–0.72, z 1.09–1.22.
- `decolletage` 110 and 130.
- Seams: `shins`|`knees` at z 0.364–0.371 all round, and `feet`|`shins` at 0.095–0.099.

A mask hides its region on both sides of the body. So an item with a glove on one hand only (Mosh Pit's wraps) can't
mask `hands`. It either copies the hand's weights over the drawn hand, or masks `hands` and draws the bare hand as a
skin piece. A mid-calf boot whose rim is below z 0.364 can't mask `shins` without cutting a strip out of the leg.
- Evidence: `projects/mosh-pit/review/stage1-plan.md` §5.3. Read from `reference/game/bodies/HUM_F/HUM_F_NKD_Body_A.gltf`
  by matching region seams on shared positions (each region's vertices are split, so seams share no indices).
- Status: folded into docs/outfit-art-workflow.md ("Body hide regions (HUM_F)") and the skill's SKILL.md (stage 1, masks) (2026-11-29)

### 2026-11-27 · Reference · Bringing in a reference set from the outfit fitter
The fitter (`C:\src\bg-outfit-fitter`, not a git repo) writes `spec.md`, `references.md`, numbered images and
`source/` per outfit. The fitter folder isn't versioned, so copy the set into `projects/<bundle>/reference/` and strip
metadata from every image. Two exceptions:
- The fit diagrams (`01-`, `02-`) are drawn over the HUM_F sheets, which come from the game's meshes, so they go to the
  ignored `reference/game/<outfit>/`, as the sheets do (`docs/outfit-reference-brief.md`).
- The source file's name can say which generator made it. Rename it (`source/outfit.jpg`) and fix the link in
  `references.md`.

The other 21 images and the source JPEG carried C2PA, EXIF or JPEG XT records (20 files stripped).
- Evidence: `projects/mosh-pit/reference/` (Mosh Pit Outfit, 2026-11-27)
- Status: folded into the skill's references/release.md §1 ("Hidden text": rename a source file whose name says which generator made it) (2026-11-29); the fitter's set and its fit diagrams were superseded by docs/reference-pack-workflow.md

### 2026-11-27 · Toolkit and release · The profile's line endings are the game's, not ours
`modsettings.lsx` was CRLF at the 1.0.0.36 profile raise and LF at the next one (rewritten at 20:14, 42 entries), and the
raise script's CRLF check refused to write. Keep whatever endings the file has: check that the raise changes only the
one entry's three values and that the line count and endings are the same before and after, not that the file is CRLF.
- Evidence: `docs/validation.md`, "Sock Hop Outfit: the thumbnail redone, Publish Local 1.0.0.38"
- Status: folded into the skill's references/release.md §3 (step 4) and references/failure-modes.md (2026-11-29)

### 2026-11-27 · Tooling · uvlib's cut search can differ from run to run
`uvlib.disc_cuts` and `cut_topology` walk Python sets of mesh elements, whose order changes between Blender runs. On the
Sock Hop dress the bloomers' cut came out as 45 or 46 edges, and that changed the whole pack: 10 runs of the plain layout
(5 before the code moves, 5 after) gave only those two results, each from both versions [measured]. So a rerun of a UV
script is not proof of a change; compare against the committed layout, and run badge and scarf placement in one session
after a full layout (`--badge` finds "no free room" on the saved workbench, where the badge is already placed).
- Evidence: the 2026-11-27 code moves (`ul.free_room`, `ul.place_islands`, `ul.uv_hash`, `ul.ring_cut`); the chained
  layout, badge and scarf run, where both versions cut 45, was byte-identical
- Status: folded into the skill's references/uv-layout.md ("Gate") and references/failure-modes.md (2026-11-29); the sets are walked in index order since 2026-11-28 (entry "A UV relayout wasn't reproducible"); which of its two layouts the Sock Hop dress's saved one is has not been checked against projects/sock-hop-dress/review/stage5-uv.json

### 2026-11-27 · Toolkit and release · Check the canvas size after a thumbnail retouch
The user prefers as few image edits as possible because detail degrades across passes. The Sock Hop redraw needed one pass to shorten the leader line. The tool returned 1671 × 941 [measured] for that pass, so the selected image was resized once to 1920 × 1080 before checking the 320 × 180 preview.
- Evidence: [Sock Hop thumbnail validation](../projects/sock-hop/review/thumbnail-validation.md#refreshed-shadowheart-cover-2026-11-27)
- Status: folded into the skill's references/release.md §1 and references/failure-modes.md (2026-11-29)

### 2026-11-27 · Working with the user · The Sock Hop page is the listing format; it doesn't list caveats
The mod.io description is a general description of the outfit. Leave out minor flaws and fit limits that were accepted
in game: a leg brushing through the skirt in a crouch, trousers from other clothes that may clip with the shoes, where
one piece ends and the next begins. The user: "Just give a general description and don't call out flaws unless they are
glaring issues (which we would have probably addressed before releasing)". Keep what a player needs to know: the slot and
Armour Class, dyes, the fitted bodies and what the others wear, existing saves, a companion mod's own warning, the removal
risk, and the request for other body types.
Every outfit's description now follows the Sock Hop page's format and style (the user: "make a note to keep descriptions
to this format and style"): a flavour heading and paragraph; "What's in the <container>" with one bullet per item (name,
slot, a concrete description, the badge); where the items come; "Good to know" in short bold-led bullets; "Want another
body type?"; Credits; Requirements.
- Evidence: `projects/sock-hop/publishing/modio-listing.md`, "Full description", "Good to know" and review questions 4 and 5
- Status: folded into `docs/modio-listing-template.md` (the user: "alternatively you can create a template"), the skill's
  references/release.md §2 ("Fill in the listing template", "Describe; don't list caveats") and docs/windows-workflow.md,
  "Release on mod.io" (2026-11-27)

### 2026-11-27 · Bodies · A bare-skin piece needs the tiefling body's own material
The game sends Tiefling Female to the Human Female fit (DefaultParent), so a HUM_F item's `_Skin` pieces reach tieflings
drawn on the human body's material (`5e46e917`). The tiefling body has its own: `TIF_F_NKD_Body_A`, material
`b3b205a0-3570-c06c-65a9-df9b95afc435`, the same `CHAR_Skin_Body` shader with its own virtual texture and its own
`BaseColor_NonSkin`. The user reported the Sock Hop legs as "a problem" on tieflings. Her legs aren't the cause: on LOD0
they are within 1-5 mm of HUM_F's (median about 1 mm), carry the same hide regions triangle for triangle (feet, shins, knees,
Thighs), and the dress's thigh piece finds the same UVs on the tiefling body. Her feet differ (toe tips up to 22.6 mm past
HUM_F's, 150 more triangles) and so does the seat (the tail). The Queen set (`qmdrss`) gives every item with a bare-skin
piece a TIF_F visual of its own: the same garment meshes, the skin piece on the tiefling material, moved up to 1.7 mm
(dress) or recut from the tiefling body where the foot shows (open heels). Items without skin (its gloves, headwear) leave
tieflings on the human fit.
- Evidence: `reference/game/banks/TieflingFemaleBody.lsx` and `HumanFemaleBody.lsx` (extracted from Shared,
  `Characters/<Race>/[PAK]_Female_Body/_merged.lsf`); `reference/game/mods/qmdrss-lsx/` and `qmdrss-gltf/` (ignored);
  `temp/sh/tif_legs.py`, `tif_codes.py`, `tif_skin_uv.py`, `qmd_tif.py` and `qmd_tif_mesh2.py` (ignored)
- Status: folded into the skill's SKILL.md (stage 1 "Other bodies" and "Skin pieces", Limits), references/modelling.md ("Skin pieces"), references/other-bodies.md §1 and references/failure-modes.md (In game) (2026-11-27). The builder gives such fits a tiefling skin twin since 2026-11-27 (`SKIN_TWINS`, docs/windows-workflow.md); Sock Hop 1.0.0.34 carries it and passed in game ("tiefling legs look good now")

### 2026-11-27 · Materials · Under a skirt, colour what can poke through like the skirt
What lies under a simulated skirt comes through it in crouches wherever the cloth is held near its skinned shape or the
garment stands outside the leg colliders. Shrinking the garment doesn't help much: the skin under it comes through by about
as much (Sock Hop: bloomers and bare thigh within a few mm of each other in the sneak, the pick-up and inspecting a corpse),
and bare skin with the body's own weights comes through further behind. What a player sees is the colour. A white garment
under a black skirt shows every poke; one on the skirt's own dye channel hides it, dyes included. Plan under-skirt layers
in the skirt's colour unless the design needs otherwise, and measure skin and garment both before promising a fix.
- Evidence: `docs/validation.md`, "Sock Hop dress: hands on humans and half-elves, test dresses B and C" (the crouch clip);
  `temp/sh/front.py` (ignored)
- Status: folded into the skill's references/cloth.md (§8), SKILL.md stage 1 ("Dye regions") and references/failure-modes.md (2026-11-27). Black bloomers helped in game; a rarer white patch at the side remains, accepted (K)

### 2026-11-27 · Skinning · A white garment under held cloth needs room for every body's hip swing
The Sock Hop skirt's brief white flash at the rear, on humans and half-elves only, was the bloomers coming 2.4 mm through
the skirt's held (skinned, red 0) back at her left buttock in the human run. The bloomers sit 0.5 mm off the skin there and
lean half on the thigh, and the human run swings the hip further than the elf's (which keeps 1.8 mm of room). Easing the
held skirt out 6 mm over the seat (z 1.15 down, whole from 1.07) left 2.7 mm. Before blaming the cloth, measure every
skinned piece under held cloth against the cloth's skinned shape in each body's own loops (`temp/sh/seat.py`). Check the
left/right label against a bone (+x is her left in our GLBs); a mislabelled side hid this for a day. Removing the petticoat
(test F) and easing below the seat (D, G) changed nothing: a test that moves the wrong place proves little.
- Evidence: `docs/validation.md`, "Sock Hop dress: hands on humans and half-elves, test dresses B and C" (F and G in game,
  H and I)
- Status: folded into the skill's references/cloth.md (§8), SKILL.md ("Lessons that hold on every outfit") and references/failure-modes.md (2026-11-27). H passed in game

### 2026-11-27 · Cloth · Don't draw a lining a few millimetres under a cloth layer
Two surfaces a few millimetres apart fight at a distance (z-fighting): the depth buffer can't tell which is in front. The
Sock Hop skirt carries its white petticoat in the same cloth mesh, wound inward and 1.5-8 mm under the black (median 3).
One-sided, that draws cleanly (the flash turned out to be the bloomers). Made two-sided (test E), the petticoat drew outward
too and white showed all over. So a mesh that holds its own lining stays one-sided; use `two_sided_suffix` only on a single
layer, and paint what a lining would show onto the layer itself (the skirt's own lace band). The user saw it first
("you're effectively trying to render two fabrics almost on top of each other").
- Evidence: `docs/validation.md`, "Sock Hop dress: hands on humans and half-elves, test dresses B and C" (E, F and G)
- Status: folded into the skill's references/cloth.md (§5), SKILL.md stage 1 ("Shader"), references/mod-patterns.md §1 and references/failure-modes.md; already in docs/windows-workflow.md (two_sided_suffix) (2026-11-27)

### 2026-11-27 · Cloth · Held cloth must stand clear of the body's own capsules in every body's loops
A partly held skirt (proxy red 0.25-0.66) that a body capsule reaches past is pushed out by the capsule and pulled back by
the hold, and a fold of it can show its inside for a frame or two: a white flash of the Sock Hop petticoat at Shadowheart's
rear-left, a third of the way down from the belt, in the human run only. The human loops push the left thigh's capsule up
to 13 mm (run) and 19 mm (walk) past the rear's skinned shape there; the elf loops 7 and 4. Easing the skirt's back out
15 mm below the seat brings the human loops to 1 and 7 mm. Measure the held and graded cloth against the body's capsules
in each body's own loops, not only the free cloth, and give it the elf-like margin before grading the hold. Find a brief
flash in the user's video by cropping the garment frame by frame into sheets and zooming in on what stands out; a
pixel-difference search drowns in the camera's motion and the swinging lace.
- Evidence: `docs/validation.md`, "Sock Hop dress: hands on humans and half-elves, test dresses B and C" (the video and
  test dress D); `temp/sh/rearband.py` (ignored)
- Status: folded into the skill's references/cloth.md (§9 check 4, §11 the video) (2026-11-27). D cleared the capsules but not the flash: the cause was the bloomers under the held seat

### 2026-11-27 · Cloth · A collider pushes cloth one way; size it by the room to the body's capsules
A cloth collider pushes each particle out of itself the shortest way, and the cloth never pushes back. Once a hand's
centre passes the cloth, the shortest way is the far side: the cloth jumps over the hand, and the hand is inside the dress
(the user saw exactly this on the Sock Hop dress). No cloth parameter makes the cloth a one-sided wall; `EnableCCD` showed
nothing (test dress C). Two levers remain. A bigger sphere makes the hand go deeper before its centre crosses, but only up
to the room the body's own capsules leave: HUM_F's leg capsules stand far enough out that a hanging hand's fingertip
sphere has 15-23 mm at rest (wrist 56, hand 66), and a sphere past that pinches the cloth against the leg. And the cloth
must be free where the hands hit it: held or graded cloth can't get out of the way at any size. Measure where each body's
loops bring the hands into the cloth, and how free the cloth is there, before sizing the hands or grading the hold.
- Evidence: `docs/validation.md`, "Sock Hop dress: hands on humans and half-elves, test dresses B and C"; `temp/sh/room.py`,
  `temp/sh/hands.py` (ignored)
- Status: folded into the skill's references/cloth.md (§7), references/failure-modes.md and docs/windows-workflow.md ("Cloth colliders") (2026-11-27). B2 picked in game (wrist 48, hand 58, fingers 36 mm)

### 2026-11-27 · Cloth · The human loops bring the hands into a wide skirt faster than the elf's
After the human run showed hands inside the Sock Hop skirt on a half-elf ("we're back to that issue"), the hand colliders
were measured against the skinned skirt proxy in each loop: the deepest reach into the skirt's shape, the share of frames
touching, and the most the sphere moves into it in one 1/30 s frame [measured]. Run: human 41/38 mm, 30-33%, 62-75 mm a
frame; elf 2 mm/none, 0-4%, 20-33. Walk: human 113/125 mm, 31%, 88-95 mm a frame; elf 95/127 mm, 54-64%, 50-67. Idle: both
55-110 mm deep in every frame, at 3-6 mm a frame. Depth alone isn't the fault: the elf's walk and both idles reach deeper and
passed in game, and the user's screenshot shows the resting hands outside the skirt, which bends in around them. What only
the human loops have is speed: their hands come in 1.5-3x as fast, two to three sphere radii a frame. A capsule moving that
far between solver steps can pass particles through to the inside, and the idle then holds the hands in there. Measure
entry speed, not only depth, on every body's own loops. Larian's 452 cloth sets never turn on `EnableCCD` (continuous
collision) and use `SolverFrequency` 30 (four 40), so neither is proven in game.
- Evidence: `temp/sh/hands.py` (ignored); `reference/game/HumanArmor.lsx`; the A/B in `docs/validation.md`, "Sock Hop
  dress: hands on humans and half-elves, test dresses B and C"
- Status: folded into the skill's references/cloth.md (§7, §11) and docs/outfit-art-workflow.md ("Game animations for pose tests") (2026-11-27). In game B's bigger spheres helped, C's EnableCCD did nothing; why speed lets the hands in is not proven

### 2026-11-27 · Items · Every body garment hides the underwear set; the Sock Hop dress missed it
The user saw underwear clipping through the Sock Hop dress and asked whether clothing can hide it. It can: a visual's
`VertexColorMaskSlots` hide those regions of the underwear and body, as vanilla does (Shadowheart's camp top masks
`Underwear_Bra` and `Nipple Covers`; her leggings the underwear set). Derethee, Aerobics, Y2K's tee and jeans and Primal
Furs list them in `art/material.json` `mask_slots`; the dress kept the rough test's `Thighs` alone. It now lists `Thighs` and
the six: `Underwear_Bra`, `Nipple Covers`, `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts`, `ModestyLeaf`.
Mask each region the garment covers, at stage 1, and check the list again when a rough test becomes the real item.
- Evidence: `projects/*/art/material.json`; `docs/third-party-mod-study.md` (mask slots seen; Shadowheart's camp clothes)
- Status: folded into SKILL.md stage 1 (masks) (2026-11-27). In the release (1.0.0.34); not reported on in game

### 2026-11-27 · Skinning · Half-elves and humans move with the human animations; elves have their own
On Body Type 1 every race wears the same HUM_F body and the same item mesh, but not the same animations. Elves have their
own locomotion set (81 `ELF_F_Rig_*_LOCO_*` files, `ELF_F_Rig_DFLT_LOCO_Run_F_Peace_01` among them); half-elves have none
(no locomotion file on a half-elf rig) and move with `HUM_F_Rig`'s, as humans do. Shadowheart is a half-elf, so she runs
with the human run. Posing the HUM_F body in both sets and measuring its rear-left buttock and upper thigh in the pelvis's
frame, against rest [measured]: run, human 24 mm further back on the left and 19 on the right, elf 10 and 9; walk, human
41 and 19, elf 1 and 0.5; sprint, elf 29 on the left, human none. Thigh extension in the run: human 22° left, 20° right;
elf 18° and 17°. The user's test character is an elf, so in-game checks on her never saw the human run, which pushes the
skirt's rear-left harder; the Sock Hop skirt's lining showed a small clip there on Shadowheart (2026-11-27). The offline
pose checks use HUM_F's loops. Check in game on an elf and on a human or half-elf.
- Evidence: `reference/game/Models.listing.txt` (the rigs' LOCO files); `reference/game/anims/ELF_F_Rig_DFLT_LOCO_*`
  extracted 2026-11-27; the numbers from `tools/anim_poses.py` with linear skinning of `HUM_F_NKD_Body_A.gltf`
- Status: folded into SKILL.md ("Lessons that hold on every outfit", stage 9), the skill's references/cloth.md (§11), references/skinning.md ("Test in poses"), references/other-bodies.md §9 and docs/outfit-art-workflow.md ("Game animations for pose tests") (2026-11-27)

### 2026-11-27 · Character renders · Use garment renders when a turnaround has one screenshot

Sock Hop had one front screenshot of Serelith. Three orthographic renders of the dressed workbench
pieces supplied the rear neckline, heel shape and where the appliqué disappears from view. The
mirrored workbench needs its output flipped so the poodle appears in the left-facing profile.
- Evidence: [Sock Hop turnaround inputs and prompt](../projects/sock-hop/art/promo/SockHopOutfit-360-Tpose-prompt.txt)
- Status: folded into docs/screenshot-turnaround-workflow.md §1 ("Only one screenshot") (2026-11-27)

### 2026-11-27 · Toolkit and release · Check what a thumbnail borrows from its layout reference

The first Sock Hop cover borrowed Derethee's tent, lantern and chest placement along with its frame.
A pass confined to the campsite gave Sock Hop its own arrangement. A later retouch of the leader line
duplicated its gold pin on the standalone dress, so check both depictions after editing a detail on one.
- Evidence: [Sock Hop thumbnail brief](../projects/sock-hop/thumbnail-brief.md#the-brief-send-this-part), [final cover](../projects/sock-hop/art/modio/SockHopOutfit-items-1920x1080.png)
- Status: folded into the skill's references/release.md §1 ("What a thumbnail borrows"), docs/modio-thumbnail-template.md ("After generating") and references/failure-modes.md (2026-11-27). The Shadowheart cover's checks are in projects/sock-hop/review/thumbnail-validation.md; the second gold pin was on the Serelith cover's drafts

### 2026-11-27 · Toolkit and release · Let the pose screenshot resolve directional wording

The revised Sock Hop brief says Shadowheart looks toward the left of the picture. In the supplied screenshot she turns
toward the picture's right, with her bent arm also on that side. The user asked to keep her pose and expression, so the
image prompt follows the screenshot's orientation and keeps her unmirrored.
- Evidence: [Shadowheart screenshot sheet](../projects/sock-hop/review/thumbnail-character.png), [pose brief](../projects/sock-hop/thumbnail-brief.md#the-brief-send-this-part)
- Status: folded into the skill's references/release.md §1 ("A particular character is one reference file"), docs/modio-thumbnail-template.md ("Reference files") and SKILL.md ("Left and right come from the picture") (2026-11-27). The Sock Hop brief's direction words were corrected to the picture's frame the same day (projects/sock-hop/thumbnail-brief.md)

### 2026-11-27 · Toolkit and release · Credit appearance mods from the files, not from memory
The user's promo character wears a head and hair from other mods (Elven Head Pack, Tav's Hair Salon), and the user asked for a
quiet credit on every outfit's page. Each name and author came from the installed mod itself: the profile's
`ModuleShortDesc` gives the folder and the mod.io ID (`PublishHandle`), and the pak's own `meta.lsx` gives `Author`
(`Divine.exe -g bg3 -a extract-package -s <pak> -d <dir> -x "*/meta.lsx"` pulls only that file). A web search found Elven
Head Pack's mod.io page but not Tav's Hair Salon's, and a plain fetch can't read mod.io's script-built lists; the built-in
browser's search page gave its link, and the page named the same author. One line under Credits, saying neither mod is
needed.
- Evidence: the three outfits' `publishing/modio-description.html` and `modio-listing.md`, Credits;
  `projects/y2k/publishing/modio-listing.md` review question 4
- Status: folded into the skill's references/release.md §2 ("Credit other authors' mods from their own files"), docs/modio-listing-template.md ("Credits") and the bg3-character-render skill's SKILL.md ("Other authors' assets") (2026-11-27). Credit only when the pictures show the mods (Sock Hop: dropped)

### 2026-11-27 · Toolkit and release · Measure icon framing above the build's alpha cutoff

The Sock Hop dress and shoe generations came back at 1254 × 1254 despite requesting 1024 × 1024 [measured].
Their corners were clear, but faint pixels extended to the canvas edges. Measure the item bounds at the
builder's alpha cutoff of 16, then resample on premultiplied alpha and tag the 1024 px master sRGB.
- Evidence: [icon delivery spec](../projects/sock-hop/icon-brief.md#what-to-deliver), [builder cutoff](../bg3outfits/icons.py)
- Status: folded into the skill's references/release.md §1 ("Item icons", "After generating") and references/failure-modes.md (2026-11-27)

### 2026-11-27 · Release · Icon references: leave out faces that share a surface, and read colours off a flat render
Two things from the Sock Hop icon references (`tools/render_sock_hop_icon_refs.py`):
- The dress's petticoat is the skirt's faces again, wound inward on the same places, which the game culls from outside.
  Cycles draws both sides, so the first reference showed the skirt in white blocks. Drop such faces (SH_Region 80) from the
  copies before rendering, as the review renders do. Check every one-sided shader trick before an icon render.
- The brief's colours are the maps' at the default dye. A render with the albedo plugged into an emission shader, no
  lights and exposure 0 gives them per pixel in the icon's own view: take medians over each part, in light areas only
  (the bake's AO is in the albedo). The wrapper monkeypatches `iconref.preview_material` and runs the outfit's script
  unchanged (this session's scratchpad `icons/flat.py`); worth moving into `iconref.py` if a third outfit needs it.
- Evidence: `projects/sock-hop-dress/review/icon-reference.png`, `projects/sock-hop/icon-brief.md` (subject lines)
- Status: folded into the skill's references/release.md §1 (iconref, "Colours in a brief"), references/failure-modes.md (Blender) and SKILL.md ("Check the render before the model") (2026-11-27). The flat mode is in iconref.py since 2026-11-27 (`--flat`, `--flat-parts`); it gives the dress brief's colours within 3 levels

### 2026-11-27 · Textures · A fine scan's grain at game density: measure its wavelength against the texel, then scale it
The Sock Hop scarf had a flat procedural surface (one roughness, folds only near the knot), and the user on 1.0.0.26: "the
material itself is too smooth". It took Poly Haven `crepe_satin` (Derethee's satin). Before using a fine scan, measure
its dominant wavelength (the radial power spectrum's peak of its height map) against the item's texel: crepe_satin's
pebble is 0.47 mm, the scarf's texel 0.37 mm, and box-filtered to that texel it keeps 25 % of its slope (x1.5: 44 %,
x2: 70 %, x3: all). Drawn at x2 [mine], tilt 2.5 deg [mine], plus roughness spread from its rough map (0.48-0.64) and
soft creases along the band (`texlib.drape_wrinkles`, long round the neck, 9 mm across, 0.5 mm [mine]), the band's
mean NM tilt went 0.47 to 3.4 deg (the felt skirt 2.9). This is the same finding as the 2026-11-22 nylon entry (a fine
weave is below a texel), with a number to decide the scale by. In game (1.0.0.27), the user: "Yes I think that looks good. I approve of the
scarf."
- Evidence: `tools/texture_sock_hop_dress.py` (SATIN), `projects/sock-hop-dress/review/stage6-texture-report.json`
  ("scarf" > "satin"), `review/stage6-scarf-v3-band-before-after.png`
- Status: folded into the skill's references/texturing.md (§2, "Choose the scale by what survives the texel") and references/failure-modes.md; passed in game on 1.0.0.27 (2026-11-27)

### 2026-11-27 · Modelling and UVs · Thin cloth reads as paper in game: model scarves and ribbons with real thickness
The Sock Hop scarf's ends were single sheets (1.0.0.25). In game, from the side, the user: "The scarf looks like a thin
piece of paper here. It needs to have thickness and volume", and the earlier "lying flat against the neck" was really the
same fault. Silk scarves and ribbons have bulk where they fold, roll and knot: model it, don't leave it to a two-sided
shader. 1.0.0.26: the band 7 mm (was 3) with its outer face rounded out 1.5 mm, the knot 20 mm deep, and each end a closed
piece, 7 mm across its middle, 3 mm at its rounded edges, 3.5 mm through the knot's slit, 2 mm at the tip [mine].
The user on 1.0.0.26 in game: "I think the scarf thickness looks good now". Scarf 9,232 triangles. How to build it without folds:
- Keep the old sheet as the back face (its gap off what is under it) and grow the thickness outward along the normals.
  Offsetting both ways from a mid-surface folded the inside of each convex bend (84 self-crossings where the end wraps the
  fur's top edge).
- Ease out of sharp concave turns (5 mm at the slit) and spread thickness changes over 14-16 mm, not 8: a thick piece
  turning tightly crosses itself (89 crossings, 8 against the knot).
- At a pointed tip the last rows collapse: copy the normals and edge directions from the row above, and give the point
  row one depth. That took 23 crossings to 0.
- A closed piece opened down its back for the UVs (an `SH_Cut` point attribute marks the line, tip included) unwraps
  cleanly with ANGLE_BASED; MINIMUM_STRETCH flipped 4 triangles next to the cut, under the knot. 90 % of the scarf's
  area is within 0.68-1.32 of its density; the extremes are tiny faces (the inner rim under the knot, the last 2 mm of a tip).
- Closed pieces need no back faces on a one-sided shader (the entry below): `export_sock_hop.py` BACK is now empty.
- The cost: thick ends touch the fur and collar more in bending poses (corpse 7.5 mm into the fur, praying 5.6, landing
  5.0; the collar 4.1 in corpse). Left for the in-game check.
- Evidence: `tools/create_sock_hop_scarf.py` (T_BAND, BULGE, KNOT, T_END, EASE, `end_part`), `tools/uv_sock_hop_dress.py`
  (--scarf, the ends' unwrap), `projects/sock-hop-dress/review/stage5-uv.json` ("scarf" note), `tools/export_sock_hop.py`
- Status: folded into the skill's references/modelling.md ("Scarves, sashes and ribbons with bulk"), references/uv-layout.md, references/garment-details.md §3 and references/failure-modes.md (2026-11-27)

### 2026-11-27 · UVs and export · A part added late: a gathered band laid at its open width, and one-sheet parts on a one-sided shader
The Sock Hop scarf joined the dress after its atlas and maps were approved, so it went into the room the layout left
(`uv_sock_hop_dress.py --scarf`, as the badge): each island at the dress's absolute density, largest first, into the lowest
free box (turned 90 degrees if lower), the fur cards' sprite block kept clear, and the rest proved unchanged by a hash.
Fill went from 60.3 to 61.7 %. Two things to know:
- A band that gathers (wide at the back, drawn narrow into its knot) laid straight at its mean width puts the open part at
  0.78 of the density and the gathered part at 1.6: printed dots stretch where the band lies open. `uvlib.straighten
  across="widest"` lays it at its widest cross line, the cloth's open width, and the island is then scaled whole, not by
  `scale_islands` (which rescales to the mean and undoes it): dots stay round where it lies open and crowd together where it
  gathers, as printed silk does. Its `stretched_islands` entry is then by design.
- The dress's shader is one-sided (its petticoat is the skirt's faces wound inward), and the scarf's ends are single sheets
  planned for a two-sided shader. The export gives such faces a back (`export_sock_hop.py` `add_back`: duplicated, wound the
  other way, on the same places, same weights and UVs) after the UV winding gate, which would count them as wound against
  their side. Not behind: 0.2 mm behind crossed the front at the crease where each end lands (12 triangle pairs); faces on
  the same places, wound apart, drew cleanly in game under the belt (the petticoat). When a piece moves into an item, check
  the item's shader against every one-sheet part.
- Evidence: `projects/sock-hop-dress/review/stage5-uv.json` ("scarf"), `review/stage5-uv-scarf.png`, `tools/uv_sock_hop_dress.py`
  (the --scarf block), `.claude/skills/bg3-outfit-blender/scripts/uvlib.py` `straighten`, `tools/export_sock_hop.py`
- Status: folded into the skill's references/uv-layout.md (step 6; "Adding a part to a finished item"; "Keeping the UVs through export") and SKILL.md (stage 1, Shader) (2026-11-27)

### 2026-11-27 · Modelling and skinning · Ribbons hang from their knot as cloth does; they don't lie on the skin under it
The Sock Hop scarf's ends were first laid on what was in front of her, 2 mm off it, from the knot down: into the hollow
under the throat and over the upper chest. The user, at the stage 4 review: "I dont like how the scarf appears to be
lying flat against the neck. the ribbons should hang naturally down and not stick to the lower neck / upper chest". The
sheet's side view showed it all along: the ribbons leave the knot forward and run straight down to the fur. Now each
column of a ribbon is a straight span from the knot's slit, sagging 1.5 mm, to where the line that clears everything
below first touches (the fur's top edge, about 40 degrees from plumb), and lies on what it reaches from there. Look at the
drawing's side view for anything that hangs, before fitting it to a surface.
The weights followed. Lying on her, the ends had to choose: hand over from the knot across 30 mm of chest and sink 4 mm
under her chest skin when she prays, or copy the skin and stretch 2.8 times on the rows under the knot in the sneak.
Hanging, each span blends from the knot's weights to its landing's along its length (a per-vertex `SH_Hang` the model
writes), and they cross neither her nor the head in 310 poses; the sneak stretches them 1.9 times at most (p99), as her
own throat skin. The knot itself, rigid on the throat skin (Neck_M 0.61), went 20 mm into her chest when she prays; moved
30% toward the landing's weights it crosses nothing.
Two false alarms on the way. The closed band's "mm out" counts skin beside it, so 18 mm at its side in the pick-up was
nothing in the render; the bare body itself pokes 10-14 mm out of head B's neck there. Ends seen from below looked
sunk: the render's one-sided material showed their back faces as holes. Render a two-sided piece two-sided first.
- Evidence: `tools/create_sock_hop_scarf.py` and `tools/skin_sock_hop_scarf.py` (docstrings),
  `tools/check_sock_hop_scarf_poses.py`, `projects/sock-hop-dress/review/stage4-scarf-poses.json`,
  `review/stage4-scarf-v1.png` (lying on her), `review/stage4-scarf-v2.png` (hanging, beside the sheet)
- Status: folded into the skill's SKILL.md (Lessons, stage 1 "Hanging parts"), references/modelling.md, references/skinning.md ("Hanging spans", "Test in poses") and references/failure-modes.md (2026-11-27)

### 2026-11-27 · Reference · Read a close-up at its own scale, from two landmarks on the body under it
The Sock Hop sheet's scarf close-up has no scale of its own, and the sheet's three rows are drawn at three scales (torso
5.83 mm a pixel, head views about 2.1, the close-up 0.97). Pinning the close-up's chin (row 850) to the 31 heads' chins
(z 1.599-1.609) and its fur collar's top (row 963) to the dress's (z 1.4906) gives 0.97 mm a pixel, and the band's outer
edges then land on the neck's own width, which checks it. But a sheet's other garments don't match ours: our collar rises
toward the shoulders much more than the sheet's, so ends drawn reaching 20 mm into the fur cover the whole roll at their
sides on our dress. Where two landmarks give different answers, build both and let the user pick by eye (stage 3 review
A / A2 / B). The plan's numbers were mine and moved: the band is 31-38 mm wide, not 25; the ends 38 mm across, not 50;
and "about 10 cm long, stopping above the fur collar" can't both hold, since the collar's top is 44 mm under the knot.
- Evidence: `tools/create_sock_hop_scarf.py` (docstring), `projects/sock-hop-dress/review/stage3-scarf-v1.png`,
  `review/stage3-neck.json`
- Status: folded into the skill's references/reference-matching.md ("Reading a drawn sheet") (2026-11-27)

### 2026-11-27 · Modelling · A front ray-cast misses fur cards seen edge-on; splat their vertices too
The scarf's ends were laid on a smoothed field of the frontmost surface (rays from the front every millimetre, the fur
collar's cards included) and still crossed the cards 107 times: cards seen edge-on slip between the rays. Taking every
card vertex in front into the field as well, spread over the neighbouring cells, left 0 crossings and 0.9-1.3 mm to the
nearest card. A thin band with rounded edges is now `meshlib.stadium` (copied from the Aerobics headband's `profile`).
- Evidence: `tools/create_sock_hop_scarf.py` `front_field`
- Status: folded into the skill's references/modelling.md (Pitfalls) (2026-11-27)

### 2026-11-27 · Cloth · A graded proxy follows its skinned shape more, so whatever passes that shape can show
The Sock Hop dress's 30 cm grade under the held edge (1.0.0.18, picked for the run) leaves the proxy's red at 0.66-0.87 in
front at mid-thigh. In the sneak the bloomers stand up to 14 mm through the skirt's skinned shape there (stage 4), and on
1.0.0.21 the user saw "the leg is clipping through the dress" in that place. Paint at once (1.0.0.16) left that cloth wholly
free for the colliders to push out. So before grading a skirt's proxy, measure what passes its skinned shape in the crouches
(sneak, pick up, assist, sprint) and keep the grade short over the thighs; a grade can differ by side (`export_sock_hop.py
--graded=<slug>:<front>/<rear>`). What red < 1 does in the engine is still not known: this is the reading that fits, and
1.0.0.23's A/B/C is the test.
- Evidence: `docs/validation.md`, "Sock Hop dress: the leg through the skirt in the sneak"; `projects/sock-hop-dress/review/stage4-poses.json` (`through_skirt_front_mm`)
- Status: folded into the skill's references/cloth.md (§4, §8), references/failure-modes.md and docs/windows-workflow.md ("Cloth settings and proxies") (2026-11-27). 12 cm in front, 30 behind picked on 1.0.0.23, slight clipping accepted

### 2026-11-27 · Footwear · Check a shoe's heel-to-toe length against the bare foot after every change at either end
The Sock Hop Mary Janes (1.0.0.20) looked right in every review, but in game the user said the toe "should extend out a
bit more. It kind of looks like she has the feet of a child." Measured in the shoe's frame [measured]: the game's bare
HUM_F foot, standing flat, runs from y -105 to +146 mm; our sole ended at +112 (upper +108), 3.4 cm short. The cause was
two edits that each looked fine alone. At r10 the shoe ran 250 mm; r12 moved the back 2 cm forward (the hump fix) and kept
the tip, where the user had said the toe was "a bit too projected but I wouldn't make it as short as the reference". The
shoe came out 2 cm shorter overall and nobody measured it. Two things to take from it:
- A side review at the drawing's scale judges shape, not size. Put the bare foot's toe tip on the review renders (a line)
  and print the shoe's length beside the foot's after any change to the toe or the back.
- A well-liked mod is no proof of size: Queen's Garments' Primrose pump ends at +109, as short as ours was.
- `tools/create_sock_hop_shoes.py --toe=<mm>` stretches the forefoot from y 0 (the arch's end) to the tip. The tables
  stretch with it, so the throat moves 0.41 mm per mm; the heel, arch and strap stay put. 0 rebuilds 1.0.0.20 exactly.
- A longer toe costs one thing in motion: the shoe is bound rigidly (80% shin, 20% foot), so when a loop leans the shin
  forward the whole shoe tips and the toe goes into the ground, deeper the longer it is. The deepest sink in frames where
  the bare foot stands, now / +25 / +35 mm [measured]: sneak 47/55/64 mm, run 32/43/48, jump 71/91/99; the bare foot 11, 11
  and 45. Most of it comes from lengthening at all; +25 to +35 adds 2-10 mm. Crossings within a foot stay 0, and against
  the body they don't change. Bending the front at the ball would cure it, but the pieces would no longer move as one.
- The user took +35, passed it in game, then went back to +25 (1.0.0.28, 2026-11-27): "I would like to go back on the
  shoe decison and go from the 35mm to 25mm". Keep the `--toe` switch so a later change is one rerun of the stages.
- Evidence: scratchpad `toe/toe_variants.png` (sent to the user); `--toe` 0/15/25/35 give a sole of 23.8/25.2/26.2/27.2 cm
  with no crossings; pose check of 0/25/35 (`tools/check_sock_hop_shoes_poses.py`, this session's scratchpad `poses/`)
- Status: folded into the skill's SKILL.md (Lessons), references/footwear.md §3-5, references/reference-matching.md §3 and references/failure-modes.md (2026-11-27)

### 2026-11-26 · Reference · HUM_F's rest pose and tape measurements, for briefing an image model
The user's image model now gets a brief that fits the outfit to Body Type 1 and a sheet of HUM_F in its rest pose
(`docs/outfit-reference-brief.md`). Measured on the mesh and its bind matrices [measured]: 183.3 cm from the bare sole
(0.68 cm below the origin) to the crown, chin about 160 (7.9 heads); arms 33.8° (upper) and 33.6° (forearm) below
horizontal, not 45°, with the forearm 19° forward and the fingertips at 110 cm; legs plumb from hip joints 19.8 cm apart.
A section's cut outline overstates a girth where it runs into a hollow: 94.6 against a tape's 91.3 at the breasts' most
forward point, 101.2 against 97.7 at the seat. Size by the tape (the section's convex outline); the bust is 94.5 at the
nipples (139.7 cm).
- Evidence: `docs/outfit-reference-brief.md` ("The body's numbers"); the sheet is ignored, `reference/game/brief/HUM_F-rest-pose-sheet.png`
- Status: folded into docs/outfit-art-workflow.md ("Body landmarks (HUM_F)"), the skill's references/reference-matching.md (§3) and references/uv-layout.md (step 6); the facts are in docs/outfit-reference-brief.md ("The body's numbers") (2026-11-27)

### 2026-11-26 · Texture · Take a metal's colour from its highlights; give every relief feature a smooth distance
Two finds texturing the Sock Hop shoes (`tools/texture_sock_hop_shoes.py`):
- The buckle's default solved from the median of the close-up's gold pixels (0.62 0.54 0.47) rendered dark bronze: a
  metal's lit pixels are mostly reflected surroundings, and its base colour is what the highlights show. The brightest
  quarter (0.80 0.72 0.64) reads as the photo's pale gold. Cloth and leather still take the median.
- The lace drew 1,522 height steps (`tl.height_steps`) where a feature switched on inside a band (the mesh holes from
  h 13 mm: distance 9 outside, real inside) and at the scallops' cusps (distance measured straight up to a curve that is
  near vertical there). Each feature now has a Euclidean distance everywhere (the scallop as a circular arc, the nearest of
  three staggered mesh rows), and the relief takes the max of their rings: 0 steps. A relief built from `min` over
  features, or from a distance only valid inside a band, steps where the winner changes.
- Evidence: `projects/sock-hop-shoes/review/stage6-texture-report.json` once written; scratchpad tex1, tex1r (renders)
- Status: folded into the skill's references/texturing.md (Targets; §2, "One field per soft line") and references/failure-modes.md (2026-11-27)

### 2026-11-26 · UV · Lay a gathered ruffle at its hem's length; cut a climbing strip at its own rearmost point
Two finds laying out the Sock Hop shoes (`tools/uv_sock_hop_shoes.py`):
- A lace ruffle is a straight strip gathered along one edge. `uvlib.straighten` lays rows at their mean length, so the
  ruffle's hem (1.36 x the mean, with its folds) would stretch its scallops 36% and the gathered top (0.76 x) squeeze
  them. `straighten(..., fit="longest")` lays the strip at its longest line: the free edge stays square and the
  compression lands where the real lace is drawn in. It made the strip 309 -> 419 mm and the fill 46 -> 41%.
- A tube's back cut follows "the rearmost vertex at each height". A strip that climbs as it goes round (the facing
  under the bound edge, from the counter's top down to the throat) has its own side as the rearmost at most heights,
  so its 2-edge cut is free to land anywhere: trial 1 put it on the inner side (x 58 mm). Penalise distance from the
  component's own rearmost point instead (`point_pen`): x 95-100 mm, the back.
- The upper, cut only at its back seam, unrolls into one S-shaped band the map's height (46% fill). At 2048 the patent
  still gets 3,553 texels/m (the dress: 2,499 at 4096), so no side seam was cut to pack it tighter.
- Evidence: `projects/sock-hop-shoes/review/stage5-uv.json`; scratchpad shoes/uv1, uv2, uv3 (layouts, checker sheet)
- Status: folded into the skill's references/uv-layout.md (step 2, step 6 "Straighten long trims") (2026-11-27)

### 2026-11-26 · Skinning · A shoe on the leg piece's weights can't cross it; measure its floor against the shipped test heels
The Sock Hop shoes, strap, buckle and sock all take the leg piece's weights below z .25 (Knee 0.8, Ankle 0.2 per side;
`tools/skin_sock_hop_shoes.py` refuses if the leg differs or a piece reaches z .25). One blend of two bones for the whole
foot is one transform, so in 566 poses (synthetic, foot and twelve game loops) nothing on one foot crossed anything else on it
(`tools/check_sock_hop_shoes_poses.py`). What remains is the pose's: the legs crossing each other sitting on the ground (the
bare legs cross there too), and the leg piece at the knee seam (unchanged since 1.0.0.1, passed in game). The floor is the
cost of following the shin: where the vanilla foot stands, the sole's lowest point goes 1.4 cm under the floor idling, 1.5
walking, 3.2 running, 4.7 sneaking, 7.2 sneak-walking and 8.9 kneeling (the vanilla foot 1.0-2.5 cm; kneeling +0.2). The test
heels shipped in 1.0.0.19 measure the same within 0.3 cm in every loop (scratch floor_vs_test.py, loading their GLB), so a new
heel on the same weights changes nothing the user hasn't seen in game. Load the last shipped GLB as the baseline before
judging a floor number. `tools/render_sock_hop_poses.py` draws the shoes with item=SH_ShoesItem mask=150,36,15 and views
feet, footl, footr, footfl.
- Evidence: `projects/sock-hop-shoes/review/stage4-poses.json`; scratchpad shoes/skin1/poses_sheet.png
- Status: folded into the skill's references/footwear.md §4 and references/skinning.md ("Closed footwear") (2026-11-27)

### 2026-11-26 · Reference · A platform reads by the toe box over it; the user kept the thinner sole
On the Sock Hop Mary Jane the side photo's platform top stands at z .037-.040 under the forefoot, ours at .028, but its toe
box's top is where ours is (.070 at y .078) [measured, `temp/poodle/shoe-side.webp` read against the leg]. So its toe box
stands 3.2 cm over the sole and ours stood 4.3 cm: a thin sole under a tall box. r15 raised only the insole line (`ZI_CTRL`
+1 cm under the forefoot, blended out by mid-arch to the photo's waist line); the upper's cut, the sole, the heel's top and
the sock all follow z_i, so one table changed. 0 crossings; the upper-sock gap fell from 1.28 to 0.9 mm. The user, shown r14
and r15 beside the photo: "I think I like r14 a bit more", so the drawn 2.8 cm stays (script restored to r14; r15 kept as a
scratch copy). A photo's proportions are evidence, not the target: show the change beside the last version before adopting
it. Read a platform's top at its welt line along several columns: a single column near the arch includes the upper's
shadowed foot and reads high (a first read here said 2.9 cm).
- Evidence: scratchpad shoes/r15/compare_photo.png
- Status: folded into the skill's references/reference-matching.md §2 and references/footwear.md §2 (2026-11-27)

### 2026-11-26 · Reference · Custom feet: study a mod's posed heel foot before shaping any heeled shoe
The user's advice when our first heel looked "like a malformed foot": "look at other mod examples, like some of the queen footwear
that have high heels to understand the structure of the foot". Heel mods replace the vanilla foot with their own foot posed in the
shoe. Where to find them (extracted, ignored): Queen's Garments' shared `HUM_F_NKD_Feet_Heels` and the legs that Pillar, Scarlet,
Primrose and Loveless carry (`reference/game/mods-dae/eqlngerie/*.dae`); Sugewa's `HUM_F_CLT_SUGEWA_Heel` (`reference/game/mods/
AYU_BDO_Sugewa`). What `HUM_F_NKD_Feet_Heels` shows [measured, in our drawn frame]:
- the front of the shin runs on almost plumb into the top of the foot (within 1 cm from z 0.29 down to 0.06): no step at the ankle;
- the toes turn forward at the ground and end 5 cm behind the vanilla foot's;
- the heel's skin is 8-8.6 cm over the ball (entry "How Queen's Garments makes heels", 2026-11-25);
- Primrose's pump runs about 7 cm of toe box past those toes, so the vamp covers a toe box, not the toes' shape.
How: render each piece from the side at one scale beside ours and the vanilla foot (`temp/poodle/heel_refs.py`), then ray-cast the
front and top profiles along the centre line in our frame (`temp/poodle/foot_profile.py`). Do this at the plan, before modelling:
the foot a shoe implies (its instep, where the toes end, how high the heel stands) shows through the opening and decides the box.
- Evidence: scratchpad heels/side_sheet.png; entry "On a high heel the instep runs on from the shin" (above)
- Status: folded into the skill's references/footwear.md §1 and docs/third-party-mod-study.md ("Heels on a reshaped leg: Queen's Garments") (2026-11-27)

### 2026-11-26 · Modelling · On a high heel the instep runs on from the shin; a flat foot box under a plumb ankle looks broken
With the back fixed, the user found the Sock Hop shoe's front "terrible. like a malformed foot" and pointed at the Queen's heels.
Queen's Garments' bare heel foot (`HUM_F_NKD_Feet_Heels`) has its front within 1 cm of plumb from z 0.29 down to 0.06, the toes
turned forward at the ground: the shin's front carries on into the instep [measured, ray casts in the drawn frame]. Our foot box
kept a sneaker's instep (z 0.07-0.08 for 5 cm) under the ankle's tube, which drops plumb to it: a right angle at the ankle's front,
seen through the opening as the sock. Raising the box's top over the instep to the side photo's sock line ((+.005, .157) to the
vamp's edge at (+.058, .082)) made it read as a foot. For any heel: draw the box's top as the instep, from the shin's front down to
the vamp, and check the sock's front profile in side view against the photo's before rendering.
- Evidence: `tools/create_sock_hop_shoes.py` (`ZT_CTRL`'s comment); scratchpad heels/side_sheet.png, foot_profile2.py
- Status: folded into the skill's references/footwear.md §3 and references/failure-modes.md (2026-11-27)

### 2026-11-26 · Modelling · Split the normals where a bound edge folds over a cut
The upper's bead shared its rim vertices with the upper, so its upward normals bled into the row of faces under the cut; where the
cut slopes across the rings that row is a sawtooth, and it rendered as a light sawtooth band 8 mm deep (no holes, faces within 6
deg of the surface [measured]). `meshlib.make_object(sharp_tags=[(upper, collar)])` marks the edges between two tagged regions
sharp; the band went and the edge reads as a crisp bead.
- Evidence: `.claude/skills/bg3-outfit-blender/scripts/meshlib.py` (`make_object`); scratchpad shoes/r13 and r14 backtop.png
- Status: folded into the skill's references/modelling.md ("Turned edges") and references/failure-modes.md (2026-11-27)

### 2026-11-26 · Reference · Read a shoe photo against the leg, not the shoe; a cup far behind the leg reads as a hump
The user on the Sock Hop shoes' first model: "The heel area looks awkward... there shouldn't be a hump like that", with a side
photo. Scaled by the heel's height and by the leg's depth (both 0.365 mm a pixel [measured]) and placed by the leg's back, the
photo's cuff top landed 0.5 mm from ours: the leg is the one thing that can't move, so read the photo in the leg's frame. There,
our heel cup stood 5.3 cm behind the leg's back against the photo's 2.4, and the top line dipped at the waist and climbed steeply
to a plateau over the leg, with 9 mm of the ankle's tube showing between the cup's rounded top and the edge: the hump. Fixed by
the photo: the back 2 cm forward (the heel block and arch with it, the block now under the leg), the top line a straight rise from
the throat to the leg's back, the box's top 4 mm over the top line beside the leg (so the edge is cut from the box's wall) and
1-3 mm under it behind (so the cup stays closed). The user also found the toe "a bit too projected" but not to be "as short as
the reference": with the toe tips level in the leg's frame, what differs is the vamp (throat to tip, 7.8 cm against 4.9), so
the throat moved half way. Raising the edge at the back put it under the ruffle's hem (39 crossings): check what hangs over an edge
you move.
- Evidence: `tools/create_sock_hop_shoes.py` (the profile's comment), scratchpad shoes/r12/compare.png
- Status: folded into the skill's references/reference-matching.md §2 and references/footwear.md §2 (2026-11-27)

### 2026-11-26 · Modelling · A smooth union bulges where two walls run close and parallel: end the leg's column above the arch
`shoelib.Solid` joins the leg's tube to the foot's box with a smooth union (K_FILLET 20 mm). On a heel, the ankle stands over the
arch, so the tube ran down the waist 1.5 mm inside the box's wall, and the union swelled both by up to k/4 (5 mm): the Sock Hop
shoe's footprint bumped out about 1 cm at the inner arch [measured, scratchpad tube_vs_box.py]. The new `TUBE_LOW` setting (off by
default) ends the tube at that height; 0.100 removed the bump. It must stay under the ankle arc's spine: 0.115 left a spine point
outside the shoe (`Solid` asserts it). Recentre the foot's width curves (XC, A) on the measured tube afterwards.
- Evidence: `.claude/skills/bg3-outfit-blender/scripts/shoelib.py` (`TUBE_LOW`), `tools/create_sock_hop_shoes.py` (`SHOE`)
- Status: folded into the skill's references/modelling.md ("Solids sampled in rings"), references/footwear.md §3 and references/failure-modes.md (2026-11-27)

### 2026-11-26 · Modelling · On a heel, the ankle arc must end before the toe begins
`build_upper` sweeps an arc of rings from the ankle to the foot, then foot rings to Y_TC. A heel lifts the ankle, so the arc grows:
at Z_ARC 0.170 it ended at y past Y_TC (0.072) and the foot rings ran backwards (5,080 upper self-crossings and a dotted line
across the toe in the render). Z_ARC 0.150 ends it at y 0.0644. Print `arc_end_y` and check it is short of Y_TC.
- Evidence: `tools/create_sock_hop_shoes.py` ("OUT upper rings")
- Status: folded into the skill's references/footwear.md §3 and references/failure-modes.md (2026-11-27); `shoelib.build_upper` asserts it since 2026-11-27

### 2026-11-26 · Modelling · A sole profile: pick the points to change by index, not by side
The platform's profile (ledge, top round, bulge, groove, bottom round) is swept round the outline. On a steep footbed the ledge's
inner point, sitting at its outline point's height, crossed the upper, so it must take the top's height at its own y. Applying that
to every point folded the toe spring; keying it on "inside the outline" (d < 0) also caught the last point, because a bottom round
wider than the ledge (r2 3 mm, SOLE_OUT 2.5 mm) ends inside the outline, and the underside's edge was lifted to the top (1,600 to
1,900 crossings). Only point 0 takes it now.
- Evidence: `tools/create_sock_hop_shoes.py` (`sole_profile`)
- Status: folded into the skill's references/modelling.md ("Profile sweeps") (2026-11-27)

### 2026-11-26 · Modelling · Seat a block heel on the sole as built, clear of its bottom round
A heel whose top took z_b of its own y crossed the sole at the back corners (158 crossings): grown outward at the back, its points
sit at a lower y than the sole's station, where the seat is higher. Each heel top point now takes the sole's underside straight above
it (a ray from below). Its edge 0.3 mm inside the sole's outermost line still crossed (68): that is up in the sole's 3 mm bottom
round, and the chord between two heel points runs inward, where the round is lower. At 1.5 mm in it clears (20 left), and the hidden
top cap needs rings close enough to follow a curved seat (0.85, 0.66, 0.33 dropped 0.5, 1 and 2 mm [mine]; 0 left). Cost: the heel
is 2.4 mm narrower (6.62 cm at the top).
- Evidence: `tools/create_sock_hop_shoes.py` (`build_heel`), `projects/sock-hop-shoes/review/stage3-shoes.json`
- Status: folded into the skill's references/modelling.md ("Profile sweeps") and references/footwear.md §3 (2026-11-27)

### 2026-11-26 · Modelling · A turned-in facing must stop short of where the shell turns in
The bound edge's facing runs 8 mm down the inside of the upper, 1.25 mm under the surface, along a straight line. At a Mary Jane's
waist, where the top line drops toward the sole, the upper turns in under it and the facing came out through the shell (19
crossings). Each point now casts a ray along the facing's line and stops 1.5 mm short of the shell, the lengths kept smooth without
growing (26 of 158 points shortened, to 5.1 mm at the least).
- Evidence: `tools/create_sock_hop_shoes.py` (`rolled_edge`)
- Status: folded into the skill's references/modelling.md ("Turned edges") (2026-11-27)

### 2026-11-26 · Modelling · Shoes, sock and strap: three ways of building that worked
- **Build in the drawn frame.** The shoe is drawn with the foot 3 deg toe-up from the game's rest pose. Turn the leg piece -3 deg
  about the ankle joint, build every part against it, and turn them all back +3 deg at the end.
- **A strap across a rim.** Lay it by ray casts in a tilted plane onto the outermost of the upper and the sock, then bridge the
  rim, where the surface steps, by limiting the slope: dist'_i = min_j(dist_j + 0.5 |s_i - s_j|). `ml.lay_strap` then settles it.
- **A fold-down cuff is a hairpin.** Its two layers must have their own vertices: a vertex shared at the fold cannot face out on both.
- Also: `clip_field`'s snap to the cut is now a Newton step on any field (a numeric z-derivative), not only on the top line.
- Evidence: `tools/create_sock_hop_shoes.py` (`tilt`, the strap and the cuff)
- Status: folded into the skill's references/footwear.md §2, references/modelling.md ("Straps on a surface", "Turned edges") and references/reference-matching.md §4 (2026-11-27)

### 2026-11-26 · Working with the user · Install each test build once it's checked, without asking
The user: "stop asking for permission to install. just install it after you're done." This is a standing request to deploy. The
safety steps stay: the game closed, `modsettings.lsx` backed up, and the installed pak and the mod list checked afterwards. Publishing (mod.io) still
needs the user's word.
- Evidence: `docs/validation.md`, Sock Hop 1.0.0.18
- Status: folded into the skill's SKILL.md ("Working with the user", line 23 and stage 9) (2026-11-27)

### 2026-11-26 · Cloth · Paint that turns on in one row shows as a hinge in the run
On the finished Sock Hop dress (1.0.0.16) the user saw the line between the held and the simulated skirt in the run: "you can clearly see
where the dress is stationary and where it transitions to being fluid". The held part can't end higher (it ends where the skirt clears the
body's colliders: entry "The game also moves two rings", 2026-11-25), so the line can only be softened. On the rough test the at-once and
the graded paint looked alike to the user (1.0.0.5), but they weren't judging this line then; Larian grades the paint on every skirt proxy.
Grading the proxy's red (0.25 at the first free row to 1 at 12 cm under it [mine], the drawn mesh still 0 or 1) against the same dress
at once, in one bag: "yes Test Dress B is much better. its less noticeable." (1.0.0.17). So on a proxy the grade does something in the engine, and it is the way to end a held part.
`check_garment` now warns, not fails, on graded paint on a proxy; `tools/export_sock_hop.py` (`GRADE`, `--graded`).
- Evidence: `docs/validation.md`, "Sock Hop dress: a fur collar and an angora top", the run and 1.0.0.17
Of 12, 20 and 30 cm in one bag (1.0.0.18) the user took 30 ("let's go with C and move on"): red reaching 1 only near the rear hem, as the
Wavemother's and the Queen's run to about theirs. So start a full skirt's proxy grade at a quarter under the held edge and run
it to about the hem.
- Status: folded into the skill's references/cloth.md (§4) and references/failure-modes.md; already in docs/windows-workflow.md ("Cloth settings and proxies") (2026-11-27). Passed in game on 1.0.0.17; 30 cm picked on 1.0.0.18

### 2026-11-26 · Textures · A scanned curly pile reads as plaster in game; draw fur as tufts lying along the pile
Sock Hop 1.0.0.15's collar used the Poly Haven curly teddy scan at its own size (12 deg tilt): "the collar texture looks like
plaster" (the user, 2026-11-25). Lumps without direction read as a cast surface. `texlib.fur_tufts` draws long-pile fur as
tufts in the pile's direction: rooted on a staggered lattice, tapering to a point, each rooted further back lying over the
next (shingles), leaning together over a smooth field, with fibre streaks running to the tip. Keep its height continuous: a
tuft starting at full height stepped at every root, and steep sides (0.45 of the width, 0.2 mm/mm rise) gave a 41 deg mean NM
tilt [measured]; easing roots and sides and a 0.04 mm/mm rise gave 17 deg [measured]. Straight tufts read as a brush; a 30 deg
lean field (12 mm) made it read as pelt. A 80 x 60 mm flat patch scored in numpy (scratchpad fur_patch.py) answers each
change in a second, against 110 s for the whole dress. The pattern needs coordinates along and round the roll:
`meshlib.tube_grid` reads the create script's grid back and `meshlib.roll_frame` gives mm along the ring and round the section
(the pile runs from the neck edge over the top), its seam under the roll.
- Evidence: `tools/texture_sock_hop_dress.py` (`FUR`, `collar_coords`); `reference/game/workbench/build-sock-hop-tex/fuzz4`
- Status: folded into the skill's references/texturing.md (§2, "Pile, fur and fuzz need a direction"), references/garment-details.md (§1) and references/failure-modes.md; passed in game on 1.0.0.16 ("yes that looks perfect now. good job", the user, 2026-11-26) (2026-11-27)

### 2026-11-26 · Modelling · Fur cards that never cross: tents shingled in rows, the rest pruned
For a fuzzy outline the collar takes alpha-cut tuft cards (`tools/create_sock_hop_collar_fur.py`). The export gate refuses
crossings, so the cards are built not to cross: each tuft a tent (two one-sided faces meeting at a ridge, both looking away
from the collar), lying along the pile, lifted 0.5 mm and rising toward its tip; tufts in rows round the roll, a row's tufts
under CAP of the rows' spacing wide, and along a row each tuft above the next by ALONG x the row's rise, more than the next
tuft's ridge. Any tuft that still crosses the top, the collar, the body or another is dropped (616 of 3,156, most where the
roll meets the top). Each vertex takes the collar's normal and weights at the point under it, so the cards shade and move as the
pile. They map a sprite block that no island uses (found on a quarter-size raster of the atlas); the texture script draws the
strands there and appends the block as one more island. Full rows read as a brush; a quarter left out at random, a rise per row
and 7-15 mm lengths fixed that in renders. Cost: 25,400 triangles (or 14,400 lighter) on a dress drawing 43,900, and an item
with a cloth mesh has no distance versions, so they draw at every distance. Shown both, the user picked "let's try lighter fur"
(1.0.0.16).
- Evidence: `review/collar-fur.json`; renders in scratchpad fuzz/ (sock-hop-fuzz-closeups.png)
- Status: folded into the skill's references/modelling.md ("Fur cards"); passed in game on 1.0.0.16 (2026-11-27)

### 2026-11-26 · Textures · Angora: a looser knit with its stitches shaded, under a haze of stray hairs
The user found the Sock Hop top "probbaly too smooth" (1.0.0.15, the Y2K tee's 1.6 mm jersey, 0.6 % tone). The fuzzy top
is a 2.3 mm knit [mine] shaded 8 % per stitch, under `texlib.fibre_haze`: straight hairs 1.5-4.5 mm at random angles, two
in every 2.5 mm square, 0.3 mm wide (at least half a texel, or they break into dots), 20 % lighter.
- Evidence: `tools/texture_sock_hop_dress.py` (`ANGORA`)
- Status: folded into the skill's references/texturing.md (§2, "Pile, fur and fuzz need a direction"); passed in game on 1.0.0.16 ("yes that looks perfect now. good job", the user, 2026-11-26) (2026-11-27)

### 2026-11-26 · Review · Cycles' denoiser smooths a fine knit or pile away: judge textures with it off
At 64 samples, denoised, the angora top looked as smooth as the jersey; at 256 samples without the denoiser its haze and
stitches showed. `tools/render_sock_hop_poses.py denoise=0`.
- Evidence: scratchpad fuzz/after (denoised) and fuzz/after2 (not)
- Status: folded into the skill's references/texturing.md (§4), references/failure-modes.md and SKILL.md ("Check the render before the model") (2026-11-27)

### 2026-11-26 · Modelling · pair() winds the mirror's faces the other way: read a grid back per half
`meshlib.pair` reverses each mirrored face so it faces out, so the same face of the two halves lists its corners in opposite
orders (Sock Hop collar: left [24, 25, 1, 0], right [0, 1, 2665, 2664]). Code that reads a built grid back must find each
half's corner order; `meshlib.tube_grid` does.
- Evidence: scratchpad collar_grid.py
- Status: folded into the skill's references/modelling.md ("Symmetry: left first") (2026-11-27)

### 2026-11-25 · Cloth · A lining that swings: let the outer layer's proxy move it, don't simulate it
On Sock Hop 1.0.0.13 the ring was gone ("Ring is gone"), but with the skirt and the petticoat 3 mm apart and simulated
separately, "a vertical line of white" petticoat popped through the skirt in the run (the user, 2026-11-25). Nothing keeps two
separate cloth sheets apart. Queen's Garments has the answer: its dress's Inner layer, 0.3 mm inside the Outer, is not
simulated; the outer's proxy moves both (`ClothProxyMapping`, `reference/game/mods-lsx/qmdrss`, measured with scratchpad
qm_layers.py). 1.0.0.14 does the same: `Skirt_Proxy` is the skirt's outside alone; the drawn skirt, both layers, is moved by
it. Read back, every one of the 2,550 rows has one particle, the skirt's vertex on it and the petticoat's 3 mm away
(scratchpad check_proxy.py). Keep the 3 mm, so the drawn layers never weld. In game: "That looks better. you can still see
some clipping under harsh movements like jumping. but this is good enough" (1.0.0.14). But the thigh skin, the mesh after the
proxy, drew with the dress's material ("the leg texture issue is back [...] looks like a white grid now"): the visual leaves the
proxy out of Objects, and the game gives Objects to the meshes in turn. Put a proxy after every drawn mesh, as Queen's
Garments does; 1.0.0.15 does, and the builder now refuses a drawn mesh after a proxy (`bg3outfits/cloth.py`, `proxies`).
- Evidence: the user's reports on 1.0.0.13 and 1.0.0.14; `tools/export_sock_hop.py` (`PROXY`, `make_proxy`); `docs/windows-workflow.md`, "Cloth settings and proxies"
- Status: folded into the skill's references/cloth.md (§5) and references/failure-modes.md; already in docs/windows-workflow.md ("Cloth settings and proxies") (2026-11-27). Passed in game on 1.0.0.15

### 2026-11-25 · Cloth · A lining exactly on a cloth mesh shades in facets where it swings: keep it a few mm inside
Sock Hop 1.0.0.11 had the petticoat on the skirt's own places (entry "A lining on simulated cloth" below). In game the skirt's
swinging part showed faceted dark and glossy streaks; its held part, where both layers follow the same weights, drew cleanly.
The game welds a cloth mesh's vertices by position (the GLB splits them at UV seams and the cloth doesn't tear), so the two layers
most likely shared particles whose normals summed to nothing; separate particles exactly on each other would also swap in front.
1.0.0.12 moved the lining's swinging vertices 3 mm inside [mine]: the streaks went, but a ring of dark dents (glints from
behind) ran round the skirt exactly at the held edge ("a noticeable circle", the user). There the last held row's two layers
still shared their places, most likely one particle beside the swinging ones. 1.0.0.13 insets the lining everywhere out from
under the belt (`INSET_BELOW_Z`), so no swinging particle touches a shared one. Keep a cloth mesh's layers apart wherever any
of them reaches the swinging part, held rows included; only rows far from it (under a belt) may share places.
- Evidence: the user's screenshots of 1.0.0.11 and 1.0.0.12 (2026-11-25); `tools/export_sock_hop.py` (PETTICOAT_INSET, INSET_BELOW_Z)
- Status: folded into the skill's references/cloth.md (§5) and references/failure-modes.md (2026-11-27). Passed in game on 1.0.0.13

### 2026-11-25 · Skin pieces · A skin piece needs the body's own UVs: check them in the built GR2
Sock Hop 1.0.0.11 and 1.0.0.12 showed hard-edged lighter and darker patches on the thighs, down to the top of the knee. The
likely cause is the thigh piece's UVs: it was cut from the body as positions and faces only (`ml.Part`), so `ml.make_object`
gave it a provisional smart projection, and the skin material drew random pieces of the body's maps on it. Read back from the
built GR2, its UVs lay a median 0.65 (UV units) from the body's at the same vertices; the heels' leg piece, which kept the
body's UVs, matched to 0.000. The patches I first put on the heels' knees are the thigh piece's lower end (it reaches down to
the knee region's top, z 0.52). My first guess, a 1 mm lift off the hidden body (1.0.0.12), changed nothing and is gone.
1.0.0.13 copies the body's UVs onto the piece corner by corner at the export (`body_uvs`). Carry a skin piece's UVs from the
body face by face, and compare them with the body's in the GR2 before a build goes in game.
- Evidence: scratchpad skin_vs_body.py on the 1.0.0.12 GR2s (2026-11-25); `tools/export_sock_hop.py` (`body_uvs`);
  `tools/create_sock_hop_bloomers.py` (`to_part`, `make_object`)
- Status: folded into the skill's references/modelling.md ("Skin pieces"), references/failure-modes.md and docs/windows-workflow.md ("skin_suffix"); passed in game on 1.0.0.13 and 1.0.0.15 (2026-11-27)

### 2026-11-25 · Cloth · A stiff anim drive holds a wide skirt's drawn shape through the hands
In the game's idle loop the hands hang 9-14 cm inside the Sock Hop skirt's drawn width (left 124-142 mm, right 64-88 mm, every
frame). At AnimDriveSpringForce 100 the hands pushed the cloth aside; at 500 (the user's pick for stiffness) the hands sink into
the skirt standing still ("I don't recall it doing that before"). Stiffness and give at the hands trade against each other.
On 1.0.0.12 the user found 200 better than 300 and 500, "but the hands still clip inside it". To clear the idle fingertips
(z 0.81) the skirt would have to come in about 14 cm a side there (from about 74 to 48 cm across): a different skirt. An item
can't move the arms; the idle belongs to the body. 1.0.0.13 carries springs 100 and 200 beside 500, and wider wrist (30 mm)
and finger (28 mm) colliders [mine], since particles 25-33 mm apart let a 20 mm finger sphere through between them. Measure a
wide skirt against the idle hands before picking a stiff drive.
- Evidence: scratchpad hands_vs_skirt.py and hands_width.py (2026-11-25); the user's screenshots of 1.0.0.11 and 1.0.0.12
- Status: folded into the skill's references/cloth.md (§6, §7), references/failure-modes.md and docs/windows-workflow.md ("Cloth settings and proxies") (2026-11-27). The dress ships spring 100

### 2026-11-25 · UVs · A badge patch cut out of a straight band: scale and move only, and record the move
The Sock Hop belt has 2.5 texels a mm, the badge needs 10. `uv_sock_hop_dress.py --badge` takes the 64 band faces round the back
middle (38 x 69 mm), scales their UVs x4 about their middle and moves them to free room found on a quarter-size raster of the
other islands, without turning them. Every other UV hashes the same before and after, the gate stays clean (fill 59 -> 60%), and
the move goes into the UV report. The texture maps each patch texel back through it onto the straight belt, so the leather grain
and the frame for the letters run on unbroken; only the belt's texels and their gutters changed in the maps.
- Evidence: projects/sock-hop-dress/review/stage5-uv.json ("badge"); `tools/texture_sock_hop_dress.py` (the belt's `patch`);
  temp/poodle/review/sock-hop-textures-v2.png
- Status: folded into the skill's references/uv-layout.md ("Adding a part to a finished item") (2026-11-27)

### 2026-11-25 · Texture · A dot print closes round a flared piece if the lattice is bent to a multiple of its symmetry
One straight lattice over a circle skirt's flat pattern meets itself at the seam turned by the slice's angle (Sock Hop: 166
degrees), so the dots there come out cut or doubled. Cutting them at a sewn seam (v2) was rejected: "I'm not crazy about the back
looking like this... make the dots uniform across the entire dress" (user). What works: `texlib.closing_dots` stretches the angle
round the slice's centre by one factor until the slice is a multiple of the lattice's symmetry (166 -> 180 degrees: 8.5 % closer
round than down, not visible), with each edge measured at every radius, so the turn that carries one edge onto the other carries
the lattice onto itself; dots are drawn round from their centres taken back through the bend. Take the slice's centre from the
best turn between the edges (Kabsch), not where the edges' lines cross: at 17 degrees apart their few-mm bows put that point 32 px
off the mirror line and the edges' radii 26 mm apart. The same holds for any print with a symmetry (hex: 60 degrees) on any piece
cut once round (flared sleeves, cone hats).
- Evidence: temp/poodle/review/sock-hop-textures-v3.png (before and after); design info "dots" in
  reference/game/workbench/build-sock-hop-tex/v3/texture-report.json
- Status: folded into the skill's references/texturing.md (§2, "A print on a piece cut once round") (2026-11-27)

### 2026-11-25 · Texture · A lining made of the same faces wound inward needs its own AO bake
The Sock Hop petticoat is the skirt's faces again, wound inward on the same places. Baked together, each side shaded the other at
random: the skirt's black, the poodle's pile and the white lace came out with lighter and darker rectangles with straight edges
(Cycles' bake tiles). Bake twice, the outside without the lining and the lining without the outside (`laid` on the piece's
`mesh_arrays`), and take each side's texels from its own bake: the blocks went, 5 s for both.
- Evidence: `tools/texture_sock_hop_dress.py` (`bake_extra`); temp/poodle/review/tex1 (rest_poodle before and after)
- Status: folded into the skill's references/texturing.md (§1, "Bake faces that share their places apart") and references/failure-modes.md (2026-11-27)

### 2026-11-25 · Texture · A motif on a flared skirt takes its "up" from the front view, and a cord to it never crosses it
Placed with the cloth's own frame (up = toward the waist along the cloth), the Sock Hop poodle leaned with the flare, about
as far as the skirt's side slopes. Taking up as the cloth's normal crossed with x (`front_upright`) stands it upright in the
front view, as the sheet draws it. A cord drawn under an appliqué stops at its outline, so a leash rising straight from the
collar looked as if it went into the mouth. Leave the collar sideways toward the far end first (the Bezier's middle point at
the collar's height under the end), and it clears the snout by 18 mm or more [measured on the drawing]. The workbench's
renders are mirror-handed: flip them before setting them beside the sheet (reference-matching.md).
- Evidence: `tools/texture_sock_hop_dress.py` (`Skirt.frame`, the leash's `p1`), temp/poodle/review/sock-hop-poodle-v1.png
- Status: folded into the skill's references/texturing.md (§2, "Stand a motif upright") (2026-11-27)

### 2026-11-25 · UVs · A closed ring cut across still needs its lengthwise cut chosen by hand
A rolled collar or a belt is a torus. Cut across at one place, it has two boundary loops made of the same vertices, so
`uvlib.disc_cuts` finds nothing to join and leaves it closed. Cut it lengthwise along one grid loop instead (`ul.grid_loop`):
try the loop through each vertex of the cross cut and keep the one nearest what the ring lies on. The Sock Hop collar's loop
ran 1.4 mm from the top on average (2.1 mm at most), and the belt's ran 1.6 mm from the skirt, along the inside face's lower
edge [measured]. It's a straight row of the grid, not a path that steps across columns.
- Evidence: `tools/uv_sock_hop_dress.py` (`lengthwise`, now `ul.ring_cut`), projects/sock-hop-dress/review/stage5-uv.json
- Status: folded into the skill's references/uv-layout.md (step 3) (2026-11-27)

### 2026-11-25 · UVs · A circle skirt sets the atlas's scale; don't straighten a rolled collar
Cut once at the centre back, the Sock Hop skirt opens to a 198° sector 1.36 m across. On one 4096 atlas with the rest of the
dress, visible cloth gets 2,499 texels/m at 59% fill [measured], the lowest of our outfits so far (Y2K jeans 3,277, Dorothy's
clothes 4,544). At 2048 it would be 1,249, under the 1,300 floor, so a dress with a full skirt needs 4096. Laying the collar
roll out straight (1.04 m by 109 mm) gained only 2%: its rows came out between 11% short and 9% long, against the curved
unwrap's face density p95 of 1.08 (straight: 1.21). Straighten a band whose two edges are nearly the same length (the belt,
-3% to +4%); unwrap a roll that curves round the neck.
- Evidence: projects/sock-hop-dress/review/stage5-uv.json; `--collar_strip=1` in `tools/uv_sock_hop_dress.py`; uvlib `straighten(spread=True)`
- Status: folded into the skill's references/uv-layout.md ("Decide first", step 6) and SKILL.md (stage 1) (2026-11-27)

### 2026-11-25 · Review · Render a lining on the same places as the game does: one-sided, and left out from outside
The Sock Hop petticoat is the skirt's faces again, wound inward on vertices at the same places. Cycles draws both sides of every
face, so a posed render showed the two z-fighting in white patches. With one-sided clay (Geometry Backfacing mixed to Transparent,
as the game culls) the patches turned black: the shadowed inside seen through the coincident faces. Moving the lining 0.5 mm in
along its normals for the render left black specks where the folds under the belt poked it through. The mesh is watertight, and no
outside face points inward, so the specks were the render's. What works: outside views leave the lining out, since the game culls
it from there, and only views from below draw it (`tools/render_sock_hop_poses.py` petticoat=1).
- Evidence: temp/poodle/stage4/ab/a, b, c (belt on, belt off, lining off), scratchpad `skirt_open.py`, `skirt_back.py`
- Status: folded into the skill's references/cloth.md (§10) and references/skinning.md ("Test in poses") (2026-11-27)

### 2026-11-25 · Skinning · A rigid buckle needs a wide hand-over to the waist, or the belt's edge stretches beside it
The Sock Hop buckle (48 mm frame) is rigid on the weights at its centre, and the belt, waistband and top under it blend to the
waist's own weights. With the Aerobics rule's short hand-over (rigid to 26 mm, the waist's own from 40 mm), a few belt edges beside
the frame stretched 1.87 times in the sprint; p99 was only 1.2, so the whole strain sat in that 14 mm band. Ending the hand-over at
60 mm gave 1.41, and at 80 mm 1.24, with no new crossings between belt, buckle, top, skirt and body in the sprint, run, crouch and
spine poses [measured]. 80 mm is the default now. Look at the maximum stretch and where it is, not only p99.
- Evidence: temp/poodle/stage4/buckle0.060.json, buckle0.080.json against check3.json; `tools/skin_sock_hop_dress.py` BUCKLE_BLEND
- Status: folded into the skill's references/skinning.md ("Sort every piece", "Test in poses") and SKILL.md ("Measure against a baseline") (2026-11-27)

### 2026-11-25 · Skinning · A layer on the thigh comes out through a skirt's skinned front: compare with the approved test
The Sock Hop skirt's held part follows the pelvis; the thighs' share goes to Root_M, as in the rough test, so it doesn't bulge
with the buttock. The bloomers under it follow the thigh. When the hip folds, the front of the thigh (bloomers at rest height
0.84-0.91 m) comes out through the bottom of the held front: by 14 mm in the game's sneak, 22 in the sprint, 26 in the pick-up,
24 in the assist, and 0.7 at the rear in the run. The rough test that passed in game came out further with the same skirt
weights: 35, 47, 30, 34 and 12 mm. So this isn't a new fault, and the approved skirt stays as it is. The synthetic crouch
overstates it (19 mm for the thigh piece too, 0 in every game animation). Test the game's own loops (`loops=sneak,...` in the
check). If it shows in game, try in this order: the bloomers' front above the crease follows the pelvis as the skirt does (the
Thighs region under it is hidden), then some thigh share in the held front's lowest rows.
- Evidence: temp/poodle/stage4/through-test.json and through-now.json (scratchpad `skirt_through.py`); `tools/create_sock_hop_test.py` `hang`
- Status: folded into the skill's references/cloth.md (§9) and SKILL.md ("Lessons that hold on every outfit", baselines) (2026-11-27)

### 2026-11-25 · Skinning · A trim past the garment's edge follows the skin it lies on, not the garment's edge
"Everything follows what it sits on" means each part of a trim, not the trim as a whole. The Sock Hop collar copied the top's
weights at the nearest point, but 2,187 of its 5,280 vertices lie past the off-shoulder neckline, 3-9 mm off bare skin, so
there it carried the neckline edge's weights. With the arms raised her shoulder came up through it. Now each collar vertex
takes the skin's weights where the skin is nearer than the top, and the top's elsewhere. The share between them is averaged
over the same 8 mm as the weights, so the 12 mm roll stays whole. Crossings with the arms up 100° went from 294 pairs to 0,
side 80° from 88 to 0, and the collar's worst stretch from 1.63 to 1.29 [measured].
- Evidence: `tools/skin_sock_hop_dress.py` (the collar block), temp/poodle/stage4/check2.json against check3.json
- Status: folded into the skill's references/skinning.md ("Blend between kinds by distance") and SKILL.md ("Everything follows what it sits on") (2026-11-27)

### 2026-11-25 · Skinning · Measure a body-copy piece and a tee against their own baselines before tuning
Two baselines settled most of the Sock Hop dress's first pose check. The thigh skin piece is a copy of body vertices with the
body's weights. Its 14-20 mm crossings behind the knee in the run and sprint match the hidden Thighs region posed on its own,
pair for pair and to the tenth of a mm, so they are the body's. The check now poses that region as `bare_thighs`. The top's
armpit crossings at idle (her arm into the side panel 14.6 mm, her side into the sleeve 14.3 mm, 180 folds) are no worse than
the Y2K tee's (14.5 mm, 13.9 mm, 310 folds), which passed in game. To compare like with like, split body crossings as the
tee's check does: torso, sleeve, arm, side.
- Evidence: `tools/check_sock_hop_dress_poses.py`, temp/poodle/stage4/check2.json, temp/poodle/stage4/y2k-tee-base.json
- Status: folded into the skill's references/skinning.md ("Test in poses") and SKILL.md ("Measure against a baseline") (2026-11-27)

### 2026-11-25 · Modelling · Cloth over the body's modelled mound: a ray-chart envelope, not smoothing the surface
The Sock Hop bloomers are the body's own Thighs faces just off the skin, so they copied its modelled mound: a lump 13 mm proud of the groin
creases beside it, with a sharp rim (folds to 99 degrees) that read as a pouch from the front. Three surface methods failed:
- **Lifting toward the neighbours, outward only** bridged the seat cleft (14 mm), which is closed at both ends, but filled the creases by 4 mm:
  each crease drains into the gap between the legs, and the lump itself is convex, so nothing lowers it.
- **Letting it give inward too** (a third as strong) sank the lump into a hollow with a ledge above it; the creases still didn't fill.
- **A membrane over the front, keeping 40% of the rise** let go into the gap: the whole front sank, and the lump kept its shape, only lower.
What worked is the Aerobics leotard's crotch envelope (`close-fitting.md` section 3), reused because the region is hidden:
- Rays from one point inside the pelvis (0, -.01, .99), 1 degree apart, give the front a 2D chart: the creases can't drain anywhere.
- Fit with `ml.local_quadratic` (now in meshlib with `conv_sep` and `blur_masked`), window 30 mm, wider than the mound (about 60 mm),
  or the fit follows it (18 mm left it 4 mm proud). Keep 40% of the positive excess, blurred at half the window, to round the rim [mine].
- Chart only hits that run continuously: above z .93 and within 12 cm. Below that, rays run inside the thigh and leave it far off (at 44
  degrees down, 24 out, the distance jumps from 50 to 134 mm), and any fit smears across the jump (46-77 mm moves, 26-68 self crossings).
- Taper the vertices' weight inside the chart, so its edges move nothing (a step on the thigh otherwise). Fading the move by the chart's
  own mask instead faded the mound too, since its rim lies near the chart's edge.
- Vertices the rays can't reach (the turn under the mound) take the envelope's move spread from their neighbours (a harmonic fill): the
  rim's fold went from 116 to 102 degrees.
- The leotard's lift (max filter, then blur divided by the blurred mask) overshot here: 45-87 mm where the region is narrow against the
  window. Blur only the masked excess, normalised by the mask (`ml.blur_masked`).
Result: creases out up to 12.7 mm, mound in up to 19.3 mm, 0 crossings, colliders unchanged (7.2 mm least, standing).
- Also learned on the bloomers: weld a body copy's split seams first (`remove_doubles`; the leg loops were found twice), and lay a turned
  edge's facing on the skin at its offset (a straight facing went into the thigh: 49 crossings).
- Evidence: `tools/create_sock_hop_bloomers.py` (stage 3e); temp/poodle/review/sock-hop-bloomers-v1.png, bloom_front_ab.png
- Status: folded into the skill's references/close-fitting.md §1 (2026-11-27); shown to the user, not judged in game on its own

### 2026-11-25 · Cloth · A lining on simulated cloth: the same faces wound inward on vertices at the same places, and a one-sided shader
The Sock Hop petticoat is the skirt's white inside. A second cloth inside the skirt would cut through it (the rough test's dense skirts on proxies all
clipped), and a skinned one would be crossed as the skirt swings. So every skirt face is repeated, wound inward, on vertices of its own at exactly the
skirt's positions (0.0 m apart): the game simulates a cloth mesh's vertices welded by position (proxies, docs/windows-workflow.md), so the inside should
ride on the skirt's own particles. It needs a one-sided shader (`CHAR_BASE_AlphaTest`): with `_2S` the two faces at one place would fight, while
one-sided each is culled from the other side, so even a lining that drifts a little through the skirt doesn't show from outside. 4,872 more
triangles, no more particles if the weld holds. The whole item takes the shader, so every edge the camera can see past needs an inside of its own
(the top's sleeves have their facings; the collar and the belt are closed).
- To check in game: that it moves as the 1.0.0.10 skirt did. If the doubled triangles double the air drag (`DragCoefficient` .4) and the swing looks
  slower, halve `DragCoefficient` and `LiftCoefficient` in cloth.json.
- Evidence: `tools/create_sock_hop_skirt.py` (stage 3d); temp/poodle/review/sock-hop-petticoat-v1.png
- Status: folded into the skill's references/cloth.md (§5) (2026-11-27). In game the coincident layers shaded in facets; the lining is now 3 mm inside. The drag check was never reported: nothing to fold

### 2026-11-25 · Reference · A drawn sheet has no single scale: compare each part at the scale it was fitted at
The Sock Hop sheet's figure isn't HUM_F's shape: fitting its belt and bust heights gives 5.83 mm a pixel, while the skirt (fitted in the rough test from
its waist down, and approved in game) is at 5.02. At the torso's scale the sheet's hem is 7 cm lower than the model's, which reads as a short skirt; at
the skirt's own scale the outlines match. Record each part's scale with its script and compare at that scale (`compare_sock_hop_turnaround.py
--scale=skirt`); don't refit an approved part to another part's scale.
- Evidence: temp/poodle/review/skirt1.png (torso scale) against skirt2.png (skirt scale); `tools/create_sock_hop_skirt.py`, `create_sock_hop_top.py` (PX)
- Status: folded into the skill's references/reference-matching.md ("Reading a drawn sheet") (2026-11-27)

### 2026-11-25 · Modelling · A band laid on a body's section hull shows the hull's corners; a wide swept section needs one winding, not a centre test
Two faults on the Sock Hop belt (a 58 mm band round the waist), both general:
- **HUM_F's waist is coarse:** the hull of her section at z 1.206-1.265 has a corner of 10-15 degrees every 10-18 mm, and the spine's groove is
  bridged by one 78 mm edge. A band at hull + offset (a ray from an axis plus a constant) keeps every corner: facets, and a crease across the
  back where the bridge ends. Smooth the radius along the ring (a Gaussian over 6 degrees, about 10 mm, mirrored at the middles), held to at
  most 0.5 mm inside the hull each pass: the corners are cut by 1.4 mm at most and the band reads as leather. A true offset (rounded corners
  of the offset's radius) isn't enough: the facets between stay flat.
- **Facing each quad away from its section's middle (`ml.orient` against the centre) flips quads near the edges of a wide, thin section**
  (57 x 3 mm) wherever the band curves up and down: the test leans on the 1.5 mm half-thickness against the quad's tilt. It showed as notches
  and ledges on the band's back. The Aerobics belt passed only because its section has no rows across its faces. Sweep every section in the
  same order and set one winding for all quads from one quad whose outward direction is known.
- Evidence: `tools/create_sock_hop_belt.py` (`gauss_ring`, the winding); temp/poodle/review/belt1_views.png against belt3_views.png
- Status: folded into the skill's references/modelling.md ("Rings round a body part", "Profile sweeps") and references/failure-modes.md (2026-11-27)

### 2026-11-25 · Modelling · A fitted knit top spans the cleavage only if each horizontal section over the bust lies on the body's hull
The Sock Hop top relaxed as the Y2K tee's membrane (bridging 75 mm, 90 mm under the bust) sank 22 mm between the breasts at z 1.38-1.40 and creased
down the middle below them; the sheet's front is one smooth form. A bridging length of 200 mm there changed nothing (21.5 mm), and edges across weighted 6 times the
edges down changed nothing either (22.3 mm): the neckline is fixed far behind the bust (y .078 against the apex's .165), so the pull down the front wins.
What a stretched knit tube does is lie on the hull of each horizontal section. With every vertex in front between the breasts (z 1.29-1.455, |x| < .11, faded at the
edges) pushed out to the fit body's section hull plus 4 mm, the valley is 0-1.4 mm. The tee (approved) has the valley; for a 1950s top it shows.
- Evidence: `tools/create_sock_hop_top.py` (`hull_push`, `cleavage`); run logs temp/poodle/top3.log, top4.log
- Status: folded into the skill's references/modelling.md ("A fitted top that bridges") and references/close-fitting.md §2 (2026-11-27)

### 2026-11-25 · Modelling · A roll along a curved edge: smooth its two edges along the edge, lay it over grooves, mirror the curve's control points
Three faults on the Sock Hop collar (a plush roll on an off-shoulder neckline), each with a general cure:
- **Sections walked out square to a curve loop on the inside of a bend** (129 crossings where the neckline turns from the chest onto the shoulder). Walk out once to find
  the two edges, smooth each edge along the curve and lay it back on the body, then build every section between the middle and the two smoothed edges: 0.
- **A roll laid on the skin dips into the spine's groove** and looks pointed at the back's middle. Lift each row along the curve toward its neighbours' middle, never in
  (a hull along the row, 80 passes): a U, as on the sheet.
- **A monotone cubic (`ml.pchip`) ends with a slope**, so a curve given from the front middle to the back middle and mirrored meets the middle at an angle (a V).
  Mirror the control points past both ends before fitting; the slope there is then 0.
- **`ml.pair` doesn't join the halves, and `ml.tidy` welds only along an edge**: the middle vertices stay doubled, each half shades on its own and a line shows down the
  middle (seen on the Sock Hop top's front and the collar's back). Map the mirror's middle vertices to the left's before `tidy`, as `create_y2k_accessories.py` does for
  the glasses' bridge: `ml.pair_welded` does it (the halves' middle vertices, by default those on x = 0). Earlier outfits still use `pair`; check their middles.
- Evidence: `tools/create_sock_hop_top.py` (the collar; `ml.pair_welded`); temp/poodle/review/top4_back.png against top10_back.png
- Status: folded into the skill's references/modelling.md ("A roll along a curved edge", "Symmetry: left first") and references/failure-modes.md (2026-11-27)

### 2026-11-25 · Cloth · Stiffer cloth: spring 500, damping force 500 and damping .10 (the user's pick); a damping force alone showed nothing
The user found the Sock Hop skirt (1.0.0.5) "pretty good" but maybe too fluid: "stiffer material", not heavier. Read from 7,997 game visuals with `ClothParams`:
`BendingStiffness` is 1 on all but one, `LinearStiffness` 1 on all but four and `StiffnessMultiplier` 1 on all, so those aren't what the game stiffens with. It uses
`AnimDriveDampingForce`: 0 on 91%, and 25-200 on its stiff robes and dresses (the Desire Dress spring 100 / force 100, `Robe_A` 225 / 75, the cult robes 200 / 150), so it
holds the cloth to the drawn shape's motion. In the solver, with that force working on the speed relative to the animation, our skirt's hem swing (walk / run, mm) goes 55 / 85 at 0,
27 / 58 at 5, 20 / 43 at 10, 14 / 26 at 25 [not the game]. A higher spring alone makes the hem faster and no calmer (spring 300: 53 / 94); `Damping` .04-.08 makes it slow
and heavy, which is something else. `StiffnessFrequency` scales `Damping` as well (per 1/frequency s). 1.0.0.6 tested 5 and 15 beside 0.
**In game (1.0.0.6): "once again I barely see any difference or any at all".** So the solver's drop (half the swing at 5) isn't what the game does; its model of this force
is mine and unproven. 1.0.0.7 set blue to 50 at the user's request: "even at 50 there's no noticeable difference". The value is in the pak, keyed by the mesh's own `ObjectID` as the game's
39 and the Maid mod's directly simulated meshes have it, so either the force does little or the game ignores our set. The range: a float, any finite number passes the builder; the game uses 0-200
(spring 5-500), the studied mods up to 500 (spring 1000); no limit is documented.
What is known about the spring: in the user's 1.0.0.4 side screenshot the skirt's depth at z .85 / .80 / .76 / .72 is 420 / 462 / 480 / 542 mm. The solver has 396 / 417 / 427 / 446 without a spring, 432 / 462 / 486 / 517
at 50, 441 / 476 / 510 / 539 at 75 and 448 / 485 / 519 / 545 at 100, so some pull is at work, nearer 50-75 than our 100 (Robe_D's 50 is the builder's fallback; whether the game has one like it isn't known). A setting nobody has seen
act isn't proven: "settings on a directly simulated mesh work in game" below only means they do no harm. Our set differs from the Maid's in one thing: ours lists the mesh in
`ClothProxyMapping`, hers leaves it empty.
**1.0.0.8, spring 500 and damping force 200 (the Flaming Fist robe's): "blue is definitely stiffer and more like how I'm imagining in my head. but it still has a little too much 'wiggle'".** So the game uses our
`ClothParams` on a directly simulated mesh, and a stiff look needs the pair: damping force 5, 15 and 50 at spring 100 showed nothing, while spring and force went up together here, so which of the two did it
isn't separated. The user takes the stiff one; 1.0.0.9 has 500 / 500 at their request. Against the "wiggle" the plain `Damping` went from .015 to .10 (1.0.0.10; the game's garments use
.015-.04 and one .15): "yup, B9 Blue is it. that's what I'm thinking in my head". So for a stiff full skirt simulated as drawn: spring 500, damping force 500, damping .10, the rest the Maid's
(stiffness frequency 100, linear stiffness 5). What each of the three did alone isn't separated.
Why, in the user's words: "the other settings made it look like very light thin silk like movement. which I imagine typical poodle dresses of the era were not made of that kind
of material". So pick the cloth settings for the fabric the garment is made of, not for a pleasing swing: the Maid's set (spring 100, damping .015) reads as thin silk. To test whether a setting acts, try the game's extreme first, not small steps.
Blue paint isn't the key: it is on 4 of 5 proxies with a damping force and on 10 of 10 with spring 100-225, but the skirt with none is still pulled.
- Evidence: `tools/create_sock_hop_test.py` (`CLOTH`); `docs/validation.md`, "Sock Hop rough test"
- Status: folded into the skill's references/cloth.md (§6, §11) and docs/windows-workflow.md ("Cloth settings and proxies", the pick corrected) (2026-11-27). The rough test's pick; the dress later went to spring 100

### 2026-11-25 · Cloth · The game also moves two rings of vertices beyond the red, so end the held part where the shape clears the colliders
Sock Hop 1.0.0.4 had the rear pinned 8 mm into the body's colliders, and in game it "jutt[ed] out sharply ... as if the character is wearing a bustle"
on all three skirts. The user's level screenshot, laid over the idle pose (955 px/m), shows the cloth leaving the body at z 1.122 at the rear, two
rows **above** the paint, with its corner at 1.083; in front it stands 16-19 mm before the belt, where nothing was red either. Only one reading of the
solver fits: the red vertices plus two triangle rings are simulated (the same two rings the proxy tables list), and the rings are reset to their
skinned place each step but still pushed by the colliders. Zero or one ring doesn't fit. 1.0.0.3's hidden rear belt fits too.
So everything within two rings of a red vertex must lie outside the body's own colliders at rest. For HUM_F a full skirt from z 1.24 clears them only below z 1.00-1.01 at
the rear (`Spine1_M` 16 cm, `Root_M` 14 cm), 1.09-1.10 in front and 1.13-1.15 at the sides; the Wavemother and the Queen skirts also start at 1.01. `full_skirt` finds that
edge per column, runs its rows along it and makes the two rings 10 mm each, so the held part ends where it must and no higher.
- **The held part takes no thigh weights** (theirs go to the pelvis). With them it bulges with the buttock in a crouch and the free cloth breaks at its edge.
- **Model the folds from the belt down.** A smooth held part over folded free cloth reads as a yoke with a seam; with the folds running through both the line nearly goes.
- Swelling the shape 10-15 mm to clear the colliders higher up puts back part of the bustle: not done.
- Open: in the sneak walk the free cloth still drops off the edge of the held part [solver]. Whether red that grows over 25 cm, as the game's skirts have
  it, softens that was the A/B in 1.0.0.5 (yellow at once, green graded): in game "it's difficult to see a difference. everything looks great right now". So the held part passed,
  and paint stays 0 or 1. (2026-11-26: on a proxy, graded paint did soften the edge in the run: entry "Paint that turns on in one row".) The sneak walk's bunching wasn't mentioned.
- Evidence: `tools/create_sock_hop_test.py` (`full_skirt`, `hang`, `paint`); `docs/validation.md`, "Sock Hop rough test"
- Status: folded into the skill's references/cloth.md (§3) and references/failure-modes.md; already in docs/windows-workflow.md ("Cloth settings and proxies") (2026-11-27). Passed in game on 1.0.0.5

### 2026-11-25 · Tooling · Overlay the user's screenshot on the posed model before explaining a fault
The rear shelf was first explained from the mesh and the colliders alone, and the fix missed, because it assumed the paint is where the cloth starts. Matching the
second screenshot to the idle pose (scale from the floor and the belt) gave heights to a centimetre, and those picked between four readings of the engine. A picture from
a level side view is worth asking for.
- Evidence: the entry above
- Status: folded into the skill's SKILL.md ("Reproduce the user's own view before changing anything") (2026-11-27)

### 2026-11-25 · Cloth · Pin a skirt where its own shape lies inside the body's colliders, and bind that part to the skin
In game the yellow Sock Hop skirt (1.0.0.3) looked "a bit raised/sticking out in the rear": a shelf under the belt. The HUM_F set's
ball at `Spine1_M` has a radius of 16 cm and stands 7 cm off the small of the back, and the skirt was free from z 1.16, where its drawn
shape lies 5-65 mm inside that ball, so the game pushed it out. Before a build, measure the depth of the skirt's rest shape in the
body's own set (bind pose; standing, walking, running and sneaking differ by a few mm) and pin what is deeper than 8 mm [mine]. At the rear
that is down to z 1.048, 65 of 784 free particles. In the solver the push-out falls from 59 mm to 10 and the hem's swing changes
by 10% or less. The front lies 12 mm in, the sides outside: not touched, nobody saw a fault there.
A pinned part no longer rides on the colliders, so it must follow what it covers: bound to the pelvis it let 4 mm of back skin through in
the sneak, and the belt let the skirt through. Both now take the skin's weights by distance (Gaussian, sigma 20 mm), not by smoothing over
their own mesh, so a coarse and a dense mesh bend alike, and the pinned part stands 9 mm off the skin [mine]: none through in 17 animations.
**In game it failed** (1.0.0.4: still a shelf, sharper): the 8 mm rule and "pin what is deeper" are wrong, see the entry on the two rings above. The weights and
the 9 mm stand.
- Evidence: `tools/create_sock_hop_test.py` (`in_colliders`, `near`, `paint`); `docs/validation.md`, "Sock Hop rough test"
- Status: folded into the skill's references/cloth.md (§3: weights by distance; the 8 mm pin as a dead end) and references/failure-modes.md (2026-11-27). Failed in game on 1.0.0.4

### 2026-11-25 · Cloth · In game the directly simulated skirt didn't clip and every skirt on a proxy did
Sock Hop 1.0.0.3 in game: "all show clipping to some degree except for Yellow". Yellow is the 56 x 16 mesh simulated as drawn. Green is moved by that very
mesh with the same settings, so there the drawn mesh differs from the simulated one only by the proxy table; blue and red
have proxies too. Where each of them clipped wasn't said, and why isn't known. So make a full skirt's cloth the drawn mesh itself. Nearly all of the game's
cloth uses a table (2,626 of 2,662 visuals with `ClothParams`), on tight or open skirts; mods simulate up to 1,605 particles in a dress. A drawn mesh that is simulated needs its
roundness in its own columns: 56 show as corners at the hem in the user's screenshot. Two finer ones (84 and 112 columns) were in 1.0.0.4; the solver
says they move alike but crumple more in the run. The user: "I can't tell much of a difference between the 3".
- Evidence: `docs/validation.md`, "Sock Hop rough test"
- Status: folded into the skill's references/cloth.md (§2) and docs/windows-workflow.md ("Cloth settings and proxies", corrected) (2026-11-27). The dress later shipped on a proxy of its own outside (1.0.0.15)

### 2026-11-25 · Tooling · The numpy cloth solver predicts shape and push-out, not which skirt clips
It drew 1.0.0.3's rear shelf as the user's screenshot shows it (59 mm, same place), so trust it for where colliders push cloth and for how a pin
changes that. It ranked the clipping backwards: yellow showing in 53% of sneak frames and blue in 0-3%, where the game showed none on yellow and
some on blue. Don't choose between skirts by its clipping counts.
- Evidence: ignored `temp/poodle/nvsim.py`, `flow_under.py`
- Status: folded into the skill's references/cloth.md (§10) and SKILL.md ("Lessons that hold on every outfit") (2026-11-27)

### 2026-11-25 · Cloth · A skirt's skinned shape must follow the thighs (the solver's advice; the game didn't bear it out)
**In game (1.0.0.3) blue and red, built this way on a proxy, clipped, and yellow, which stays with the pelvis, didn't** (entries above). What follows is
how the game's skirts are made; whether it helps a directly simulated skirt isn't tested.
The spring (`AnimDriveSpringForce`) pulls each particle to where skinning puts it. The Sock Hop skirt's weights stayed with the pelvis
(thigh share 0.12 at z 0.92, 0.29 at the hem), so a lifted thigh came through the shape the cloth was being pulled to, and the colliders had to fight it. The game's closed
skirts don't: the skin's own weights, 0.6 thigh at the sides by z 1.02, 0.8-0.9 by 0.95, all thigh below 0.87 (Robe_D, Robe_A, Desire Dress); the Wavemother's Robe
and the Eternal Queen dress the same way down to their panels. Copy the skin's weights to a skirt, averaged a little wider than the nearest
point (sigma 50 mm, so left and right blend across the middle). With the bloomers under it, frames that show something go from 53% to 0-3% in the sneak,
68% to 0% on the ground and 80% to 13-20% in the crouch's start [numpy solver, not the game]. With spring 100 the same weights fly the hem up
(31 cm at the 99th percentile of the run against 11); with 50 and damping 0.04 the lift is B1's. The user suggested the references: "look at other dresses in the
eternal queen mod or even the wavemother dress in Vanilla as a reference".
- Evidence: ignored `temp/poodle/flow_w.py`, `flow_opt.py`, `flow_under.py`
- Status: folded into the skill's references/cloth.md (§3, as a dead end) (2026-11-27). The game didn't bear it out (1.0.0.3)

### 2026-11-25 · Cloth · How the game and the studied mods paint and set a skirt (102 proxies)
Every hip-hung proxy of the HUM_F garments at hand, 75 of them closed all round. **Paint:** 95% are graded; a closed skirt is free from z 1.08, half at about 1.0, wholly from about 0.87
[medians]; the Wavemother's goes from 0 at 1.01 to 1 at 0.71 and the Eternal Queen's from 1.01 to 0.72. The drawn mesh is painted 0 or 1 only, and starts where the proxy's
red is about 0.25 (quartiles 0.02 and 0.40, 89 meshes). **Settings:** spring 25-100 (Robes 50, Wavemother 25, Queen 25), stiffness frequency 200-300, damping 0.015-0.04.
**Gap** to the skin at z 0.9-1.0: 20-50 mm. **Colliders:** none of their own, on either. What the Queen dress does under its panels is what we do: it hides `Thighs` (and `Torso`) and draws
its own body piece on the game's skin material, some 10 mm bigger at the hips. Ours, at 760 mm, is far fuller than any of them (widest closed one 560 mm at
z 0.8), and both named references are narrow panels that leave the sides open, so they prove the recipe, not the width. What the red grade does in the engine isn't known (bg3.wiki says
only that red paint turns physics on); both readings tried in the solver, a smaller mass and a limited distance, agree on the outcome.
- Evidence: ignored `temp/poodle/flow_all.py`, `flow_paint.py`, `flow_vis.py`, `flow_body.py`
- Status: folded into docs/windows-workflow.md ("Cloth settings and proxies") and the skill's references/cloth.md (§4) (2026-11-27)

### 2026-11-25 · Tooling · Calibrate a simulator against a reported fault before quoting it
The numpy solver's first count called 46-52% of run and sneak-walk frames bad, with or without a fault, because it counted rays up to 60 mm deep, which hit the far side of the
cloth. Counting 3-50 mm instead, 1.0.0.1 is clean in the walk and run and shows skin in the sneak, in the place of the user's screenshot. I took that to mean it can rank designs; 1.0.0.3 showed it can't (entry above). It still does
**not** reproduce 1.0.0.2's run and sneak-walk clipping, at 60, 30 or 20 steps a second, so it can't be used to explain that, and I had already
told the user that it did.
- Evidence: ignored `temp/poodle/nvsim.py`, `flow_sim.py`, `flow_dt.py`
- Status: folded into the skill's references/cloth.md (§10) and SKILL.md ("Lessons that hold on every outfit") (2026-11-27)

### 2026-11-25 · Cloth · Added hip colliders made the run clip more; the cause isn't known
To cover the buttock that stands out of the game's own colliders in a crouch, Sock Hop 1.0.0.2 added one capsule a side, fitted to 17
animations. On paper it covered every one by 3 mm; in game there was "more clipping when running and sneak walking", and none in the run had been
reported before. NvCloth averages the pushes of the shapes a particle is in, so a shallow new capsule could weaken the body's deep one beside it, but the calibrated
solver doesn't show that fault (entry above), so this is a guess. Without them and over the bloomers (next entry), yellow shows no clipping
in game (1.0.0.3). Don't add colliders beside the body's.
- Evidence: `docs/validation.md`, "Sock Hop rough test"
- Status: folded into the skill's references/cloth.md (§7) and references/failure-modes.md; already in docs/windows-workflow.md ("Cloth colliders") (2026-11-27). Cause not known

### 2026-11-25 · Cloth · Keep what is under a skirt inside the game's colliders: lean its weights on the thigh
A simulated skirt rests on the colliders, so what stands outside them shows through it. The vanilla HUM_F set covers the thighs by 13 mm
or more in all 17 animations tried and the hips by 7 mm in walk, run and sprint, but the outer buttock (z 0.91-1.06) swells past it when
the hip folds: 8 mm in the sneak pose, 13 at its end, 12 in the jump's crouch, 17 inspecting a corpse, 28 sitting on the ground
[measured]. That swelling comes from the blend of the body's weights there. The same surface with half the weight moved to the thigh bone
(z 0.87-1.06, outer and rear) stays 7 mm or more inside in every pose but the ground sit (3 mm out at a few vertices in front). So
hide the `Thighs` region and bring the thighs as a skin piece and the hips as bloomers with those weights. Where the skin piece runs under the bloomers
it needs the bloomers' weights, or it comes through them in the crouches. **In game (1.0.0.3), under yellow: "I can see no noticable clipping".**
- Evidence: `tools/cloth_cover.py` (the measure, for skin or any GLB mesh); `tools/create_sock_hop_test.py` (`toward_thigh`, `thigh_piece`, `bloomers`)
- Status: folded into the skill's references/cloth.md (§8) and references/failure-modes.md; already in docs/windows-workflow.md ("Cloth colliders") and tools/cloth_cover.py (2026-11-27)

### 2026-11-25 · Review · Check a skirt in the crouches, which the loops we use don't have
Walk, run, sprint and idle passed every check and the sneak pose showed skin. The poses that fold a hip deepest are
`STAT_Sneak_Combat_01_Loop`, `LOCO_Sneak_F_Combat_01_End`, `CMBT_Skill_JumpFlight_01_Cast`, `CUST_InspectingCorpse_01` and
`CUST_SittingGround_01`. To choose poses instead of guessing, extract every `HUM_F_Rig_DFLT_*` animation (1,175; 934 convert to DAE) and sort
them by how far the hip bends. Elves play the HUM_F animations too, so the user's elf is a fair test of them.
- Evidence: ignored `reference/game/anims-bulk/`, `temp/poodle/{scan,lowposes,margins}.py`
- Status: folded into the skill's references/skinning.md ("Test in poses"), references/cloth.md (§11), SKILL.md stage 9 and docs/outfit-art-workflow.md ("Game animations for pose tests") (2026-11-27). Its last sentence was wrong: elves have their own locomotion (see "Half-elves and humans move")

### 2026-11-25 · Review · Place colliders through the bones' skin matrices, not `world_pose`
`ap.world_pose` includes the animation's root motion, which the posed body in Blender doesn't, and put the colliders 6 cm off the
body. Use `ap.world_deltas(skel, an, t)[bone] @ skel.bind[bone]`, as the skin does, or the rig's own pose bones.
- Evidence: `tools/cloth_cover.py`, ignored `temp/poodle/sneak.py`
- Status: folded into the skill's references/blender-recipes.md §3a and references/cloth.md (§7) (2026-11-27)

### 2026-11-25 · Modelling · A skin piece must not split its outer edge
The Sock Hop leg piece is the body's own shins and knees, split once for a smoother calf. Splitting the top edge too would put a midpoint
on each edge that the thigh doesn't have: straight at rest, but off the thigh's edge once the knee bends, because its skinned place
isn't the middle of its ends' when their weights differ. Leave the outer edges whole, keep the body's stored normals there (turn the
rest by what the reshaping turned), and measure the join: the weights are equal and the gap is 0.002 mm at most over run, sprint and
idle [measured on the built GR2]. The crease behind a bent knee and the dark notch at the kneecap in the sprint are the body's
own: render the bare body in the same poses before blaming the piece.
- Evidence: `tools/create_sock_hop_test.py` (`leg_piece`)
- Status: folded into the skill's references/modelling.md ("Skin pieces"); already in docs/windows-workflow.md ("skin_suffix") (2026-11-27)

### 2026-11-25 · Cloth · The Sock Hop rough test: five skirts in one bag
To learn in game what a full flared skirt needs, one build carries the same drawn outline five ways: skinned (A), coarse cloth on spring
100 (B1), dense cloth on a 520-particle proxy at 225/75 (B2) and 1000/500 (B3), and a skinned one with 500 mm sides at the fingers (C),
each its own colour so a screenshot names it. In two walk and two run frames the skinned ones
keep their form. In the one sprint frame rendered, C's thigh comes through the front (a hem share of 0.60 of the thighs), A's doesn't
(0.50) [renders, not the game]. **The game's answer** (the user, 1.0.0.1): "I like Test B1 the most. Movement looks perfect and
natural." So a full skirt moves well as a directly simulated coarse mesh (56 x 16, 1,792 triangles) on spring 100, stiffness frequency 100,
damping 0.015 and linear stiffness 5. `ClothParams` and `skin_suffix` both load in game, and the leg piece passed ("Lower leg looks
great"). The proxy skirts drew no comment (1.0.0.3's clipped). B4, a dense skirt moved by B1's own mesh, was distorted in 1.0.0.2 ("The green dress is distorted
looking"): the builder's table had its rows in the wrong order (next entry), so B2 and B3 said nothing about proxies either.
- Evidence: `tools/create_sock_hop_test.py`, ignored `temp/poodle/rough-test.png`; `projects/sock-hop*`; `docs/validation.md`, "Sock Hop rough test"
- Status: folded into the skill's references/cloth.md (§1, §2, §11) and SKILL.md ("Lessons that hold on every outfit", A/B) (2026-11-27)

### 2026-11-25 · Cloth · How a coarse mesh drives a dense one: the ClosestVertices format
`ClosestVertices` is base64 of zlib of little-endian uint16, three per row; `NbClosestVertices` counts the uint16s. **Rows:** N of them, N
being the visible vertices within two triangle rings (neighbours by position) of one painted red. **Which vertex a row is for:** the
game moves those N to the front, so row i is for vertex i when it is one of them, and otherwise for the next one behind place N, in order.
Where the mesh starts with pinned vertices the rows are therefore not in vertex order. **How particles are numbered:** the proxy's
vertices welded by position, keeping triangles wholly within two rings of a red vertex, numbered by first appearance in that index list.
**Each row:** the three nearest particles, nearest first; weights are the inverse squared distances, normalised, and one under 0.1 is
dropped and written 65535.
- Proof: the row count is right on 419 of 420 stored tables (the game's and mods'); with this order the first particle is the nearest on 99.8%
  of the rows of 104 Toolkit-made tables (93% of them on every row) and 97.6% of 315 vanilla ones, whose misses looked at are multi-layer
  garments; the builder's own function repeats 25,106 of 25,114 rows of 29 mod tables.
- 1.0.0.2 wrote the rows in vertex order. Each vertex then took the entry four rows lower and the hem took the waist's: a flung hem ring and
  a notch under the belt, in game. Read in slot order, 1.0.0.3's packed table gives every row the nearest particle first (13 mm, at
  most 26); read in vertex order the same table would be up to 496 mm off.
- Skirbie's Toolkit-made visuals don't list the proxy in `Objects` (its index follows theirs); vanilla's list it.
- Evidence: `bg3outfits/cloth.py` (`slots`, `closest_vertices`); `test_closest_vertices_rows_follow_the_simulated_slots`; ignored `temp/poodle/cloth_*.py`, `table_check.py`
- Status: folded into the skill's references/failure-modes.md (one row); the format is in docs/windows-workflow.md ("Cloth settings and proxies") and bg3outfits/cloth.py (2026-11-27)

### 2026-11-25 · Tooling · Decode a format on every sample there is, not on two
The first table rule was read from two garments, Robe_D and Padded_A_1. The robe's rows fit vertex order, and that rule breaks on any
mesh whose pinned vertices come first, as ours do. The padded one's 85-98% was a miss to explain, not a rounding error. Extract all the samples in
the game and in the mods at hand (420 here) and count the exact matches; a rule under 100% on its own sample is still wrong. Then look
at the shapes the samples don't cover.
- Evidence: the entry above
- Status: folded into the skill's SKILL.md ("Read what the game reads") (2026-11-27)

### 2026-11-25 · Tooling · Read a GR2 as stored through LSLib.dll
Divine's glTF keeps the GR2's vertex and triangle order (957 of 957 meshes compared), so a table can be checked on the glTF. To be
sure, LSLib.dll reads the GR2 itself from pwsh (`Add-Type` with C# on `LSLib.Granny.GR2Utils.LoadModel`): load LSLibNative.dll and
granny2.dll first with `NativeLibrary.Load`, set the current directory and `APP_CONTEXT_BASE_DIRECTORY` to
`tools/external/lslib/Packed/Tools`, and pass `-nowarn:CS1701,CS1702`. Mesh names repeat within a file: choose by the index in the
`ObjectID` (`<GR2>.<mesh>.<index>`).
- Evidence: ignored `temp/poodle/gr2dump.ps1`, `order_check.py`
- Status: folded into docs/windows-workflow.md ("Read a GR2 as stored") and the skill's references/skinning.md ("Rigid items") (2026-11-27). The reader is `tools/dump_gr2.ps1` since 2026-11-27, matching the old output byte for byte and writing all of Color0

### 2026-11-25 · Cloth · Mods raise the spring to keep whole bodies in shape
In the 78 studied visuals with `ClothParams`, plain skirts and cloaks use spring 25-30 (vanilla's) or 100, dresses that must keep a
form use 225 with damping 75 (Scarlet, Loveless), 500/200, and simulated *naked bodies and bodices* use 1000 with damping 500,
stiffness frequency 1 and `AnimInfluenceMultiplier` 0.1-0.5. A body only keeps its form if the spring pulls each vertex to its
skinned place, so the earlier inference looks right; our own in-game test comes with the Sock Hop skirt. The Maid skirt uses spring
100 directly on the visible mesh, with no proxy.
- Evidence: `reference/game/mods-lsx/{eqlngerie,qmdrss,CHAR_MaidDress}`
- Status: folded into docs/windows-workflow.md ("Cloth settings and proxies", already there) (2026-11-27)

### 2026-11-25 · Reference · How Queen's Garments makes heels: a reshaped lower leg on the shin bone
Skirbie's "Queen's Garments" (`EQLngerie`, installed; extracted to the ignored `reference/game/mods/eqlngerie`) redraws the leg from
the knee down. One shared piece, `HUM_F_NKD_Feet_Heels` (3,392 triangles, vanilla skin material `5e46e917`, every vertex on
`Knee_L`/`Knee_R` alone), is listed beside the shoe for the Cyber Bunny, Seductress, Crimson Wings and Bifrost footwear. Pillar,
Scarlet, Primrose and Loveless carry their own. All mask `feet`, `shins` and `knees`. The heel's skin is lifted 8.0-8.6 cm over the
ball, the slimmest point moves up from z 0.13 to 0.22-0.24 (Loveless 0.17), the calf above it slims (z 0.28: vanilla 91 x 105 mm,
shared piece 66 x 84, Scarlet 63 x 81, Loveless 87 x 101), and from about z 0.40 up it is the vanilla leg. Tieflings get a copy with
their own skin material (`b3b205a0`). The Greco-Roman sandals need this; a shoe with a sock doesn't, unless the calf above the sock
has to slim: the poodle sheet's is about 75 x 93 mm at z 0.28 (5 mm a pixel), halfway between vanilla's and Scarlet's.
- Evidence: ignored `temp/poodle/heels.py`, `cmp2.py`, `leg-options.png`; `reference/game/mods-lsx/eqlngerie`
- Status: folded into docs/third-party-mod-study.md ("Heels on a reshaped leg: Queen's Garments"), the skill's references/footwear.md §1 and references/mod-patterns.md §1 (2026-11-27)

### 2026-11-25 · Planning · A heeled shoe over a sock needs no skin piece, only a choice of what the shoe follows
The skeleton's ankle joint stays 7.3 cm up, so a heel can't raise the character. A drawn 10 cm heel on a 2.8 cm platform still fits
HUM_F as drawn (scaled to a 25 cm shoe): the leg's skin above the `feet` region (z 0.10 up) lies inside the drawn sock and shoe in
side view, and the raised ankle falls where her leg is narrowest (54 x 77 mm at z 0.14). Only a bare, open shoe needs the posed-leg
skin piece of Serenity and the Queen heels. The cost is motion, because the joint sits in the shoe's shank, 8 cm below the drawn
ankle. Worst point under the ground, in the game's loops with the foot down, bare foot / sole on the foot / 80% shin and tilted
3 degrees / all on the shin: idle -3 / -2 / -5 / -16 mm, walk -17 / -18 / -24 / -22, run -14 / -11 / -33 / -47, sprint
-20 / -24 / -40 / -52. With the sole on the foot the heel cup squashes to x0.44 at push-off and the shoe loses its shape. At 80%
it keeps it, and the cup slides 3 mm on the leg in idle, 16 at most in the walk [measured in the side plane, not in game].
- Evidence: ignored `temp/poodle/heel.py`, `tilt.py`, `fig.py`, `heel-fit.png`; `docs/third-party-mod-study.md`, "A heeled shoe"
- Status: folded into the skill's references/footwear.md §1 and SKILL.md stage 1 ("Footwear") (2026-11-27)

### 2026-11-25 · Planning · A full flared skirt swallows the idle hands; measure it before the plan
In HUM_F's standing idle the fingers hang at x 0.257–0.287, z 0.84, and the wrists at x 0.24–0.26, z 0.97 [measured]. The poodle
skirt sheet, scaled to the body from waist to knee (5.0 mm a pixel), is 690 mm wide and 431 deep at finger height and 567 mm wide at
the wrists. Read as an ellipse, its edge lies 36–78 mm outside the right hand's fingers, and between 55 mm outside and 12 mm inside
the left hand's, which hangs further forward [measured]. The idle doesn't limit the depth. In the sprint a knee comes 0.45 m
forward, twice the drawn skirt's half depth (0.23). The one flared skirt measured in the studied mods, the Maid Dress's, stops at z 0.87,
above the fingers. As with wide trousers, start such a skirt with a block-out in the game's loops.
- Evidence: `tools/anim_poses.py` on `reference/game/anims/HUM_F_*`; the sheet "Retro Poodle Girl"; `HUM_F_ARM_Maid_Skirt.GR2`
- Status: folded into the skill's references/cloth.md (§2) and SKILL.md stage 1 (block-out) (2026-11-27)

### 2026-11-25 · Cloth · Vanilla swings a dense garment with a coarse mesh, and a spring setting may hold its shape
Robe_D's body (2,262 vertices) has a 373-vertex proxy, and Padded_A_1's (8,400) one of 318. `ClothProxyMapping` has the proxy
as `MapKey` with a `MapValue` node under it, per LOD, so vanilla cloth has LODs. Each proxy has a `ClothParams` node, named by its
ObjectID. The 452 in `HumanArmor.lsx` differ mainly in `AnimDriveSpringForce` (20–200, most 25 or 50), stiffness frequency,
damping and inertia; linear and bending stiffness are 1 on all. By its name the spring pulls the cloth to its skinned shape,
so it could hold a skirt's flare [inference, untested]. Our builder writes no `ClothParams` and no proxy.
- Evidence: `reference/game/HumanArmor.lsx`; `reference/game/vanilla/cloth/`; `bg3outfits/assets.py` (`ClothProxyMapping`)
- Status: folded into docs/windows-workflow.md ("Cloth settings and proxies": stiffness 1, proxy per LOD) (2026-11-27). The spring's hold is since shown in game (1.0.0.8)

### 2026-11-25 · Game data · The strong female body is Body Type 3 in the game's creator, not 2
The character creator's buttons read 1 Female, 2 Male, 3 FemaleStrong, 4 MaleStrong: `BodyTypeTemplate` in `CCLib_k.xaml` gives
each button its body as `CommandParameter` and its number as `Tag`, and `ChoiceButtonTemplate` draws the Tag as the button's
text [measured]. The controller's carousel has the same order. Races without strong bodies show only 1 and 2. Our plans, docs and
the Derethee 1.1 draft call `HUM_FS` "Body Type 2"; the Body Type 2 plan stated it without a source, and the user took it from
there ("It's considered BT2 I believe", 2026-11-25). Other authors agree with the game: a studied mod keeps `HUM_FS` in a folder
`BT3`. The same goes for 2: it is the regular male body, which no item here fits. The wrong number is in Derethee's 1.1 summary,
Mod Manager text (`bundle.json`), page, tags and update note, none of it published. The user, 2026-11-25: "leave it
alone for now. I think the community refers to it as BT2", so nothing is changed. They will confirm it later and asked to have it
brought up whenever body type numbers are discussed, and before 1.1 is published. Y2K and
Aerobics claim only Body Type 1. Read a label players see off the game's own interface files before using it.
- Evidence: `Game.pak`, `Public/Game/GUI/Library/CCLib_k.xaml` lines 2531-2570 and `CCLib_c.xaml` 2461-2475 (extracted to the ignored `reference/game/gui/`)
- Status: folded into the skill's references/release.md §2 and SKILL.md ("Read what the game reads") (2026-11-27). Decided 2026-11-27. The user: "let's refer to the body type as the game does. I can't find any consistent naming from other mod makers." The game's own text agrees: the creator's label is "Body Type", and its disguise texts say feminine, masculine, strong feminine and strong masculine in that order. Every text here now calls `HUM_FS` Body Type 3 (`BT3`), Derethee's unpublished 1.1 texts included; the user's own quoted words keep their 2. Players say it too: the same day the user saw Karlach called "bt3". File names and JSON keys keep it too (`body-type-2-plan.md`, `review/body-type-2/`, `bt2`, `-fs`), as do Derethee's built paks up to 1.1.0.26 and quotes of them in `docs/validation.md`, which were renumbered with the rest (so a quoted 1.1 text reads 3 where its pak says 2). Still open, for Derethee's records (listing review question 1): whether "a dark elf BT2" (1.1.0.3) was the strong feminine body or button 2, the masculine one; ask before Derethee 1.1 is published

### 2026-11-25 · Toolkit and release · What the live pages are tagged
Read on mod.io: Derethee has Equipment, Other, Body Type 1, the five races and English; Aerobics has For Fun as well. So the user
picks Equipment **Other**, not **Armor** as both listings say, and no "Patch 8 Tested". The filter list also has Dyes, Horns, Patch
8 Tested, Available on Mac and Console. Camp-clothes mods by others mostly use Armor.
- Evidence: the two mod.io pages and the filter list, 2026-11-25
- Status: folded into the skill's references/release.md (§2 Tags) (2026-11-25)

### 2026-11-25 · Toolkit and release · A listing doesn't explain a joke the art makes
The user had the line pointing out the mind flayer on the Y2K handbag removed: "keep the joke silent". Name what the item is,
and leave the visual jokes for players to find.
- Evidence: `projects/y2k/publishing/modio-listing.md`, review question 5
- Status: folded into the skill's references/release.md (§2) (2026-11-25)

### 2026-11-25 · Toolkit and release · Every listing asks players which body types they want
The user: "place a message in there that if players want other body types supported please post a comment in the
"Discussion" area. If enough interest is shown I'll consider adding support for that body type. Going forwrd, let's always
put this in our mod outfit descriptions. It's too much work to support all body types out of the box". So a first release
fits one body, and demand decides the next ones; the plan stage need not propose a long list. Goes into
`references/release.md` §2 (the listing) and stage 1's "Other bodies". The message also asks for the race [mine], since a
race with its own body needs its own fit.
- Evidence: `docs/windows-workflow.md`, "Release on mod.io" step 1; `projects/y2k/publishing/modio-listing.md`
- Status: folded into the skill's references/release.md (§2) and the skill's SKILL.md (stage 1, Other bodies) (2026-11-25)

### 2026-11-25 · Review · Y2K thumbnail uses original captures and current jeans
The thumbnail brief explicitly uses the screenshot collage rather than the
approved overview turnaround, and the current jeans render rather than the
earlier icon. The captures preserve the fine rope chain, round button and tan
stitching; the new render shows the reduced calf circumference, 644 mm versus
the earlier 826 mm [brief]. Follow these reference roles when reusing the art.
- Evidence: [thumbnail brief](../projects/y2k/thumbnail-brief.md), [validation](../projects/y2k/review/thumbnail-validation.md)
- Status: nothing to fold: which references one thumbnail used; the general part is the two 2026-11-25 Thumbnails entries (2026-11-25)

### 2026-11-25 · Thumbnails · Look at wrapped labels and the title's edges letter by letter
The spelling was right, and two words still touched something. The template's line spacing let the "g" of a wrapped label
run into the capital below, which Derethee's label has no descender to show. The title's "f" ran into the top border (the
other two thumbnails clear it by a few pixels). Zoom in on every wrapped label and on the title beside the border. Such a
flaw doesn't need a new image: move the line over a clean plate of its background (inpainted, then the letters' difference
from it put back), in a copy outside `art/modio/`, and let the user choose between the two.
- Evidence: `projects/y2k/review/thumbnail-validation.md`, "Second check and retouch"
- Status: folded into the skill's references/release.md (§1) (2026-11-25)

### 2026-11-25 · Thumbnails · Compare each icon with the current model before a brief names it
The thumbnail template takes the outfit from the icons, so a thumbnail inherits whatever the icons still show. The Y2K
jeans were slimmed after their icon was drawn (826 to 644 mm round the calf), and the icon was left as "close enough" for
its slot. In a large panel beside a character in the new cut, the two would not match. Put the icon beside an in-game
picture when filling in the brief. Where the model has moved on, name a fresh render from the icon's camera instead
(`tools/render_y2k_icon_refs.py --item=jeans --out=...`, 6 seconds) and leave the icon alone.
- Evidence: [Y2K thumbnail brief](../projects/y2k/thumbnail-brief.md), `projects/y2k/review/stage1-plan.md` §39 and §41,
  `projects/y2k-jeans/review/icon-reference.png` against `thumbnail-reference.png`
- Status: folded into the skill's references/release.md (§1) and docs/modio-thumbnail-template.md (Reference files) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-25 · Thumbnails · A brief with a particular character must still fit five reference files
The image tool rejects more than five reference paths (2026-11-23 entry). A three-item thumbnail already names four: the
style reference and three items. So a particular character gets one file: the user's four screenshots side by side, plus
the face and neck enlarged, with the game's button prompts covered and the originals untouched. A redrawn turnaround
sheet is a poorer source than the screenshots it came from. Y2K's lost the chain's twist, drew the round button as a
diamond and dropped most of the stitching.
- Evidence: `projects/y2k/review/thumbnail-character.png` (made by the ignored
  `temp/y2k/thumbnail/make_character_sheet.py`), `projects/y2k/art/promo/Y2K-Street-360-Tpose.png` compared with
  `projects/y2k/reference/front.png`
- Status: folded into the skill's references/release.md (§1) and docs/modio-thumbnail-template.md (Reference files) (2026-11-25)

### 2026-11-25 · Review · Y2K replacement references change the character
The user rejected the Shadowheart sheets and supplied four screenshots of an
elf with a bun and neck tattoo. Use those pixels as the new authority, without
carrying Shadowheart's identity or hair into the sheet. Their `right.png` faces
left and `left.png` faces right; order by visible direction, preserving asymmetry.
- Evidence: [reference mapping and invariants](../projects/y2k/review/reference-turnaround.md)
- Status: folded into docs/screenshot-turnaround-workflow.md (§1) (2026-11-25)

### 2026-11-25 · Export · Distance versions from the dense mesh, with seams and weights kept
Simplify by moving vertices onto existing neighbours only, so every vertex keeps its own UV, normal and weights, and let a vertex
on a UV or normal seam slide along its seam only. Drop what no ray gets out from, but keep a ring and 8 mm of it: with 4 mm and one
test spot per triangle, black teeth showed along the pocket rims. Cap the error beside another layer at half the gap, or the
waistband comes through its tab. Weigh normals less on thin forms, or a chain hardly simplifies. The Y2K items go from 263,400
triangles to 71,067 from 6 m, 35,312 from 12 m and 22,092 from 25 m, with 99% of the surface within half a pixel at 4K.
- Evidence: `tools/make_lods.py`, `.claude/skills/bg3-outfit-blender/scripts/lodlib.py`; `docs/windows-workflow.md`, "Distance versions"
- Status: folded into the skill's references/blender-recipes.md (§4) and the skill's SKILL.md (stage 7) and the skill's references/failure-modes.md (2026-11-25); right in game (1.0.0.20); the game's switching between levels isn't proven

### 2026-11-25 · Export · Fit distance versions to the sprint, not only the run
With run, raised arms and a bent spine in the error, the jeans' seat lost 3 mm in the sprint and another wall showed through the
back pocket as dark flecks, though rest and walk were clean. Two sprint phases in the fit (other phases than the ones checked)
removed them at the 6 m and 12 m levels for 9% more triangles. Sinking the covered layer did not: inner walls sink outward.
- Evidence: `tools/make_lods.py` (FIT, TEST); `projects/y2k/review/stage1-plan.md` §45
- Status: folded into the skill's references/blender-recipes.md (§4) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-25 · Review · Each mesh of an LSLib glTF has its own bone list
LSLib's glTF gives every mesh a skin of its own, with its own joint order. Posing the HUM_F body's LOD 1 by the LOD 0 skin's names
exploded it, and my check had counted 2,300 skin crossings in a walk that were really 81. Read the joints of the node's own skin
(`lodlib.joint_names`), and look at one posed picture before believing a posed count.
- Evidence: `tools/render_lods.py` before and after, `temp/y2k/lod/r2` against `r3`
- Status: folded into the skill's references/skinning.md ("Test in poses") and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-25 · Character renders · Supplied screenshot supersedes portrait fringe
The user supplied `shadowheart-head.png` to correct the Y2K turnaround likeness.
It shows a swept fringe exposing the forehead, unlike the blunt bangs in the
saved portrait and native render. Use that newer screenshot as the visual
authority for this revision; record the image edit separately from native renders.
- Evidence: [face reference](../projects/y2k/review/shadowheart-head.png)
- Status: nothing to fold: one revision's likeness; its general rule (the newest supplied pictures are the authority) is in docs/screenshot-turnaround-workflow.md §1 (2026-11-25)

### 2026-11-25 · Character renders · Echo Shadowheart has saved colour presets
The latest save resolves Echo Shadowheart to HUM Pallid -1 skin, Black Neutral
hair and Elf Green A eyes, rather than the origin companion's colour presets
[saved, resolved against local banks]. Reuse the native head/hair meshes but
rebake their materials with the saved selections.
- Evidence: [Shadowheart source check](../projects/y2k/review/Shadowheart-capture.md), ignored `reference/game/y2k-promo/installed-companion/presets.json`
- Status: folded into bg3-character-render's references/character-data.md (§3) (2026-11-25)

### 2026-11-25 · Working with the user · Turnarounds can use native game data
For the Y2K Shadowheart sheet the user expected us to create the views from game
data, then explicitly chose that approach. The screenshot workflow's four-view
layout can be kept while Blender renders native meshes and saved colours; record
that method so the result is not described as screenshot reconstruction.
- Evidence: [native render record](../projects/y2k/art/promo/Y2K-Shadowheart-360-Tpose-render.md)
- Status: nothing to fold: the bg3-character-render skill is that method, and the project's record names it (2026-11-25)

### 2026-11-25 · Reference · Latest party Shadowheart is the More Hirelings echo
The newest save's active-party Shadowheart is named Echo Shadowheart, entity
`a05d08b0-6fbe-fd6b-5562-06ea8ad00ab8`, owner 133 [saved]. Her creation, appearance
and portrait rows are 7, 8 and 7; her saved portrait shows black hair. Match this
save's identity before reusing older companion art or assuming origin appearance.
- Evidence: [Shadowheart source check](../projects/y2k/review/Shadowheart-capture.md#latest-save-and-identity)
- Status: folded into bg3-character-render's references/character-data.md (§3) (2026-11-25)

### 2026-11-25 · Release · Count the mod description before the first sync

The Y2K description was 251 characters, one over mod.io's summary limit, and nothing said so: the rule is in `references/release.md` §3 and the workflow, but no tool checks it. It was found by counting after the first sync, so the build and the sync were done twice. Count it when the bundle is written; `outfit.py build` or `toolkit` could warn above 250.

- Evidence: plan §44 of `projects/y2k/review/stage1-plan.md`
- Status: folded into the skill's references/release.md (§2) and the skill's references/failure-modes.md (2026-11-25); the build and the Toolkit sync warn since 2026-11-25 (`bundle_warnings`)

### 2026-11-25 · Tooling · The Bash tool halves backslashes, even in a quoted heredoc

A script written by a quoted heredoc came out with `"\\"` as `"\"`, so a `\\?\` long-path prefix broke silently (0 files compared). Write scripts that need backslashes with the Write tool, or use `chr(92)`; check a comparison's file counts before trusting "no differences".

- Evidence: `temp/y2k/pakdiff2.py`; the same with a render loop on 2026-11-24
- Status: folded into the skill's references/failure-modes.md (2026-11-25)

### 2026-11-25 · Working with the user · A tooltip says only what the item is

The user: "keep the description to just what the item is. don't mention body type or which slot it fits in." Body types and slots belong in the Mod Manager text and the mod.io listing, which must then carry what the tooltip no longer says (an Underwear-slot item comes in place of underwear). This replaces the tooltip part of `references/release.md` §2 ("That goes for tooltips") and its "the slot" in the text check. Derethee's and the Aerobics tooltips are cut the same way in source, for their next update.

- Evidence: plan §42 of `projects/y2k/review/stage1-plan.md`
- Status: folded into the skill's references/release.md (§2) (2026-11-25)

### 2026-11-25 · Icons · A coloured outline on an icon can be the game's rarity frame

The user asked for "the green outline" to go from a bag's icon. The PNG held 15 greenish pixels; the inventory draws a frame image per rarity (`rarityFrame_uncommon_*` in Game.pak), and the builder made every container Uncommon. Extracting the frames and `DataTemplates.xaml` and compositing the built icon in the real slot (80 of 92 px, the sheet sampled half a texel in) showed the answer and the alternatives in one picture. A container without a rarity has no coloured frame, so a frame in any colour can be drawn into its slot icon. The user then wanted no rarity on any outfit's items: new projects start at Common and containers have none (2026-11-25). Derethee and Aerobics were then rebuilt with the same bag frame for one look across the mods; a pak diff by file showed that the Y2K builder changes had left their meshes, textures and banks identical.

- Evidence: `docs/windows-workflow.md` "Container frame", `framed` in `bg3outfits/icons.py`, plan §40 of `projects/y2k/review/stage1-plan.md`
- Status: folded into the skill's references/release.md (§1) and the skill's references/failure-modes.md (2026-11-25); the facts are in docs/windows-workflow.md ("Container frame")

### 2026-11-25 · Modelling · A finished garment can be slimmed by a warp; nothing after the mesh is redone

The user found baggy jeans inflated after icons and deployment. Instead of a new cloth drop, every point moves toward the leg by a distance that depends only on its height, less near the leg and the shoe. Heights and the order outward stay, so layers can't pass each other, and UVs, weights and textures stay. The distance is solved from a target girth per height, smoothed, and drawn as a curve on a 1 mm grid: straight segments of 20 mm show in the outline. Fade it out where the cloth meets another item (the shoe, the waist). From the backup to the built pak took about ten minutes with the pose gates (file times); three mock-ups let the user pick first.

- Evidence: `tools/slim_y2k_jeans.py`, Y2K plan §38-39, `projects/y2k/review/jeans-slim-built.png`
- Status: folded into the skill's references/trousers.md (§4) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-25 · Modelling · Measure the girth along the leg before judging "baggy"

"Inflated" was a number: the leg's girth grew 141 mm from thigh to calf and closed at the hem. A wide leg that stays the same width down to the stack reads as wide; one that grows reads as a balloon. Print the girth every 100 mm at the model stage, beside the body's.

- Evidence: Y2K plan §38, §39
- Status: folded into the skill's references/trousers.md (§4) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-25 · Working method · Render drivers for several jobs are written in Python

A bash loop that calls `cmd //c` lost its backslashes twice (paths, then `$s`), and the failure left a "done" file that made the next wait pass at once. A Python driver with argument lists has neither problem (AGENTS.md already says argument lists).

- Evidence: `temp/y2k/slim/render_pair.py`
- Status: folded into the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Review · Measure generated icon files before delivery
The Y2K image calls requested 1024 × 1024, but all four outputs were
1254 × 1254 [measured]. Check actual dimensions, alpha and framing before saving;
resize on premultiplied alpha to meet the brief.
- Evidence: [Y2K icon delivery checks](../projects/y2k/review/icon-validation.md#delivery-checks)
- Status: folded into the skill's references/release.md (§1, After generating) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Icons · The icon-reference renderer is a library now

`iconref.py` (skill scripts) holds what Derethee's and Aerobics' icon-reference scripts each copied: camera, lights, preview material. It adds a pose for one item (a tee's sleeves hang with `arms-down-20`), see-through lenses, a world light for polished metal, the flip for the mirror-handed workbench with the key light still upper left, and metadata stripping. The two old scripts still carry their copies; move them when they are next touched.

- Evidence: `tools/render_y2k_icon_refs.py`, `projects/y2k/icon-brief.md`
- Status: folded into the skill's references/release.md (§1) and the skill's SKILL.md (library table) (2026-11-25); the two older scripts use it since 2026-11-25

### 2026-11-24 · Icons · A long thin piece is coiled for its icon reference

A waist chain's worn ring (246 mm) beside 156 mm sunglasses makes the glasses a third of the picture and the chain one pixel wide at 64 px. The chain's rings of vertices were laid along a double loop of the same length (links keep their size); the brief still asks for a chain and wire drawn about twice as thick.

- Evidence: `coil` in `tools/render_y2k_icon_refs.py`
- Status: folded into the skill's references/release.md (§1) (2026-11-25)

### 2026-11-24 · Working with the user · Sketch a container icon before writing its brief

The user names an object or sends a photo. A five-minute layout sketch drawn from shapes, with the 64 px copy under each variant, settled colour, emblem and how much white the fur takes in one exchange, and then served as the attachment in place of the photo (which showed a brand's character).

- Evidence: `projects/y2k/review/purse-sketch.png`, `tools/draw_y2k_purse.py`
- Status: folded into the skill's references/release.md (§1) (2026-11-25)

### 2026-11-24 · Textures · A cotton scan's uneven yarn reads as leather grain

The Poly Haven jersey's slubs (1.3-2.6 mm long at real size, 2-4 mm as drawn) stood out along the shadow's edge as worm-like pebbles: leather. Enlarging the scan enlarged them, so every step the weave was made "more visible" made the tee worse ("rough", "leathery", "too rough"). On a smooth plain cloth draw the knit instead, every stitch alike, or keep only the scan's periodic part. Dense cloths with their own texture (denim, terry, worsted rib) don't have this problem.

- Evidence: `projects/y2k/review/stage1-plan.md` §34, `temp/y2k/f060/term.py` and the layer pictures; the drawn knit in game (1.0.0.9): "A looks good"
- Status: folded into the skill's references/texturing.md (§2) and the skill's references/failure-modes.md and the skill's references/garment-details.md (2026-11-25)

### 2026-11-24 · Review · Judge cloth at the edge of a shadow, at the game's pixel size

Soft even light and Blender's denoiser hid what the game showed at once: grain shows where the light grazes. Render the piece under one hard light whose shadow edge crosses it, at about 0.45 mm a pixel (the user's inventory view on a 4K screen), no denoiser, and turn layers off one by one until the fault goes. Do it on the user's own screenshot's view before changing anything; three rounds were spent on guesses (crumple, then knit size, then weave against folds) that this would have settled.

- Evidence: plan §25, §33, §34
- Status: folded into the skill's references/texturing.md (§4) and the skill's SKILL.md (lessons) (2026-11-25)

### 2026-11-24 · Textures · Folds read off a picture carry the picture's noise

Shape-from-shading turned the sheet's own grain into 3-8 mm bumps (half of that band's tilt). Blur the recovered height by about the narrowest real fold (1.6 mm sigma here [mine]) before it goes into the map.

- Evidence: plan §34, `temp/y2k/f060/layers.py`
- Status: folded into the skill's references/folds.md (§5) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Textures · Compare weave with folds at the game's pixel size before changing the scan

**Wrong in game, see the entry on the cotton scan above: the measure is real, the conclusion drawn from it was not.** A cloth that reads leathery or plastic has folds and no weave left at the camera's distance. Box-filter the normal map to the game's pixel (about 0.76 mm at 2 m on a 4K screen [mine]) and measure the tilt below and above 3 mm: the tee 1.27 against 2.7, another scan at real size 1.38 against 2.7, the same scan's loops doubled and the folds cut by a fifth 2.57 against 2.62. A new scan at real size changes next to nothing; its size and tilt do.

- Evidence: `temp/y2k/f060/mips.py`, `projects/y2k/review/tee-fabric060.png`, plan §33; in game "too rough looking" (2026-11-24)
- Status: nothing to fold: the conclusion failed in game (2026-11-24)

### 2026-11-24 · Export · A mesh on one bone loses its weights and hangs at the rest pose

Divine's glTF import writes a mesh whose vertices all follow a single bone without weights and with flags 0 (not Skinned, not Rigid). In the game it stays where it lies at rest, so it looks right in the workbench and "off the face" in game. Join such a piece to a mesh that follows other bones, or give one hidden vertex 2/255 of a second bone; the builder now refuses it.
At the next fold: `blender-recipes.md` §2a and `skinning.md`'s "Rigid" row ("one bone, one influence") need the caution that this is per vertex, never for a whole mesh.

- Evidence: `bg3outfits/assets.py` check_bound, `projects/y2k/review/stage1-plan.md` §32, LSLib flags 0 / 16 / 40 for ours, mods' and Larian's monocle [measured]
- Status: folded into the skill's references/skinning.md ("Rigid items") and the skill's references/accessories.md (§5) and the skill's references/blender-recipes.md (§2a) and the skill's references/failure-modes.md (2026-11-25); the facts are in docs/windows-workflow.md

### 2026-11-24 · Review · "Off the body" in game is a binding question first

The crude glasses were "off the face" and I took it for the crude shape, fitted the real model against 31 heads, and the same fault came back. A piece that fits in the workbench and floats in game isn't a fit problem until it is shown to move with its bone. Ask whether it moves, or read the GR2's weights, before touching the mesh. And write in validation.md only what the user said: "the glasses follow the head" was my own inference.

- Evidence: `projects/y2k/review/stage1-plan.md` §32, validation.md 1.0.0.6
- Status: folded into the skill's references/accessories.md (§5) (2026-11-25)

### 2026-11-24 · Export · Read the GR2's own weights; the trip back through glTF hides missing ones

The export check compared positions, normals, weights and UVs vertex by vertex through GR2 to glTF, and the one-bone meshes passed, because the way back fills in weights the GR2 doesn't have. Read the GR2 with LSLib: BoneBindings, HasBoneWeights and UserMeshProperties.Flags (16 is skinned).

- Evidence: plan §31 (passed) against §32 (read with LSLib)
- Status: folded into the skill's references/skinning.md ("Rigid items") and the skill's references/blender-recipes.md (§4) (2026-11-25)

### 2026-11-24 · Export · Crossings by design go through the gate by exact number

Wires that run into each other and a lens in its groove cross on purpose, so "no crossings" can't be the gate. Let the model script count them and the export compare with that count, per mesh and per pair: any other number refuses. A threshold would hide a new fault among the old joints.

- Evidence: `tools/export_y2k.py` JOINTS, `projects/y2k-accessories/review/stage3-model.json`, plan §31
- Status: folded into the skill's references/accessories.md (§8) and the skill's references/blender-recipes.md (§4) (2026-11-25)

### 2026-11-24 · Modelling · Choose the diagonal of a twisted tube's quads

A quad is drawn as two triangles, split from its first corner to its third. On a tube whose rings turn (a rope, a twisted cord) one diagonal lies on the surface and the other cuts into it: 0.02 against 0.23 mm on a 3.2 mm rope with 8 rings a twist. Blender's own renders of the quads hide it in the normals; the silhouette and
baked AO show it (AO 0.82 on a convex crown). Work it out from the section (the middle of each diagonal against the true surface) and start each face at the corner that gives the good one: same vertices, weights, UVs and count.

- Evidence: `tools/create_y2k_accessories.py` (chain.faces), `temp/y2k/acc_diag.py`, plan §30.1
- Status: folded into the skill's references/accessories.md (§4) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Modelling · Seat a lens inside its rim

A lens that stops 0.05 mm short of the wire, to keep the crossing count at zero, shows a light line of skin all round. Let its edge end inside the wire, count those crossings, and give the export gate that number. A zero crossing count isn't a goal where one part really sits in another.

- Evidence: plan §30.1, `temp/y2k/acc_t1/zoom.png`
- Status: folded into the skill's references/accessories.md (§3) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Review · Metal needs something to reflect

Chrome, gold and gunmetal look flat or black under a plain grey world. Blender ships world lights (datafiles/studiolights/world: interior, studio, city...): `render_y2k_poses.py env=interior.exr`. Judge the maps under at least two, and judge the cloth's colours under the neutral grey, since the interior light is warm.

- Evidence: `tools/render_y2k_poses.py`, `projects/y2k-accessories/review/stage6-texture.png`
- Status: folded into the skill's references/accessories.md (§7) and the skill's references/blender-recipes.md (§5) (2026-11-25)

### 2026-11-24 · UVs · Pipes and ropes: lay the UVs out from the grid, and let a rope repeat

A part built as rings by sides needs no unwrapping: its strip is known exactly (length along u, circumference along v), in one island, with even density. A rope's strip is one whole number of twists, every other twist shares it, and then everything on its maps has to be a function that repeats: AO averaged by place across the
strand, links drawn at a pitch that divides the strip, gutters wrapped at its ends.

- Evidence: `tools/uv_y2k_accessories.py`, `tools/texture_y2k_accessories.py`, plan §29-30
- Status: folded into the skill's references/accessories.md (§6) and the skill's references/uv-layout.md (2026-11-25)

### 2026-11-24 · Textures · Match a tinted lens by the ratio to the skin beside it

Glass over skin is tint plus what shows through, so copying the picture's colour as the tint makes it too light. Measure lens over neighbouring skin in the reference (linear), take off the share that shows through (1 - alpha), and solve the tint from the rest. Draw the review lens without a shadow, or the skin behind it goes
black and the see-through share disappears.

- Evidence: plan §30.2
- Status: folded into the skill's references/accessories.md (§7) (2026-11-25)

### 2026-11-24 · Game data · How Larian's glass shader draws, read from its compiled code

`Base_Glass_Simple` is blended, not dithered (BlendStateID 0, as on `CHAR_BASE_AlphaBlend_2S`): opacity = BM alpha + 2 x (1 - N.V)^GlassFresnel, discarded under 0.001 in the forward pass and under 0.5 in the depth pass; colour = BM x ColorMultiplier, lit. RasterizerState 1 culls back faces, so a
lens is a front and a back sheet. The compiled shader is the authority when a vanilla material's parameters don't explain themselves.

- Evidence: `reference/game/glasses/*.asm` (ignored), `temp/y2k/glass_asm.py`; `docs/windows-workflow.md`
- Status: folded into the skill's references/accessories.md (§1) and docs/windows-workflow.md (the `glass_suffix` paragraph) (2026-11-25)

### 2026-11-24 · Review · A test build's A/B has to be visible at play distance

The crude glasses gave the two lenses different alpha (0.65 flat; 0.90 to 0.30) to learn how the glass draws. In game the user "could not see a difference": the difference doesn't read at camera distance, so the look taught nothing about the tint. Make the variants extreme (0.2 against 0.9), or put one question a part and say where to stand.

- Evidence: plan §26.6, `docs/validation.md` (1.0.0.6)
- Status: folded into the skill's references/accessories.md (§9) (2026-11-25)

### 2026-11-24 · Fitting · Glasses: fit one rigid pair on depth maps of every head that wears it

Measure the heads, not one head: cache front and side depth maps of all 31 heads (skin, lashes, ears, eyes), then report each part's clearance as min, 10%, 25% and median. The numbers say what moving a part costs on which head. Pads press in 1 mm, as real pads do. A test build's fixed offset from the eye stood the glasses off the face: 16 mm against 13 mm for a fitted pair; arms that end before the ear look as wrong as the gap.

- Evidence: `tools/measure_y2k_heads.py`, `tools/create_y2k_accessories.py`, plan §27
- Status: folded into the skill's references/accessories.md (§2) (2026-11-25)

### 2026-11-24 · Modelling · A chain's line must be smooth before its weights are

A chain that copies the body's outline shows its facets as kinks, and weights copied vertex by vertex bend it again in poses. Take the height as a few harmonics of the angle from the front, make the plan view convex (a taut chain bridges the spine), and smooth it over about its own thickness times five. Then weight it one set a ring, smoothed along the length. A rope is geometry: 8 sides a ring read as beads, 12 as twisted strands.

- Evidence: plan §27.3, `temp/y2k/acc_rope.png`; the user's 1.0.0.6 report
- Status: folded into the skill's references/accessories.md (§4) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Tooling · Glass needs a second material: the builder now has one

An item could have only one material. `glass_suffix` in material.json puts the meshes whose names end in it (`_Lens`) on a copy of the vanilla monocle's material, with their own Glass_BM/NM/PM. Copy a vanilla resource whole, off switches and group names too, instead of writing the
few parameters that seem to matter: the game's shader reads what the resource says, and nobody can see from outside which fields count. A test build first, with the two lenses different on purpose (one sheet against two, flat alpha against a gradient), answers several questions for one look in game.

- Evidence: `bg3outfits/assets.py` `glass_objects`, `tools/create_y2k_accessories_test.py`, plan §26.6
- Status: folded into the skill's references/accessories.md (§1, §9) and the skill's references/mod-patterns.md (§2) and docs/windows-workflow.md (the `glass_suffix` paragraph) (2026-11-25)

### 2026-11-24 · Game data · Real see-through glass on a character: Larian's monocle

The vanilla monocle (HUM_M, HUM_MS, DWR_M, GTY_M) draws its lens as a separate 49-vertex mesh, rigid to Head_M, on `Public/Shared/Assets/Materials/Base/Base_Glass_Simple.lsf` (MaterialType 27, `IsDiscardingPixels`, no dye channel,
only `ColorMultiplier`, `GlassFresnel`, `Reflectance`). Base colour carries graded alpha (about 112/255, 51-192); the file says `IsDiscardingPixels`, so blended or dithered is for a test build to show. So tinted see-through lenses look possible on an equipped item, as a second material in the visual: the builder allows
one material per item today (bg3outfits/material.py), so it needs work and a test build. `CHAR_BASE_AlphaBlend_2S` also exists in Shared's materials [not looked at].

- Evidence: `reference/game/glasses/` (extracted, ignored), plan §26.2
- Status: folded into the skill's references/accessories.md (§1) and docs/windows-workflow.md (the `glass_suffix` paragraph) (2026-11-25); built, and see-through in game since 1.0.0.6

### 2026-11-24 · Planning · One rigid face item fits 31 heads to a few mm

The 31 female heads that wear HUM_F's fit differ by up to 9 mm at the nose bridge and brow and 8 mm at the temples, but the eyes' height only by 6.8 mm. Measure the spread (`temp/y2k/heads_glasses.py`) before deciding the fit of
anything on the face: the fit is one per body, so choose the plane the farthest feature clears and say where the others stand off.

- Evidence: plan §26.2
- Status: folded into the skill's references/accessories.md (§2) (2026-11-25)

### 2026-11-24 · Textures · "Rough" in game is the 3-20 mm relief, not the scan

The user first passed the white tee, then found it "a little on the rough side" and asked if it was a setting or the texture. Compare the normal map's tilt by width (knit under 3 mm, crumple 3-20 mm)
against an outfit the user liked: the knit was no coarser than the leotard's, the crumple was 1.6 (3-8 mm) and 4.7 times (8-20 mm) as strong. Turn down the fold gain, fine crinkle and knit tilt together, on one sheet of
options (a light garment shows every bump, so judge at game light too). The setting beats a new scan: no download, same UVs, and only three maps change.

- Evidence: `projects/y2k/review/tee-smoothness.png`, plan §25, `temp/y2k/bands.py`
- Status: folded into the skill's references/folds.md (§5) (2026-11-25); it settled only part of it: the scan's yarn was the rest (the 2026-11-24 cotton-scan entry)

### 2026-11-24 · Textures · Read a garment's folds off the reference sheet's own pictures

The tee's folds come from shape-from-shading on the sheet, not from drawn fans. Lay each view on the model by landmarks (a linear map plus a thin
plate), fit the picture's light as a smooth function of the model's normals, divide it out, and integrate what remains along the vertical light to a height (gain
0.41-0.44, fitted from the pictures' own contrast). Project the heights back to the texels, weighting each view by its own normals.
What made it work: smooth the normals 7 mm before weighting (a seam's one-millimetre normal turn switches a view off and steps the height); fill hair, seams and
highlights from the cloth beside them instead of zeroing them (a zeroed mask edge draws a line along the light); high-pass and soft-limit the heights (tanh); fade the folds to
nothing at stitched lines; and cover what the sheet doesn't show with a fine invented crinkle. The check is the height-step count without stitching: 0 at 4096 and at 2048. Mind the mask
threshold too: a pale garment on a pale background needs the background's brightness read, not a fixed "white".

- Evidence: `tools/relief_y2k_tee.py`, `projects/y2k/review/stage6-tee.png`, plan §23; seen in game 2026-11-24 (1.0.0.4): the user first approved it, then found the tee's surface "a little on the rough side" (`docs/validation.md`)
- Status: folded into the skill's references/folds.md (§5) (2026-11-25)

### 2026-11-24 · Tooling · A knit scan has a direction, and long heredocs fail

The jersey scan's wales run along x: turn it a quarter so they run up the garment. The side-view seam read 12 px off until it was moved against the picture; puckers then
landed on the seam instead of showing as dents behind it. Long `python - <<'E'` heredocs with many quotes fail in Git Bash ("unexpected EOF"), and so does
`cat > file <<'PYEOF'` when the body holds an unmatched quote: write such scripts with the Write tool.

- Evidence: `tools/texture_y2k_tee.py` (KNIT)
- Status: folded into the skill's references/texturing.md (§2) and the skill's references/failure-modes.md (heredocs) (2026-11-25)

### 2026-11-24 · UVs · Lay out a plain, pale garment whole
Mirrored halves suit denim and leather, where the weave and wear carry the surface. A white tee is nearly all folds, the sheet's folds differ left to right, and the mirror line would run
down the chest. Laid out whole it costs about 30% of the density: 5,243 texels/m at 4096 (2,622 at 2048), against about 7,400 as halves [estimate]. Settle it in the plan by asking what the eye has to look at.
- Evidence: y2k stage1-plan.md section 22, `tools/uv_y2k_tee.py`
- Status: folded into the skill's references/uv-layout.md ("Decide first") (2026-11-25)

### 2026-11-24 · UVs · Sleeves orient by the arm, and long trims go straight
`ul.orient_islands` with its default up vector turns a sleeve 45 degrees off its own wales, because the rest pose's arm hangs at 34-45 degrees. Give it the shoulder-to-elbow direction.
A neckband or rolled hem is a grid: walk its quads and lay it as a rectangle from the rows' and columns' mean lengths (`straighten()`); it keeps stitches and ribs square and packs as a thin strip.
Cut a tube or a ring along the grid column that starts where the regions meet (`column()`): one vertex in, the edge across at each vertex, out at the facing's free edge.
- Evidence: `tools/uv_y2k_tee.py`
- Status: folded into the skill's references/uv-layout.md (Method) (2026-11-25)

### 2026-11-24 · Modelling · A replaced grid leaves its vertices behind
Dropping a part's faces from the lists and building a better version (the tee's neckband) kept the old vertices in the mesh: 672 loose ones, weighted and saved, found by `check_garment` only
at stage 5. Keep only vertices a face uses before the mesh is made.
- Evidence: `tools/create_y2k_tee.py` (`used`)
- Status: folded into the skill's references/modelling.md (checks) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Skinning · A close tee wants the body's weights almost unsmoothed
The tee's weights were first averaged 6 times everywhere and 60 times in the armpits, for soft folds. Her torso then came through the panels (1,997 crossings over 96 poses, to 5.7 mm)
and showed at the shoulder tips with the arms overhead: 4 mm off the skin there is no room for cloth that moves unlike it. With 2 passes and 4 in the armpit: 42, and only with the arms straight forward.
The panel and sleeve sources' limits (which skin each may read) matter only near the armpit; let both read any skin above it.
- Evidence: `tools/skin_y2k_tee.py` (`SMOOTH_N`, `PIT_N`, `FREE_Z`), y2k stage1-plan.md section 21
- Status: folded into the skill's references/skinning.md ("Sleeved tops") and the skill's references/close-fitting.md (2026-11-25)

### 2026-11-24 · Skinning · Sort a sleeved top's pose crossings by which part meets which cloth
A crossing count for a top with sleeves is mostly the arm hanging against the side: in the Y2K tee's idle 600 pairs, up to "14 mm of skin", all of it arm skin
counted against the torso panel. Split into her torso through the panels and her arm through the sleeve (faults) against the arm into the panel and her side into the sleeve
(the pose, like the body's own 78 crossings there). The total moved by a tenth between settings; the sorted torso count by 47 times, which is how the entry above was found.
- Evidence: `tools/check_y2k_tee_poses.py` (`torso`/`sleeve`/`arm`/`side`), y2k stage1-plan.md section 21
- Status: folded into the skill's references/skinning.md ("Sleeved tops") (2026-11-25)

### 2026-11-24 · Review · Draw the covered skin as a red light to see whether a crossing shows
It also found the one spot that showed, at the shoulder tips with the arms overhead, where the counts gave no hint. `tools/render_y2k_poses.py leak=1` paints the skin the tee covers at rest with a red emission and counts red pixels: 133 pictures (19 poses, 7 sides) in 2.5 minutes answer
"does any of it show" for the whole item, which counts and depths can't. Leave out the skin within 25 mm of an opening: it shows past the edge anyway. Pairs with
the rule to change only what shows.
- Evidence: y2k stage1-plan.md section 21
- Status: folded into the skill's references/skinning.md ("Test in poses") (2026-11-25)

### 2026-11-24 · Review · Head B's face bones are not in the body's rig
Head B drawn in a pose sent its face to the origin as long streaks: its face bones (and their vertices' weights) don't exist in the body's armature. Vertices whose weights
all miss the rig go to `Head_M`. The pose checks need the same or the neck's crossings are read off a torn mesh.
- Evidence: `tools/render_y2k_poses.py`, `prepare()`; `tools/check_y2k_tee_poses.py`, `load()`
- Status: folded into the skill's references/skinning.md ("Test in poses") and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Modelling · A loose-fitted top: one shell relaxed over a smooth body
The Y2K tee was cut like the garment (front, back, sleeve grids sharing their seam vertices), started on the body, then
relaxed in numpy as a membrane with the body as an obstacle and a weak pull toward it. One number sets the fit: the bridging
length L (pull = step/4 x (edge/L)^2 for a grid of quads). 30 mm follows the body, 75 mm spans cleavage and armpits like a
tee, 90 mm hangs straight from bust to hem. Seam vertices keep to planes (armhole, side, shoulder), so the cuts stay where
the pattern put them. Heavier edge weights near a spot draw the grid closer there without new topology. 8,340 vertices x
900 passes take 40 s. First full-resolution run: 0 crossings. The body needs smoothing first: PN triangles (shared normals
over the region splits), or its facets show in white cloth.
- Evidence: `tools/create_y2k_tee.py`, `projects/y2k/review/stage3e-tee.png`, plan §20 (worth moving into meshlib)
- Status: folded into the skill's references/modelling.md ("A fitted top that bridges") (2026-11-25)

### 2026-11-24 · Modelling · HUM_F's nipple isn't the most forward point, and the breast has a corner there
Most forward vertex: (±.065, .159, 1.369). Nipple: (±.0885, .158, 1.3895), found as the vertex standing farthest out of the
ring 8-14 mm round it; it stands 4.8 mm out of a cubic fitted round it. The profile is straight above and round below, so
cloth at an even offset looks pointed. Blurring 12 mm and adding back the blurred loss (24 mm) rounds only the corner; a
plain blur sinks the whole tip (6.5 mm) and lifting that back with a narrow bump makes a new cone.
- Evidence: `tools/create_y2k_tee.py` (ROUND, `blur`); plan §20
- Status: folded into the skill's references/close-fitting.md (§2) (2026-11-25)

### 2026-11-24 · Working with the user · A faint nipple outline in close tops
Asked for on the Y2K tee ("a very ever so slight outside of the nipple in the top"): a rise of a millimetre or two that shows
only in raking light. The leotard had one too. Offer it, small, on close-fitting tops.
- Evidence: plan §20; `references/close-fitting.md` (nipple dome)
- Status: folded into the skill's references/close-fitting.md (§2) (2026-11-25)

### 2026-11-24 · Texture, build · BM.png's values reach the game as linear, not sRGB
texconv takes a PNG without an sRGB chunk as linear, so `-f BC3_UNORM_SRGB` encodes it: PNG 100 is stored as 167 and decoded by the game to linear 100/255. All
built outfits are so. Our previews used `lin(tone)`, darker and with more contrast than the game: one reason a look "read flat" or pale in game. Fix for
new work: `texlib.preview_maps(..., as_built=True)`, and choose tones as linear ratios (0.155 of the leather for burned letters). Don't change the builder without
the user: it would darken every approved outfit. A builder fix is texconv's `-srgbi`, or an sRGB chunk in the PNG.
- Evidence: `projects/y2k/review/stage1-plan.md` §19.4, `game-brightness.png`; bg3outfits/assets.py (the texconv call)
- Status: folded into the skill's references/texturing.md §3, SKILL.md, references/mod-patterns.md and docs/windows-workflow.md "Paint textures" (2026-11-25); the builder stays as it is (the user, 2026-11-29: "yeah leave it alone")

### 2026-11-24 · User · The maker's badge goes on every outfit that has room for it
The user chose "5 natural 20" for the Y2K jeans' rear patch and wants it on all outfits from now on, where there is an area for it. So the
plan stage looks for one (waistband patch, belt end, boot tongue, hem label) and gives it unshared UVs at about 10 texels per mm. Masks, sizes
and the recipe: `shared/badge/README.md`; `tools/draw_badge.py`; `texlib.arc_frame` and `texlib.decal`.
- Evidence: `projects/y2k/review/badge-natural20.png`, plan §19.2
- Status: folded into the skill's SKILL.md (stage 1) and the skill's references/texturing.md (§2) and the skill's references/garment-details.md (2026-11-25)

### 2026-11-24 · UV, texture · Adding lettering to a finished item without touching the rest
One island can be moved to free room at its own density after the pack: turn and scale it only, give it its own UV group (appended at the end
of both scripts' lists, so old numbers hold), re-run the gate, and prove the rest by hashing each piece's UVs and vertices before and after. Then compare
the maps on covered texels only: gutters change where an island leaves or arrives. Free room: rasterise the other islands at a quarter size.
- Evidence: `tools/uv_y2k_jeans.py --badge`; `temp/y2k/uvhash.py`, `badge_cmp.py`
- Status: folded into the skill's references/uv-layout.md ("Adding a part to a finished item") (2026-11-25)

### 2026-11-24 · Texture · Lettering follows the part's middle line, not the map's axes
A straight strip round a curved hip unwraps bowed (radius 270 mm, 1.5 mm of sag over 57). Letters set along the map's axes would sit crooked on the
patch. Coordinates along and off the middle line, with signs taken from a baked grid (column = reading direction, row = up), put them straight
and settle the mirror-handed workbench at the same time: no sign is assumed.
- Evidence: `texlib.arc_frame`; plan §19.2
- Status: folded into the skill's references/texturing.md (§2) (2026-11-25)

### 2026-11-24 · Mesh · Measuring a simplified copy by distance alone misses the seams
99.5% of the surface within 0.2 mm looked like "two thirds of the triangles do nothing". Rendered with its textures, the same copy had torn stitch lines
at UV seams and wrong highlights where hard edges were merged: Blender's collapse keeps neither. Judge a reduced mesh textured, close up,
before quoting its count; protect UV seams and sharp edges, or generate the coarse version from the same curves.
- Evidence: `projects/y2k/review/triangles-compare.png`, plan §19.3; corrects the 2026-11-24 entry '"No cap" isn't "no care"'
- Status: folded into the skill's references/modelling.md ("Which triangles show") and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · User · "No cap" isn't "no care": measure which triangles show
The user lifted the triangle cap, then asked what 198,484 triangles would do to other players. The honest answer was that two thirds
of them do nothing: collapsing each piece until 99.5% of its surface had moved 0.2 mm left 62,072. Evenly subdivided generators spend
triangles on flat cloth, hidden walls and rivets (408 each). So with no cap: after the model is approved, measure each piece against
its own simplified copies, keep what shows, and carry the dense model's normals over. Say the cost for weak PCs when a stage
is reviewed, not at the export.
- Evidence: `projects/y2k/review/stage1-plan.md` §19.1; `temp/y2k/decim.py`
- Status: folded into the skill's references/modelling.md ("Which triangles show") and the skill's SKILL.md (stage 1, Triangles) (2026-11-25)

### 2026-11-24 · Export · Vanilla clothes nearly all have LODs; ours have none
Of the vanilla clothes and bodies measured, all but one (`ARM_Barbarian_A_Pants`) carry 1 to 4 further LODs, most halving from 6-15 m. Vanilla
trousers are 3,700-4,200 triangles and boots 2,500-6,400 close up; hair is the exception (42,484 and 53,424). Our items and most
studied mods draw the close-up mesh at every distance. The builder refused LOD meshes until 2026-11-25; it takes them now
(`assets.check_lods`), and `tools/make_lods.py` makes them.
- Evidence: `temp/y2k/lods.py` (worth keeping as `inspect_build.py lods`); `docs/windows-workflow.md`, "Distance versions"
- Status: folded into the skill's references/blender-recipes.md (§4) and the skill's references/mod-patterns.md (§2) and docs/windows-workflow.md ("Distance versions (LODs)") (2026-11-25)

### 2026-11-24 · Export · The GR2 stores UVs as half floats
LSLib rounds UVs to half floats (both ways read back equal to numpy's `float16`). Between 0.5 and 1 the step is 1/2048, so at 4096 a
vertex can sit 1 texel off; below 0.25 it is within a quarter. A dense mesh (4-5 mm cells, 15 texels) gets about 5% local jitter.
Renders with rounded UVs show no difference at the stitching. It means two things: don't rely on sub-texel UV alignment across seams
(margins cover it), and 8192 maps would have 2-texel errors. LSLib also reads tangents back turned by 90 degrees with the other
handedness, on Derethee's boots too, so that isn't a fault of a new export; compare those two meshes' numbers instead.
- Evidence: `temp/y2k/gr2cmp2.py` on both items; plan §18; `tools/render_y2k_poses.py` (`halfuv=1`)
- Status: folded into the skill's references/uv-layout.md ("Keeping the UVs through export") and the skill's SKILL.md (stage 7) (2026-11-25)

### 2026-11-24 · Export · Split a large item in meshes by pieces, under 65,536 exported vertices each
Splitting the item into two meshes (both in one GR2, one material) keeps 16-bit indices, which all our meshes in game have had. Count the
GLB's vertices, not Blender's: the jeans were 63,844 in Blender and 66,044 exported, so the button and rivets moved to the other mesh.
The exporter reads the GLB back and refuses a mesh over the limit. Check crossings between the meshes too: check_garment looks
at one at a time.
- Evidence: `tools/export_y2k.py`; plan §18
- Status: folded into the skill's references/blender-recipes.md (§4) and the skill's SKILL.md (stages 1 and 7) (2026-11-25)

### 2026-11-24 · User · Keep the loop short
The user asked why the texture stage had become so slow, and whether triangles or the CPU were to blame. Neither was the main cause:
of a 4.6-minute run about 10 s depended on triangles. The fix was in the tools (next two entries); an ordinary rerun is now about
a minute. When a stage's run passes two minutes, profile it before the next change rather than after the tenth, and say what is slow.
- Evidence: log times, `projects/y2k/review/stage1-plan.md` §17
- Status: folded into the skill's SKILL.md ("Working with the user") and the skill's references/texturing.md (§1) (2026-11-25)

### 2026-11-24 · Tooling · Cycles runs on the graphics card headless, with the same AO
`texlib.cycles_device(scene)` turns on the GPU (HIP here) for one run without saving preferences. A 2048 AO bake at 128 samples went
from 26 s to 4 s with the same values (mean difference 0.0000, largest 0.013); five review renders from about 27 s to 16 s.
`bake_ao` and `render_y2k_poses.py` use it; the older render scripts don't yet.
- Evidence: `texlib.cycles_device`, RX 9070 XT, Blender 4.5
- Status: folded into the skill's references/texturing.md (§1) and the skill's references/blender-recipes.md (§5) (2026-11-25)

### 2026-11-24 · Tooling · Noise on every core; cache the shadow apart from the lines
A 4096 garment has 11 million texels, and noise over them was three quarters of the compose, on one core. `texlib.by_chunks` runs
`fbm`/`vnoise` in chunks on all cores: the wash step went from 121 s to 30 s, and BM came out identical. Adding a seam line
redid the AO each time; AO depends only on the mesh, so it has its own cache now (`--rebake` lines 40 s, `--reshadow` AO 12 s).
- Evidence: `texlib.by_chunks`, `tools/texture_y2k_jeans.py` (`bake_shadow`)
- Status: folded into the skill's references/texturing.md (§1) (2026-11-25)

### 2026-11-24 · Textures · A one-sided part prints its AO on the half that shares the texels
The fly and the waistband's tab lie on the left only. Baked with them, the shell under them is black, and the right half reuses
those texels: a black rectangle beside the fly. Bake AO for the shared pieces without the one-sided ones, and take the one-sided
pieces' own AO from a bake with everything. Trousers have the same problem in motion: the other leg's shadow stays on the
inner thigh when the legs part, so below the crotch leave the other half out (blend over 60 mm).
- Evidence: `tools/texture_y2k_jeans.py` (`ONE_SIDED`, `bake_shadow`), `bake_ao(occlude_mirrored=)`
- Status: folded into the skill's references/texturing.md (§1) and the skill's references/trousers.md (§8) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Textures · One field per soft line, added up
Fold lines kept in one nearest-line field step where the nearest line changes: 530 height steps, and a thin curved crease drawn
on the shin. Give each soft line its own field with its own fade at the reach, and add the reliefs. Fade seams out at their ends
too (`ended`), and smooth a line laid by rays (6 mm): the mesh's facets kink it.
- Evidence: `drag0`..`drag6` in `tools/texture_y2k_jeans.py`; steps 530 to 68
- Status: folded into the skill's references/texturing.md (§2) (2026-11-25)

### 2026-11-24 · Textures · Chase the last few height steps
Fifty steps were left in one spot. They were a real fault: the yoke seam stopped 9 mm before the side seam, because stage 5 had given
some pocket-bag faces to the back panel's UV group and left their region tag alone, and the seam's field picks by region. Print
where steps are (position range and 25 mm cells), and crop the NM there. After a change to UV groups, make regions agree.
- Evidence: `height_steps_without_stitching` {} in `stage6-jeans-texture-report.json`
- Status: folded into the skill's references/texturing.md (§2) (2026-11-25)

### 2026-11-24 · Textures · Washed denim: measure hue by lightness, and contrast by band
The sheet's denim isn't one hue: red/blue runs from 0.93 in the dark cloth to 1.04 in the fade. A single dye colour over a grey BM
reads grey-green beside it. `encode_maps(cast=)` tints BM by the wash (4.5% here). For the amount of detail, scale the render to
the reference's pixels and compare the standard deviation of difference-of-Gaussian bands per body region; it showed the 4-8 mm
band too weak by a third on hips, knee and seat while the weave was too sharp, which the eye had read as "flat".
- Evidence: plan §17; `temp/y2k/sidecmp.py` (worth keeping as a tool)
- Status: folded into the skill's references/texturing.md (§2, "Denim that reads as worn") (2026-11-25)

### 2026-11-24 · Textures · Lines from a panel with loose walls
Pocket, fly and patch panels carry loose wall quads round them, so their free edges gave dozens of tiny chains. Take edges from the
panel's largest connected part only (`largest_part`). `texlib.kd_sided` gives the signed distance (positive to the left of the line,
seen from outside), so a seam can have its welt and rows on one side.
- Evidence: `tools/texture_y2k_jeans.py` (`largest_part`, `PANELS`), `texlib.kd_sided`
- Status: folded into the skill's references/texturing.md (§1) (2026-11-25)

### 2026-11-24 · UVs · Pack dense islands by their outlines
Blender's concave packer takes every face: the Y2K item's 34,000 faces (two 8,000-face leg panels) weren't done after four
minutes. Packing each island's triangulated outline and moving the island with it takes 6 seconds and gives the same kind
of layout, so densities and seams can be tuned by looking at the picture. `uvlib.pack_outlines` does it; a callback pins the
angle of islands with a grain and lets thin strips turn.
- Evidence: `uvlib.pack_outlines`, `tools/uv_y2k_jeans.py` (232 islands, 8,455 outline triangles)
- Status: folded into the skill's references/uv-layout.md (Method) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · UVs · A trouser leg's length sets the map's scale; spend the free space elsewhere
A leg panel is 1.2 m long and can't turn or be cut without a seam the reference lacks, so it fills a 4096 map's height at
about 3,280 texels/m whatever else is packed. The rest of the map is then free up to the width: raise the shoes' and small
parts' densities until the scale starts to drop. Cutting off the strip under the waistband (hidden, low density) also
shortens the panel.
- Evidence: `projects/y2k/review/stage1-plan.md` §16; scale 0.8006 before and 0.8000 after the raise
- Status: folded into the skill's references/trousers.md (§8) and the skill's references/uv-layout.md (2026-11-25)

### 2026-11-24 · UVs · A region tagged by a chart line is a stepped seam
The pocket bag's side edge was tagged where a chart coordinate passed a value, per face, so its border crosses the mesh in
13 mm steps. A UV seam on it breaks the weave in steps on the hip. Walk one grid column from the pocket's end instead, and
give the faces behind it to the back panel; draw the seam itself (groove, stitches) on its own straight line in stage 6.
- Evidence: `tools/uv_y2k_jeans.py` (`shell_layout`), the layout picture before and after
- Status: folded into the skill's references/uv-layout.md (Method) (2026-11-25)

### 2026-11-24 · Tooling · Quadratic loops hide in libraries until a dense item arrives
`uvlib.unflip` counted the triangles left over by scanning all loop triangles for every face: fine at 5,000 faces, hours at
17,000. It now indexes them by face; the whole stage-5 run takes 32 s. When a step that was instant on one outfit hangs on a
denser one, look for a full scan inside a per-face loop before changing the method. Print with `flush=True` in headless
scripts: Blender buffers stdout into a file, so a hung run shows nothing.
- Evidence: `uvlib.unflip`
- Status: folded into the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Tooling · Blender takes a relative render path from the drive's root
`scene.render.filepath = "temp/x.png"` wrote to `C:\temp\x.png`, not the project. Resolve output paths to absolute
before giving them to Blender.
- Evidence: `tools/render_y2k_poses.py`
- Status: folded into the skill's references/blender-recipes.md (§5) (2026-11-25); already there (with the review renders' paths)

### 2026-11-24 · Skinning · Wide trouser legs: weight by the angle round the joint, not the nearest skin
A leg 270 mm deep folds over itself behind the knee with the body's own blend (80 mm tall). Give each leg one function of
place instead: the shin's share by the side-view angle round the knee from the thigh's axis, 15-165 degrees behind and
50-130 in front, eased to a half at the axis; the thigh's twist mix by height; hem and shoe on one ankle fan, so they move
together. The legs bend cleanly to the sprint's 120 degrees, and cargo pockets take the same function at their own place.
- Evidence: `tools/skin_y2k_jeans.py`; `projects/y2k/review/stage1-plan.md` §15
- Status: folded into the skill's references/trousers.md (§7) (2026-11-25)

### 2026-11-24 · Skinning · Cloth folds over where the weight changes faster than 1 over the bend
A weight that goes from 0 to 1 over fewer degrees round a joint than the joint bends turns the cloth inside out there.
In front of the hip the body's own share goes 0.2 to 0.8 in 30 degrees and the run bends 50-70: use a straight ramp over
85 degrees where the cloth stands off the body. Noise counts too: ±0.05 of share 85 mm from the joint is 4 mm of travel,
more than the 2 mm left between rows. Averaging on the mesh (16 passes) kept the body's facets as noise, because dense
rows get less smoothing; a 12 mm Gaussian in space removed it. Folds at the pocket mouths in the run: 117 pairs, then 1.
- Evidence: `tools/skin_y2k_jeans.py` (GROIN, HIP_SMOOTH); plan §15
- Status: folded into the skill's references/skinning.md ("Weight ramps at a joint") and the skill's references/trousers.md (§7) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Skinning · Small hardware and laces: per-vertex weights from the surface right under
One rigid set per rivet (8 mm) and button (17 mm) left them 1-2 mm in or off the bending cloth in 40-50 of 66 poses. Taking
each vertex's weights from the surface right under it cleared them, with no bending to see at that size. Averaging fitted
lace weights over 3-6 mm sank the strands up to 1.1 mm into the upper: leave the fit alone (791 crossing pairs to 11).
- Evidence: plan §15; `tools/skin_y2k_jeans.py`
- Status: folded into the skill's references/skinning.md ("Sort every piece into one kind") and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Tooling · Pose dense items in numpy
Posing a 200,000-triangle item through Blender's modifiers takes seconds per move. `skinlib.bone_mats`, `game_mats`,
`deform` and `deform_normals` do the game's linear blend skinning on arrays: 95 poses with all crossing checks in about
80 s, and the posed renders use the same arrays with normals turned as the game turns them.
- Evidence: `.claude/skills/bg3-outfit-blender/scripts/skinlib.py`; `tools/check_y2k_jeans_poses.py`
- Status: folded into the skill's references/skinning.md ("Test in poses") (2026-11-25)

### 2026-11-24 · Modelling · Run check_garment on the joined item at the end of stage 3
The sneaker generator left 9,266 unused vertices and 12 zero-area triangles (points welded by position but not by index).
The crossing gates don't see them, and the exporter refuses them at stage 7. `meshlib.tidy(part)` before `make_object`
takes both out without opening an edge.
- Evidence: `.claude/skills/bg3-outfit-blender/scripts/meshlib.py` (`tidy`); plan §15
- Status: folded into the skill's references/modelling.md (checks) and the skill's SKILL.md (stage 3's gate) (2026-11-25)

### 2026-11-24 · Reference · Solve a detail tile's camera, with roll, before judging form
A close-up tile on a reference sheet has its own camera. With yaw and pitch guessed (62°, 11°), the Y2K sneaker's toe
looked 10 mm too tall and nearly got cut down. A search over yaw, pitch, roll, field of view and shift, scored on outline
landmarks, gave 65.7°, 9.0° and 4.3° of roll, and the outlines then agreed. After that, trace the tile's lines by
casting rays onto the model and reading them in an unrolled space (wall: length round the shoe and height; upper: girth
and length). The generator then draws them as curves in millimetres.
- Evidence: `projects/y2k/review/stage1-plan.md` §14; `tools/create_y2k_sneakers.py` (docstring, `LINES`, `MUD`, `EYE`)
- Status: folded into the skill's references/reference-matching.md (§5) (2026-11-25)

### 2026-11-24 · Modelling · Drawn ridges: triangulate round them, with a band beside each edge
Ridges on a sole's wall went through three versions. A height field on the grid gave stair-steps wherever a ridge ran
across the rows. Splitting grid faces along the lines left nicks (unsplit faces, slid vertices). A constrained Delaunay
triangulation of the unrolled wall, with each ridge's foot and crest as edges, put the edges right, but the shading
beside them was still toothed: smooth normals fade over the first triangle beside the crest, and its width followed the
grid's stagger. A third and fourth line 1.5 mm outside the foot and crest (left out where another ridge's edges run)
makes that width even. `shoelib.mesh_strip`.
Also: thin the grid's columns where stations crowd (`col_gap`), keep grid points out of the ramp (`clear`), and don't
mark edges on the wall sharp: an angle threshold near the ramp's own angle (50°) marks them here and there.
- Evidence: `projects/y2k/review/stage3d-sneakers.png`; `shoelib.mesh_strip`, `Line2`; `tools/create_y2k_sneakers.py`
- Status: folded into the skill's references/modelling.md ("Drawn ridges") and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Modelling · Panels cut into a shell, and strips laid on it
- Panels with two parallel thin edges (shoe straps, piping) come out ragged when cut into the upper. Lay them as strips
  on it, and let each edge of the strip run to the sole line on its own, so the cut end hides behind the sole's lip.
- Where two panels' outlines meet in a corner, cut each outline alone before the panels are raised; the corner then has
  a vertex. `split_field` snaps a crossing within 12% of a vertex without moving it, so call `pull_to_line` first, or the
  edge jogs by up to 0.8 mm.
- What a sole's lip must clear (panel heights under it) has to be a smoothed function round the outline. Read station by
  station it steps, and the lip shows the step.
- A lug notch's inset should go along one axis: along the outline's normals, narrow stations cross where it turns.
- A fillet between two solids that starts at a plane needs fading in (`FILLET_FADE`), or it bumps the corners there.
- Laces: one strand from eyelet to eyelet, narrowing to rounded tips, laid over what is already there. Blunt ends on
  top of the eyestay read as stumps.
- Evidence: `tools/create_y2k_sneakers.py` (`lay_strip`, `THICK`, `add_lace`); `shoelib.terrace`
- Status: folded into the skill's references/modelling.md (panels) (2026-11-25)

### 2026-11-24 · Tooling · Delete old renders before a run
A preview script that failed left the last run's pictures in place, and the composite looked like a result. The wrapper
now deletes its outputs first.
- Evidence: `temp/y2k/shoe.sh` (2026-11-24)
- Status: folded into the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Triangle budget · No cap without a technical reason
The user: "don't cap yourself with triangle use, unless there is a technical reason to do so", and only be careful where
it would cause a rendering problem on low-end PCs. This replaces "cap at the largest comparable example mod". The Y2K
jeans lost detail to that cap (a saw-toothed hem, a flat cargo pocket) before the user lifted it. The limits that are
real: no 65,535-vertex limit in Divine (32-bit indices, tested below); no LODs are built, so every triangle is drawn at
every distance. Spend on outlines and modelled forms.
- Evidence: `projects/y2k/review/stage1-plan.md` §5.6; [docs/third-party-mod-study.md](third-party-mod-study.md)
  "Vertices in one mesh"
- Status: folded into the skill's SKILL.md (stage 1 "Triangles", stages 3 and 7), references/modelling.md,
  reference-matching.md and mod-patterns.md, and scripts/inspect_build.py's flag (2026-11-24, user's OK)

### 2026-11-24 · Tooling · Divine's GR2 keeps more than 65,535 vertices
A 110,664-vertex, 166,326-triangle skinned GLB went through Divine to GR2 and back with the same positions and faces and
32-bit indices. An item that big hasn't been in game yet.
- Evidence: 2026-11-24 test, recorded in [docs/third-party-mod-study.md](third-party-mod-study.md)
- Status: folded into the skill's SKILL.md (stages 1 and 7) and scripts/inspect_build.py (2026-11-24)

### 2026-11-24 · Modelling · Smooth a cloth drop by subdivision, not by simulating it again
A dropped hem on 9 mm cells had corners of up to 1.45 mm on its rolls. Settling it again as cloth at 4.5 mm crumpled it
(a finer cloth buckles at a finer scale and loses the approved shape). 4-point subdivision both ways passes through the
drop's own points; six Taubin passes (0.5 / -0.53) fading in from the plain leg remove the corners. The shape is the one
the user approved.
- Evidence: `finer()` in `tools/create_y2k_jeans.py`; plan §13
- Status: folded into the skill's references/trousers.md (§5) (2026-11-25)

### 2026-11-24 · Modelling · Drawn folds must be wider than the grid that carries them
Gathers 2.8-3.6 mm wide (Gaussian width) on a 4.5 mm grid came out as saw-teeth on the outline and creases that shade
wrong. At 4.6-5.6 mm wide on a 2.7-3.4 mm grid they read as cloth. Equal, long, parallel gathers read as knitted ribbing;
short ones of uneven length, leaning outwards at the corners, read as a gathered pocket. A step in the layer below (the
pleat's edge) prints through a flap as a dent: stop it before it goes under, and take the highest point over a few mm.
- Evidence: cargo pockets and flaps in `tools/create_y2k_trims.py`
- Status: folded into the skill's references/trousers.md (§6) and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Modelling · Patch pockets, flies and raised pocket mouths cut out of the shell's own faces
Sewn-on panels that must follow a curved shell are easiest as copies of its faces, cut to shape and laid on top:
- Copy the faces (subdivided once), cut with `shoelib.split_field` along signed-distance fields in an (arc, height) chart,
  lift along the shell's smooth normals by 0.25 mm plus the thickness, and close with walls that have their own vertices.
- **Cut one field after another, not one combined polygon:** where two fields meet, the corner stays sharp. One polygon's
  corner is chamfered by a grid cell. Let the polygon run past the edge the other field makes.
- **Put the cut's vertices back on the line afterwards** (a step along the field's gradient on the surface). split_field
  snaps near-crossings onto existing vertices, and the outline wobbles by up to 12% of a cell.
- **Draw curves through Chaikin corner cutting.** A resampled polyline keeps its control points as kinks, and a clay
  render shows them.
- A raised edge (a pocket mouth) is the same cut left in the shell: raise the outer side along the cut, fading away over
  15-20 mm, and fade it to nothing before it goes under another piece or ends. Run the curve past its visible end, so
  the corner's chamfer lies where the height is already 0.
- Split what split_field leaves with more than four corners, so the mirrored copy triangulates the same way.
- Evidence: tools/create_y2k_trims.py `panel`, `onto`; tools/create_y2k_jeans.py `bag_g`, `mouth_h`;
  projects/y2k/review/stage3c-trims.png
- Status: folded into the skill's references/modelling.md ("Panels cut from the shell") (2026-11-25)

### 2026-11-24 · Modelling · Weld a mirrored piece at the middle by vertex pairs, not by distance
Merging by distance at x = 0 also merged the copies that a wall's edge keeps for its hard corner, and the shared normal
showed as a dark spot beside the overlap. Weld each centre vertex to its own mirror image only (index + half).
- Evidence: tools/create_y2k_trims.py `make`
- Status: folded into the skill's references/modelling.md ("Symmetry") and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Review · Compare asymmetric pieces with the render mirrored, and judge relief in a lit clay render
The fly, patch and button sit on one side, and the workbench is mirror-handed: flip the renders before setting them beside
the sheet (its 45-degree view then pairs with the model's 315). Workbench's flat matte light hid the 1-2 mm steps; a
Cycles clay with one key light at the upper left showed every step and gap in 1-2 minutes.
- Evidence: projects/y2k/review/stage3c-trims.png
- Status: folded into the skill's references/reference-matching.md (§6) and the skill's references/trousers.md (§9) (2026-11-25)

### 2026-11-24 · Cloth · Stack baggy trouser legs on the shoes with a cloth drop
A long leg tube with its top pinned and its last row pinned too (led by a shape key to the hem's designed place on the
shoe) folds into the sheet's stacked rolls by itself: cut it 13-18 cm too long, start it raised, lower the top over 100
frames. What mattered:
- **Pin the hem where the sheet draws it.** A free hem slides off the sole.
- **Fold size is bending against weight.** Angular bending 22 with mass 0.3 and gravity 4 gave 3-5 cm rolls; bending 2
  crumpled at 2 cm, 80 and over shook (30 mm between frames). Print the movement between frames: under 8 mm is settled.
- **The collider must be solid.** A shoe remeshed as a shell let the hem inside it, and nearest-normal tests then called
  the hollow "outside". A height field with the collar closed (max then min filter) is solid, quick and enough.
- A wall at the middle plane keeps the rolls off the other leg. Its thickness adds 3 mm, so keep the pinned leg outside
  it, or the first free row steps.
- Stiffen the turned hem (bending weight on its last 34 mm), smooth the creases afterwards (Taubin, 6 passes: saw-teeth
  from 10 mm quads), and check crossings on the mirrored mesh.
- A 40-90 s run: try four settings at once and choose by eye against the sheet. Freeze the result as data.
- Evidence: tools/drop_y2k_jeans.py; projects/y2k/review/stage1-plan.md §12.2, stage3b-jeans.png
- Status: folded into the skill's references/trousers.md (§5) (2026-11-25)

### 2026-11-24 · Reference · Scale a drawn sheet by the body under it before reading a garment as baggy
The Y2K sheet's jeans looked 25-40 mm off HUM_F's hips when overlaid at true height. The sheet's own body is bigger:
its waistband is 344 mm wide and 243 mm deep where HUM_F is 306 and 203 (1.13-1.19 times). Divided by that, the jeans
stand 2-10 mm off the hips and about 10 mm off the seat, and the bagginess starts under the seat. The block-out had
skipped the step, and the user read its seat as "super baggy". Measure the sheet's body at a landmark both show (the
waistband on bare skin) and scale the garment's outline by it, per region, before choosing offsets.
- Evidence: projects/y2k/review/stage1-plan.md §12; tools/create_y2k_jeans.py (docstring)
- Status: folded into the skill's references/reference-matching.md (§3) and the skill's references/trousers.md (§1) (2026-11-25)

### 2026-11-24 · Modelling · Trousers: build the hip from the body's hull, not from width and depth keys
Setting each section by its half width, front and back left a ridge across the hip at z 1.02, where the body's hull
changes shape (round belly above, squarer thighs below) while its extents hardly change. Taking the hull's radius by
angle instead, adding the ease, letting it fall nearly plumb under each bulge, and smoothing the whole (z, angle) grid
removed the ridge and gave the seat for free: 4.7-39 mm off the skin, median 6.8. The centre valleys (cleft, crotch
front) go on after the smoothing.
- The hands hang beside the hips inside the same z range: use only the faces joined to the trunk for hull rays.
- A U-shaped crotch seam on x = 0 (front, under, back) makes a real crotch; a flat box end is what looks baggy.
- Evidence: tools/create_y2k_jeans.py (`hip_grid`, `TRUNK_F`, `CROTCH`)
- Status: folded into the skill's references/trousers.md (§3) (2026-11-25)

### 2026-11-24 · Fitting · Slim the outer thigh where the hands hang, not the whole leg
The wide-jeans block-out sank the hands up to 27 mm into an outer thigh at x 0.222 in HUM_F's idle (23 of 48 hand-frames). Slimming
only the z 0.75-0.92 band to x 0.200 cut it to 3 of 48 (4 mm); the walk went 8 to 5. The legs' overlap when passing (21 mm walk, 37 mm
run) didn't change: that is set at the inseam.
- Evidence: projects/y2k/review/stage1-plan.md §11 [measured]
- Status: folded into the skill's references/trousers.md (§1) (2026-11-25)

### 2026-11-24 · Skinning · A wide trouser leg takes the body's mean weights at its height
For a tube that isn't near the skin, the nearest-skin copy splits a ring between bones. Averaging the body's weights per 10 mm of leg
height (one side at a time, Gaussian 40 mm) lets each ring bend as one and picks up the body's own Hip_Twist bones; blend to the
nearest-skin copy over the hip (z 0.92-1.03).
- Evidence: tools/create_y2k_jeans_test.py, 0 crossings at rest; walk and run loops checked in renders
- Status: folded into the skill's references/trousers.md (§7) (2026-11-25)

### 2026-11-24 · Tooling · Nearest-normal "inside" tests lie near open edges
With nearest-face normals, a hand in the run loop read 55 mm inside open-topped jeans and the legs read 60 mm (the search radius). A
ray-parity test in two or three horizontal directions gave 0 and 37 mm, agreeing with the block-out. Use parity for inside/outside
on an open garment.
- Evidence: the test-build hand check, 2026-11-24
- Status: folded into the skill's references/skinning.md ("Test in poses") and the skill's references/failure-modes.md (2026-11-25)

### 2026-11-24 · Planning · Wide trousers on HUM_F: hands, footwear, hem and masks, from a block-out in the game's loops
Before planning the Y2K baggy jeans I skinned a crude block-out (legs 210-220 mm wide, 270 mm deep, scaled from the
sheet) by height along the leg bones and posed it in HUM_F's idle, walk, run and sprint. A throwaway block-out in
the real loops finds a wide garment's limits before any modelling.
- **Hands set the outer thigh.** In idle and walk the hands hang at z 0.83-0.86, against the thigh. With the outer
  line at x 0.222 they sat up to 27 mm (idle) and 30 mm (walk) inside the cloth, in 23 and 8 of 48 hand-frames; run
  and sprint were clear. A T-pose sheet can't show this. Keep the thigh slim and pockets flat at hand height, full
  from the knee down.
- **The legs' passing frames overlap**, inner seam into inner seam, 21 mm in the walk and 37 mm in the run, for a
  frame or two. The game's idle stands wider than the bind pose (knees 224-235 mm apart, bind 198), and the walk's
  ankles come to 81 mm. Keep about 10 mm a side clear of the midline at rest.
- **Any boot fits under a wide leg.** Six vanilla leather boots, the Deva camp shoes, the Aerobics high-tops with
  warmers and Derethee's boots all stay within x 19-178 and y -154..26 from z 0.13 up, and x 37-159, y back to -125
  below; toe boxes reach y 180 at the ground and 159 at z 0.05-0.09, so the hem's front edge must rise over the instep.
- **Masks.** The `Thighs` region tops out at z 1.089 in front, 1.135 at the sides and 1.129 at the back: a low-rise
  waistband at the sheet's height lands on its edge. Raise it 10-15 mm [mine] and `Thighs` can go. Don't mask `shins`
  under an open hem: the foot region ends at z 0.095-0.099, so a lifted hem would show a hollow ankle.
- **Trousers may go in the shoes slot.** Vanilla's `HUM_F_ARM_Druid_A_1_Pants_Footwear` (visual slot `Footwear`) masks
  `Thighs`, `knees`, `shins`, `feet`, `Underwear_Panties`, `Private_Parts` and `ModestyLeaf`. The builder needs no
  change. None of vanilla's 20 hide codes covers footwear, so a *body* item with shoes can't hide the shoes slot.
- Evidence: `projects/y2k/review/stage1-plan.md`, `stage1-blockout-vs-sheet.png`, `stage1-blockout-loops.png`;
  scripts in `temp/y2k/` (git-ignored)
- Status: folded into the skill's references/trousers.md (§1, §2) (2026-11-25); the jeans with their shoes in the shoes slot passed in game (1.0.0.2, 1.0.0.13)

### 2026-11-24 · Fit · Check a body's painted areola, not just its nipple, before setting a neckline
Derethee's corset, carried from Body Type 3 to the female half-orc, cleared her nipple by 15-33 mm in every pose,
yet in game a little of each nipple showed at the outer top of both cups. The nipple shape is not what shows: her
body mask (`HRC_F_NKD_Body_A_MSK`, blue channel, also in green) paints an areola disc about 40 mm across, peaking at
123/255, which Body Type 3's mask does not have. Its top rose 11 mm above the cup edge from the front and up to
24 mm seen from above and to the side.
- Measure cover against the body's own mask, not the mesh: sample the mask blob on the body (by UV), pose it, and
  cast rays toward the camera from front, above and the sides. Report how far the edge must rise at a third, a
  half and three quarters of the blob's peak.
- Bodies differ here; compare each new body's MSK (and CLEA) with the one the garment was fitted to before
  carrying a neckline over.
- Raise only the part that needs it: `tools/raise_dorothy_neckline.py` lifts the outer cups 12 mm by column with
  smoothstep fades and keeps the skin distance, layers and cord gaps; the rule rebuild had stretched the
  embroidery 2.2x on this body.
- Evidence: `projects/dorothy/review/halforc-plan.md` §19, `review/halforc/stageG-neckline.png`; the user's
  screenshot, 2026-11-24
- Status: folded into the skill's references/other-bodies.md (§1 "What does its skin paint?", §3 neckline); the skill's references/failure-modes.md (2026-11-24); the 12 mm lift passed in game as 1.1.0.23

### 2026-11-24 · Builder · A race with a DefaultParent draws its own visual only if ParentRace says "no parent"
Derethee 1.1.0.19 gave the female half-orc her own clothes visual in the item's `Visuals` map, but in game she
wore Body Type 3's mesh, clipping at the abs and knees. Her equipment race (`eb81b1de`, the player template's
`EquipmentRace`) has `DefaultParent` Human Strong Female. The game follows DefaultParent unless the item's
`ParentRace` map lists the race with the zero GUID. All 514 vanilla templates with a race map pair them: each
DefaultParent race in `Visuals` has a `ParentRace` entry (513 exactly, the other with an extra redirect). The
builder had copied only the parent's `ParentRace` entries, so a race it appended (the first: her) had none.
- Fix: `race_entries` gives every fitted race with a DefaultParent (`DEFAULT_PARENT_RACES`: githyanki,
  dragonborn, half-orcs, and the tieflings, elves and half-elves) a zero `ParentRace` entry. A parent's non-zero
  redirect for a fitted race becomes zero, not dropped.
- A unit test of the race map proved the entry was appended but not that the game would read it. Check a new
  kind of race-map change against vanilla's pattern, not only our own rule.
- Evidence: `projects/dorothy/review/halforc-plan.md` §18, `docs/validation.md` "Derethee half-orc female,
  1.1.0.18"; the user's screenshot, 2026-11-24
- Status: folded into the skill's references/other-bodies.md §8; docs/windows-workflow.md ("Race map in the generated root template"); the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Builder · One item can have cloth on some bodies and not on others
The builder decides cloth per body, from what that body's GLB holds. A body whose mesh has no Cloth part gets a
visual with one object, no ClothProxyMapping and no collider. Derethee's clothes ship cloth shoulder tails on five
bodies and skinned ones on the female half-orc, all in one item and one texture set. The builder refuses two cases
only (`bg3outfits/assets.py`): every mesh of a body is cloth, or `art/cloth_collider.json` has spheres for a body
whose mesh has no cloth. So leave that body out of the collider file. The export chooses per body
(`tools/export_dorothy.py`, `CLOTH`).
- Evidence: `projects/dorothy/review/halforc-plan.md` §17 (build 1.1.0.18)
- Status: folded into the skill's references/other-bodies.md §7; the skill's SKILL.md ("Limits of this pipeline") (2026-11-24)

### 2026-11-23 · Cloth · Check each new body's vanilla collider set for arm spheres
The half-orc female's vanilla set (`HRC_F_NKD_Body_ClothCollider`, in SharedDev, not Shared) is the first with arm
spheres. It has 117 mm at each shoulder, linked into one capsule across the back, and a 265 mm chest sphere. The
other five bodies' sets cover the torso and legs only. A body's vanilla set acts on a mod's cloth (1.0.0.11, the
thigh tails' upside-down L). In the preview, 138 of the 140 free shoulder-tail vertices start inside her set, and it
throws a tail out and crumples it: off the skin at the median, 27.1 mm against 6.9 with Dorothy's arm colliders
alone. So on her the shoulder tails can't be cloth.
- At stage A, list each sphere of the new body's set by bone, and measure every cloth part's clearance to it at rest.
  A free vertex that starts inside a vanilla sphere is the warning.
- The preview joins the body's set and the mod's set into one list, so equal sphere names clash. Her `Shoulder_L/R`
  matched Dorothy's, and the preview now prefixes the vanilla names.
- Evidence: `projects/dorothy/review/halforc-plan.md` §16, `review/halforc/stageE-shoulder-tails.png`
- Status: folded into the skill's references/other-bodies.md §1 and §7; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Cloth · A skinned ribbon on the shoulder: lay it along the skin, don't hang it
When cloth can't ship, a tail can ship skinned in the shape cloth would hang it, as the thigh tails do. That works on
the thigh, where the skin under the tail barely changes. On the shoulder it doesn't. The skin over the top of the
shoulder stretches about 20% between the rest pose and the idle, and compresses again as the arm comes forward. A
tail settled hanging in the idle followed that skin into folds at its ends in the rest pose and with the arms forward,
at every bending stiffness tried (0.5, 5, 20). The carried shape, which lies along the skin, followed it smoothly.
Blender's cloth quirks found on the way:
- Cloth takes its spring lengths from its first frame, after the Armature modifier. Settle a posed shape by starting
  at rest and animating into the pose (`bake_dorothy_thigh_tails.py anim_idle=`). Starting in the pose keeps the
  skin's stretch.
- `rest_shape_key` doesn't help: Blender deforms the key through the Armature modifier too.
- To carry a posed shape back to rest, invert each vertex's blended bone matrix. The pinned vertices come back exactly.
  Its weights then change with its place, so repeat the bake and the re-skin until the re-skin moves the shape about
  1 mm (three rounds).
- Blender's default bending (0.5) is softer than a satin ribbon. At 20 the ends fold least.
- Evidence: `projects/dorothy/review/halforc-plan.md` §16, `review/halforc/stageE-shoulder-closeups.png`
- Status: folded into the skill's references/other-bodies.md §7; the skill's references/blender-recipes.md ("Settling cloth in a posed shape"); the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Skinning · Read the vest under each shoulder knot; the shared centre sinks the knot when shoulders move
The shoulder bows' knots took the vest's weights under the centre of both knots together, at the back of the neck
(Chest_M and Neck_M only). Wherever the shoulder moves under the knot, the knot and loops sink into it. It happened
on the gnome (up to 30 mm in her walk; the halfling and the dwarf took her rule with her other settings) and now on
the half-orc female: in her sprint, 628 bow vertices went up to 20.7 mm in. Reading the vest under each knot's own centre (Scapula 0.47, Chest 0.42, Neck 0.10 on her)
left 7 tail vertices, 4.0 mm, and no knot or loop, and her test poses didn't change. Measured the same way, Body Type
2's shipped knots sink 19.6 mm in its own run (1.4 s); it passed in game, so it stays.
- For a new body, start with the knot per side (`KNOT_PER_SIDE`, `--knot-per-side`) and measure the shared centre
  only if per side fails. Body Type 1's shared centre is the old default, not a finding.
- Compare a new body's loops with a fitted body's own loops, sampled the same way (every 0.1 s). The test poses alone
  showed nothing here: the knot sinks only when the arms swing.
- Evidence: `projects/dorothy/review/halforc-plan.md` §15, `review/halforc/stageD-changes.png`
- Status: folded into the skill's references/skinning.md ("Sort every piece into one kind"); the skill's references/other-bodies.md §6; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Skinning · Fewer knee smoothing passes for a deeper knee bend; 0 folds the walk
The stockings' knee band is smoothed so the stocking doesn't fold behind the knee. Each pass also pulls it off the
skin that folds into view when the knee bends. Body Type 3 (run knee 95°) passed in game at 4 passes. The half-orc
female's sprint bends 135°, and at 4 passes her bare skin behind the knees reached 1.7 times Body Type 3's worst
frame. At 1 pass it matched Body Type 3's (sprint 5,579 against 5,482 mm²), with 3-12% more folds inside the crease.
At 0 passes the walk test pose folded (21 pairs), the v1 lesson.
- Tune the pass count per body against a body that passed in game. Measure the bare skin behind both knees in every
  loop frame. Stop at the fewest passes that keep the walk and leg-back test poses free of stocking folds.
- Evidence: `projects/dorothy/review/halforc-plan.md` §15 (the passes table)
- Status: folded into the skill's references/other-bodies.md §6 (2026-11-24)

### 2026-11-23 · Fitting · Carry a rolled edge's facing on its shell; don't untangle it
A refit moves each vertex by the body's field, so a facing tucked 2-3 mm behind its shell can drift through it where
the body changes fast. On the half-orc female the corset's neckline facing crossed the cup shell at the outer cups'
top (8 pairs). `--untangle=DOR_Corset` cleared it by averaging, but it moved 63 vertices by up to 4.9 mm and sank the
cup's top edge to 2.6 mm over the skin (5 mm elsewhere): it squashes the roll. `--layers=DOR_Corset:7+8` (facings
and cords carried on the rest of the piece, as the vest's facings already were) cleared it with 192 facing vertices
moved 0.15 mm on median, 0.94 at most, and nothing else changed.
- Give `--layers` every region that lies on its piece: facings, plackets, cords. Keep `--untangle` for folds the map
  makes in a single layer.
- Evidence: `projects/dorothy/review/halforc-plan.md` §14
- Status: folded into the skill's references/other-bodies.md ("The principles"); the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Fitting · On a near twin of a fitted body, carry from the twin; a rule rebuild can misfire
The corset's rules (`create_dorothy_corset.py`) hold the cups' lower seam in the fold under each breast. The
half-orc female's fold is filled in by up to 19.5 mm, so the rebuild stretched the rows under her inner cups to
2.2x Body Type 3's and the cups' outer sides to 1.6x: the embroidery visibly lengthens. Carried from Body Type 3,
whose mesh her body reshapes, the corset keeps every edge within 1.12x of Body Type 3's, and the cups' standoff (5.0 / 6.0 / 12.5 mm
at p5 / median / p95; Body Type 3: 4.9 / 5.6 / 12.5).
- When a new body is another fitted body reshaped, carry from that body and judge the carry first. Rebuild by the
  rules only where the carry fails, and check the rebuild's texture stretch against Body Type 1 before using it.
- Evidence: `projects/dorothy/review/halforc-plan.md` §14, `review/halforc/stageC2-rebuild.png` (busk close-up)
- Status: folded into the skill's references/other-bodies.md ("The principles"); the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Fitting · A reshaped body carries almost exactly, but seat the rigid parts anyway
When a body is another's mesh reshaped (same skeleton, same vertex count), the map carry keeps nearly every layer's gap:
on the half-orc female, carried from Body Type 3, no piece came closer to the one under it by more than 0.2 mm,
except the buttons. They sank 0.12 mm into the shorts (12 crossing pairs): a rigid part moves by its
vertices' average, the shell under it by the body's field, and the two drift apart by a fraction of a millimetre.
`seat_rigid_parts.py` then `keep_layer_clear.py --rigid` cleared it (0.17 mm gap; Body Type 3: 0.25).
- After every carry, seat each rigid part on its piece and check its gap, even when the bodies are near twins.
- Re-check the trim's size after the carry: her back belt loop came out 1.4 mm narrower (7.7 against 9.1 mm).
- Evidence: `projects/dorothy/review/halforc-plan.md` §13, `review/halforc/stageC1-measures.json`
- Status: folded into the skill's references/other-bodies.md ("The principles", §3 "Hardware") (2026-11-24)

### 2026-11-23 · Cloth · The half-orc female's vanilla collider has shoulder spheres
`HRC_F_NKD_Body_ClothCollider` (`4510b02c-e7b6-7be0-b2f3-f8552a7d7f9e`, SharedDev's half-orc female bank) has a
sphere of radius 0.117 m on each `Shoulder` bone. No body fitted so far has arm spheres in its vanilla set; Body
Type 2's has none, and our fitted shoulder spheres for it are 74.7 mm with the pad. A body's vanilla set acts on our
cloth as well as our own colliders (1.0.0.11, the thigh tails), so on her the shoulder tails meet a sphere that
reaches about 40 mm past her deltoid [derived]. Her torso spheres are also larger (chest 0.265, spine 2 0.220, hip
0.200), and her thigh is one capsule from hip to knee.
- Before planning cloth for a new body, list her vanilla collider's spheres by bone, not only their sizes.
- Evidence: `projects/dorothy/review/halforc-plan.md` §11, `review/halforc/stageA-colliders.png`
- Status: folded into the skill's references/other-bodies.md §7; docs/outfit-art-workflow.md ("Dwarf and half-orc females") (2026-11-24)

### 2026-11-23 · Bodies · Check the items a body keeps unfitted against her own loops
A body whose feet match a fitted body's can keep that body's boots through `DefaultParent`, but her animations
are her own. The half-orc female's feet are Body Type 3's within 0.9 mm, yet her sprint flexes the ankle up 51°
(Body Type 3's: 16°). In it, Body Type 3's red boots fold up to 9.8 mm into the stocking in 10 of 37 frames, and the
lace-up's lacing crumples (1,330 crossing pairs; Body Type 3's own sprint: 172). Her walk and run are clean. Run
the unfitted item's pose check on her body with her walk, run and sprint before deciding it needs no mesh of her
own.
- Evidence: `projects/dorothy/review/halforc-plan.md` §11, "Body Type 3's boots on her body"
- Status: folded into the skill's references/other-bodies.md §1 (2026-11-24)

### 2026-11-23 · Game data · Female half-orcs are Body Type 3's skeleton with a muscular body
The half-orc female has her own equipment race (`eb81b1de-985e-4e3a-8573-5717dc1fa15c`, SharedDev
`EquipmentRacesDev.lsx`, `DefaultParent` Human Strong Female), her own body (`HRC_F_NKD_Body_A`, SharedDev
`_Models/HalfOrcs/_Female`) and her own skeleton file (`HRC_F_Base`). But the skeleton is Body Type 3's: the same
80 bones at the same rest positions, every bone within 0.04°; only `HeadEnd_M_endBone` sits 8 mm lower. Her body
is Body Type 3's mesh reshaped: `tools/body_map.py HUM_FS HRC_F` pairs 99.6% of vertices with no triangle turned.
Against Body Type 3's surface she stands out on the abs and obliques (up to 19.5 mm), the upper back, deltoids
and upper chest (up to 18 mm) and the thighs above the knee (up to 8 mm). Her feet match within 0.9 mm, and her
masked knees and shins within 4 mm. Her weights match Body Type 3's except in the upper-chest and shoulder band
(up to 0.21 of a vertex's weight on other bones).
- Her clipping in Body Type 3's fit is shape, not posture. Her own animations do hunch: in the still idle her head
  is 70 mm in front of her pelvis where Body Type 3's is 71 mm behind it, and her shoulders roll about 50 mm
  forward. The clothes ride the same bones, though. With her idle and walk on Body Type 3's body, the outfit's
  clipped vertices barely change, except the skinned shoulder tails in her walk, which are cloth in game. On her
  body at rest, 3,345 outfit vertices are more than 1.5 mm inside the visible skin, up to 15 mm deep (on Body
  Type 2: none).
- Larian gives her her own visual in 82 camp templates. `ARM_Camp_Body` lists none, so she wears our `HUM_FS`
  fit through `DefaultParent`. The builder appends a fitted race that the parent doesn't list (`race_entries`),
  and `vanilla_body` finds her body, so a fit needs only a `RACES` entry on the builder side.
- A user's guess to keep in mind: half-orcs look hunched in game, and that is their animations, not their bind
  pose.
- Evidence: `projects/dorothy/review/halforc/look.png` (2026-11-23); measured from `reference/game/halforc-look/`,
  `reference/game/bodies/HRC_F/`, `reference/game/anims/HRC_F_Rig_DFLT_*`; pose checks with
  `tools/check_dorothy_outfit_poses.py body=HUM_FS` on a workbench copy with her body
- Status: folded into docs/outfit-art-workflow.md ("Bodies fitted so far" and "Dwarf and half-orc females") (2026-11-24)

### 2026-11-23 · Tooling · Check a built race map with the builder's own reader
At stage F each new body's race map is checked against the vanilla parent's: our visual at each fitted race,
the parent's visuals everywhere else, its `ParentRace` entries kept. A regex over `reference/game/RootTemplates.lsx`
gave false differences twice on the female dwarf's build: the first match of a parent's UUID was another
template that names it, and `ARM_Camp_Body` lists two visuals for most races, so reading one `Object` per map
entry made every race look changed. `bg3outfits.reference.race_map(<parent uuid>)` reads the parent as the
builder does (`visuals` as race -> visuals, `parent_race`), and an XML parse of our template reading every
`Object` under each race key then differs only at the fitted races.
- A fitted race lists our one visual even where the parent gave it two (`keep_parent` off), as on every body.
- Evidence: `projects/dorothy/review/dwarf-plan.md` §17, "Race map"
- Status: folded into the skill's references/other-bodies.md §8; docs/windows-workflow.md ("Race map in the generated root template") (2026-11-24)

### 2026-11-23 · Cloth · How far the deltoid stands out of the shoulder sphere predicts the raised-arm dip
The arm colliders are fitted as tapered capsules, and the rule (`fit_dorothy_colliders.py bulge_mm=8`) grows a
shoulder sphere until the deltoid stands no more than 8 mm out of it. Across five bodies, that stand-out predicted
the cloth preview's raised arms before running it. Under 8 mm (Body Type 1 5.5, gnome 4.2, halfling 6.6), the
shoulder tails dip at most 3.0 mm, in 4 vertices or fewer, as fitted. Over it (Body Type 3 11.6, female dwarf
11.6-11.9), they go 3.8-4.7 mm in, about 25 vertices, with the arm raised to the side and, on the dwarf, forward and at
rest too. Grown by the rule, both clear to at most one vertex at 1.4 mm. So run the fit with the rule on every new
body and read the grown amount: none means the as-fitted set is enough; a few mm means the body's arm is bulkier
than its capsule, and the cloth needs the grown set.
- The cost of growing is the tails' rest distance off the arm: the dwarf's median in idle goes from 5.0 to 8.3 mm.
  Body Type 3 shipped grown and passed in game.
- Evidence: `projects/dorothy/review/dwarf-plan.md` §16 (shoulder-tail table); halfling plan §14; Body Type 3
  plan stage E; `review/dwarf/stageE-shoulder-tails.png`
- Status: folded into the skill's references/other-bodies.md §7 (2026-11-24)

### 2026-11-23 · Skinning · Put a buckle on one weight set; leave studs on the panel's weights
The belt buckle follows the shorts and took their weights vertex by vertex. On the female dwarf her waist folds
far enough that the buckle's frame and bar crossed each other in every loop (walk 13 pairs, run 15, sprint 30;
twist-36 21), and in the sprint it showed: the buckle flattened into a parallelogram. Giving every buckle vertex
the shorts' weights under its centre (`ONE_WEIGHT` in `tools/skin_dorothy_outfit.py`, the skill's stiff-part rule)
took all of them to 0, and it stays square. The same rule per stud (`--one-weight-each`) made things worse: a stud
riveted to a panel that bends under it can't bend along, so the studs crossed the vest in every walk and run frame
(up to 37 and 59 pairs, against 2) and in the bends. One weight set suits a part with its own pieces that can meet
(frame and bar) or one that spans a fold. Small parts on a bending surface keep the surface's weights.
- Two other levers moved the problem instead of fixing it. A wider lace drape (30–40 mm) moved the lace off the
  belt and into her body. More vest smoothing (16–32 passes) moved the corner's fold, and at 32 the vest met her
  body in walk.
- The released bodies keep their weights: the rule is on for the dwarf only (all four re-skin to 0.000000).
- Evidence: `projects/dorothy/review/dwarf-plan.md` §15 (trial tables); `review/dwarf/stageD-changes.png`
- Status: folded into the skill's references/skinning.md ("Sort every piece into one kind"); the skill's references/other-bodies.md §6; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Review · In a loop that leans, turn the close-up camera with the spine
The pose renders aim a fixed world direction at a point carried with the garment. That works for walk and run.
The female dwarf's sprint pitches her torso far forward, so a front view of her buckle looked down onto her chest
and a view of the vest's corner ended up behind her fist. `tools/render_dorothy_poses.py turn=<bone>` turns the
view with a bone from rest to the pose (Spine1_M here), and the same shots then match the halfling's. Check a
sprint close-up for this before reading a fold off it.
- Evidence: `projects/dorothy/review/dwarf-plan.md` §15 ("Renders"); `review/dwarf/stageD-gait.png`
- Status: folded into the skill's references/skinning.md ("Test in poses") (2026-11-24)

### 2026-11-23 · Refit · A rigid part a ribbon wraps: seat it on what it sits on, and let the ribbon's end ride along
The refit moves a rigid part by its vertices' average motion and a ribbon by the body's field, separately. Where
a ribbon wraps a part, the two can drift apart. On the female dwarf the garter clip plates sank 1.3 mm into the
stocking's welt (24 crossing pairs), and the strap folded over each plate's top bar crossed the plate (32).
Pushing the plates out of the welt (`keep_layer_clear.py --rigid`) drove them into the strap (75). What worked:
set Body Type 1's part on the piece under it at the same point of the same triangle, turned with that surface;
lift it only until no face crosses; then move the ribbon's vertices near the part on Body Type 1 with it, fading
out over a few centimetres. All crossings went to 0, and the plates sit 0.29–0.39 mm over the stocking (Body
Type 1: 0.35).
- Signed distances lie near a surface's edge: the clip's top bar stands above the welt, and its nearest face is
  the welt's rim, so it read as several mm under the stocking. Lift by real face crossings instead.
- Dead ends: seating on the strap alone, or on the stocking without the strap riding along; one anchor taken from
  a signed gap at the welt edge (came out lopsided); a best-fit rotation of the part (7 mm residual).
- The same for studs on a vest (her C2): pushing each stud out by its vertices' mean push left 4 crossing pairs,
  because a stud sat tilted to the refitted vest. Seating them in the vest's frame first cleared all 50; the
  mean push then topped the closest gap up from 0.02 to 0.14 mm.
- Evidence: `projects/dorothy/review/dwarf-plan.md` §13 ("The garter clips"), §14 ("The studs"); `tools/seat_rigid_parts.py`
- Status: folded into the skill's references/other-bodies.md §3 ("Hardware"); the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Refit · Belt loops keep their own width on a wider waist
The refit carries belt loops on the belt and the shorts, so on a wider waist they widen with it: on the female
dwarf (waist 281 mm across, Body Type 1 208) they came out 12.0–15.5 mm across against Body Type 1's 9.2–12.1.
A loop is a strip sewn at its own width, like a button is a fixed size, so set it back about its centre along
the waist and leave its height and gap as carried. Loop area went to ×0.96–0.97 of Body Type 1's, with no
crossings. The belt itself still grows with her girth (×1.30–1.34), as a belt should.
- Evidence: `projects/dorothy/review/dwarf-plan.md` §13 ("The belt loops"); `--loop-widths` in
  `tools/layout_dorothy_fly.py`
- Status: folded into the skill's references/other-bodies.md §3; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Builder · Check which races a parent lists, not only which bodies it fits
An item's race map is its parent's, with only the fitted bodies swapped. A race the parent doesn't list falls back
through `DefaultParent` and wears the fit; a race it lists keeps the parent's visual. The camp parents list no
tiefling, elf or half-elf, so a HUM_F camp item reaches all of them. The underwear parent lists the four tiefling
races with their own underwear, so the Aerobics bands vanished on tieflings in game. The builder now gives the races
with no body of their own (`SAME_BODY`) the fitted human visual wherever the parent lists them. With a new parent,
print its race map with the races' names before planning which bodies the item reaches.
- Evidence: `docs/validation.md`, "Aerobics Instructor Outfit Toolkit identity" (1.0.0.20–1.0.0.21);
  `docs/windows-workflow.md`, "Race map in the generated root template"
- Status: folded into docs/windows-workflow.md ("Race map in the generated root template"); the skill's SKILL.md (stage 1); the skill's references/release.md §2; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Skinning · Where the leg's weights turn steeply under a boot's lacing, average the upper's weights
A boot upper above its foot blend copies the nearest visible leg skin. On the female dwarf that skin's Knee
share climbs from 0.48 at her seam ring to 0.96 within 17 mm, and her lacing (squeezed ×0.59) sits in that
band. Every ankle flex of 25° or more folded the lacing at that line: 1,748 crossing pairs at a 25° bend,
10,902 over 54 poses (the gnome's worst run frame had 236). Averaging the upper's copied weights over 10 mm in
that band, and the laces' over 8 mm, cut the total to 3,961, most of them in one 49° sprint frame. The red
boot, with no lacing, folded the same way at the instep: 913 → 265 at 14 mm. Her leg comes through in no new
frame: in the sprint's first frame the lace-up's intrusion got shallower (8.9 → 3.8 mm) and the red boot's
stayed at 10 mm. Before tuning against an animation's extreme frame, check Larian's own boots in it: in her
sprint's first frame they sink 13–30 mm into her leg, so that frame isn't ours to fix.
- How to find it: locate the crossing faces' rest heights and Knee share in the worst frame (it showed one band,
  104–126 mm, Knee 0.48–0.96); a steep step in the copied weights there is the cause.
- Dead ends: wider averaging (12–16 mm) moves crossings into every other frame; averaging only the upper (8 mm)
  leaves 1,006 at sprint 0.5 s.
- Evidence: `projects/dorothy/review/dwarf-plan.md` §12 (stage B results); `review/dwarf/stageB-boots-frames.png`;
  `--upper-smooth` in `tools/skin_dorothy_boots.py` and `tools/skin_dorothy_red_boots.py`
- Status: folded into the skill's references/skinning.md ("Closed footwear"); the skill's references/other-bodies.md §6; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Fitting · A boot is stiff: give its shaft one smooth height map, and scale only the sole
The female dwarf's foot is ×1.11 as tall as Body Type 1's and her shin ×0.62 as long, and three things went
wrong refitting the boots to her.
- **The handover band.** Where the foot fit and the leg's field disagree in height, the smoothstep between
  them squeezes or folds the boot, and the lacing shows it first: 1,238 lace pairs crossing at Body Type
  1's heights. `refit_to_body.py` now prints the band's height gap and warns when an edge turns over. Hand
  over where the two agree: on her, at the foot's top (`--foot-blend=0.06,0.11`).
- **Following her body.** Her body maps 0.10–0.12 m into 6 mm (×0.3) at the ankle. Her own map crushed the
  lacing (728 pairs), and so did the field off the body (268), because the lacing bridges the ankle's
  crease 20–30 mm out. `--shaft-heights=leg:0.05` gives the footwear one height map, her body's own
  smoothed over 50 mm, so the shaft squeezes evenly. Lace pairs: 32, 22 and 10 smoothed over 20, 30 and
  50 mm.
- **Scaling every height.** ×0.72 everywhere sank the instep 29 mm into her foot. The push out spread the
  lacing from 23 mm to 58, and the piece-scaled eyelets grew ×1.11. `--foot-height=k:sole` scales only the
  sole and heel; the upper comes down with them, fading over 5 cm, so it stretches and never folds. The
  eyelets then come out ×0.95.

Dead ends: wider bands (0.09–0.24 m: more crossings, eyelets ×1.15); scaling under the rim only and blending
above it (the upper turned over in 10–133 edges).
- Evidence: `projects/dorothy/review/dwarf-plan.md` §12; `review/dwarf/stageB-boots-choice-lace.png`, `-red.png`
- Status: folded into the skill's references/other-bodies.md §3 (2026-11-24)

### 2026-11-23 · Fitting · Score a body map along the bones, not only on the surface
The female dwarf's mesh pairs best with the gnome's (GNO_F → DWR_F 94.2% anchored, 0 turned), not with
the bodies nearest her size (HUM_F 88.7%, HUM_FS 84.5%). Chaining Body Type 1's gnome map with the
gnome-to-dwarf map fitted her surface better (99.25% of faces within 1.3 mm, against 98.55%). But it turned
4 triangles on the breasts and moved shin vertices along the bone nearly twice as far (a median 3.7% of the
shin's length, against 2.1%). No UV pins the legs, so the surface scores can't see that. Before choosing
a map, also measure each vertex's place along and around its bone, and check the turned triangles' places.
Score the surface fit off the feet when boots take the foot rule: the direct map's worst faces (6.7 mm)
were all on the feet; off them, 99% lay within 1.31 mm.
- Evidence: `projects/dorothy/review/dwarf-plan.md` §5
- Status: folded into the skill's references/other-bodies.md §2 (2026-11-24)

### 2026-11-23 · Release · Reread every tooltip against the final defaults
Descriptions are written when a project is made, from the plan, and the look changes after that. The Aerobics
leotard's tooltip still said "glossy hot-pink ... purple belt", from the turnaround sheet, seven builds after the
default became pale Heartwarder pink (1.0.0.10), the cloth matte jersey (1.0.0.7) and the belt white (1.0.0.12).
The bundle's text left out the third item, and the bag called all its contents camp clothing after an
Underwear-slot item joined them. At the text stage, check each description against the item as it ships: the
default dye's colour, the material as the last in-game fix left it, each piece's colour, the item's slot, and the
list of items in the bundle and the bag. Change the text under the existing handles.
- Evidence: plan §23 (`projects/aerobics/review/stage1-plan.md`); build 1.0.0.18
- Status: folded into the skill's references/release.md §2; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Tooling · Validate image-generator dimensions and faint alpha
The built-in generator returned 1254 × 1254 RGBA images despite a 1024 × 1024 request [measured].
A first leotard also had corner alpha 14 and 5; a targeted background-only edit cleared the corners.
Check actual pixels rather than trusting the prompt, clear alpha below 16 as the icon builder does,
and resize on premultiplied alpha for the requested delivery size.
- Evidence: [Aerobics icon brief](../projects/aerobics/icon-brief.md); `bg3outfits/icons.py`; icon delivery measurements in `projects/aerobics/review/icon-validation.md`
- Status: folded into the skill's references/release.md §1; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Release · Icon references for a set whose pieces sit apart on the body
An icon reference renders the item alone in the place it's worn. That works for one garment or a pair of shoes,
but a headband and two wristbands sit 1.2 m apart: the render is mostly empty space and reads as dots at 64 px.
Arrange such a set as it would be shown for sale. Copy the rest-pose meshes, move and turn each piece whole (never
reshape it), and view from higher. For the Aerobics bands: the headband levelled (its forehead line rises 12°) and
the wristbands upright in front. When an item set is all one colour (the Aerobics items are all pale pink and
white), the icons must differ by silhouette, and the container icon by colour: the brief puts the bag in pink's
complement. `tools/render_aerobics_icon_refs.py` is the second copy of Derethee's renderer: move it into a
library before a third.
- Evidence: `projects/aerobics/icon-brief.md`, `projects/aerobics-sweatbands/review/icon-reference.png`; plan §22
- Status: folded into the skill's references/release.md §1 (2026-11-24); follow-up: the icon-reference renderer into a library before a third copy

### 2026-11-23 · Items · An Underwear-slot accessory should draw only itself
Putting an accessory in the Underwear slot takes the character's underwear off. To keep the body covered I listed
the vanilla underwear's visual after the bands (`keep_parent_visuals`). In game it showed the vanilla underwear
with the bands, and a line on the leg (likely the vanilla shorts' edge). The user wants the accessory alone: wearing
only the bands leaves the character bare, and camp clothes go over them. Don't keep the parent's visuals on an
Underwear-slot accessory unless the user asks. The builder option stays, off by default. Confirmed in game
on 1.0.0.16: "The line is gone and the bands look good".
- Evidence: plan §21 (`projects/aerobics/review/stage1-plan.md`), `projects/aerobics-sweatbands/outfit.json`,
  `docs/validation.md` (Aerobics, 1.0.0.14–1.0.0.16)
- Status: folded into the skill's SKILL.md (stage 1, Slot); docs/windows-workflow.md ("Create a project"); the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Textures · A CC0 terry scan exists; wrap a scan round a ring by fading into its copy
Poly Haven has `terry_cloth` (CC0, a 367 mm tile, loops 0.7–1.4 mm), the sweatband and towel material that
Poliigon has but can't be used. Earlier searches for fuzzy cloth missed it. At about 3,300 texels/m its loop
clusters (1–10 mm) resolve, and its AO follows its height (r 0.79), so it can darken the BM between the loops.
A scan's tile rarely divides a ring's circumference, so the seam shows a cut. Over the last 20 mm before the
seam, fade the sample into the one a whole ring round (u − circumference), and do the same round the
cross-section. Divide by √((1−s)² + s²) so the fade keeps the scan's contrast. The seam then matches exactly
and nothing shows. Fit it to any tiling scan on a closed band, cuff or sleeve.
- Evidence: `tools/texture_aerobics_sweatbands.py` (`terry_sample`), `projects/aerobics-sweatbands/review/stage6-surface-compare.png`; plan §20
- Status: folded into the skill's references/texturing.md ("Sources" and §2) (2026-11-24)

### 2026-11-23 · Materials · The same knit maps read as rubber on an even, smooth band
The Aerobics wristbands and headband wear the leg warmers' maps almost exactly: same roughness (0.765), same rib
depth (0.42 mm) and same NM tilt (11°). In game the warmers read as knit and the bands "like rubber". The maps
don't differ; the surface under them does. The warmers have six irregular rolls 8–12 mm deep, and the bands are
an even 5 mm slab with round edges, which is a silicone band's shape. A rib that lives only in the NM, 0.4 mm deep
on 5 mm wales, likely fades in the coarse mips at play distance, leaving the shape and its even sheen. That is
my reading, still unconfirmed: the user chose a different material instead of the shape fix. When a knit item
is small, or smooth and even in shape, put the knit's large structure (ribs, ridges) in the mesh's outline, and
keep the stitches in the NM. Outcome: a matte terry scan on the same shape (roughness 0.85, 14° tilt; 1.0.0.15)
read "better. Still kind of rubber-like but probably 'good enough'". The material helped, and the shape likely
explains what is left.
- Evidence: plan §19 (`projects/aerobics/review/stage1-plan.md`), `projects/aerobics-sweatbands/review/stage6-texture-report.json`,
  `projects/aerobics/review/stage6-footwear-texture-report.json`
- Status: folded into the skill's references/texturing.md §2; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Texturing · A rib knit round a ring needs an even wale count; the rib is a library function now
A 1x1 rib repeats every two wales, so a knit that goes all the way round a ring (a wristband, headband, cuff or
sock top) closes on its seam only with an even number of wales: round(circumference / wale / 2) × 2. An odd
count puts two ribs, or two valleys, side by side at the seam. Rows round a cross-section need a whole number
too. The Aerobics wristbands' 37 wales (5.22 mm) became 38 (5.08 mm). The rib itself moved from the leg warmers'
script into `texlib.rib_knit(w, r, wale_mm, row_mm, rib_share)`, which returns height and stitch shade. The
warmers' maps rebuilt through it came out byte-identical. A knit reused on a second item now starts from the same
numbers. Soft folds on close-fitting knit stay in the NM: 1 mm deep and 2–3 mm wide reads faintly in a render,
which is what a worn band looks like.
- Evidence: `tools/texture_aerobics_sweatbands.py`, `tools/texture_aerobics_footwear.py`,
  `projects/aerobics-sweatbands/review/stage6-texture-report.json`; plan §17
- Status: folded into the skill's references/texturing.md §2 (2026-11-24)

### 2026-11-23 · Tooling · Atlas drawing and the review checker are library functions now
Stage 5's atlas drawing had been copied into two UV scripts, and the review checker material into two review
renderers. The sweatbands needed both a third time, so they moved: `scripts/uvdraw.py` (`draw(layout, out,
colours)`, plain Python with PIL) and `uvlib.checker_material(name, cells)`. The Aerobics leotard and footwear
atlases draw pixel-identical through `uvdraw`, and the Aerobics checker renders as before. Dorothy's renderer
still has its own copy. A new outfit's UV script needs only its group colours.
- Evidence: `tools/uv_aerobics_sweatbands.py`, `tools/render_aerobics_sweatbands_review.py --checker 64`; plan §16
- Status: folded into the skill's references/uv-layout.md (Libraries); the skill's SKILL.md (library table) (2026-11-24)

### 2026-11-23 · Skinning · Weight a band round a limb by rays from the limb's axis; test the wrist in its own poses
A band round a limb (wristband, armband, cuff) is "on the skin", but copying the nearest skin to each vertex gives
the inner and outer faces of one cross-section different weights, so its thickness shears in bends. Cast the ray the
band was built on, from the limb's axis out through the vertex, and copy the skin's weights where it lands: every
vertex of a column shares one weight function, and the band moves as one ring that hugs the skin. Limit the bones
to the limb's own (the wristband's hand edge touches the thumb's skin). Mirror the other side by vertex. The
Aerobics wristbands came out clean in all 190 poses, including flexion to 80°. `skinlib.wrist_poses` holds the
wrist, forearm-twist and elbow moves, with axes taken from the bones (`hand_frame`), so they mirror between sides.
What the game does is smaller: HUM_F's walk, run, sprint and idle loops flex the wrist −28° to +10°, deviate it −22°
to +9°, twist it 10° at most (`Elbow_Twist` ±3°) and bend the elbow to 109° in the sprint. Headwear is rigid:
Larian's HUM_F circlet and headband are `Head_M` only, one influence on every vertex. The forehead under a band's
front edge carries the brow bones (up to 0.93), so brows move under it in expressions.
- Evidence: `tools/skin_aerobics_sweatbands.py`, `tools/check_aerobics_sweatbands_poses.py`,
  `projects/aerobics-sweatbands/review/stage4-skin.json` and `stage4-poses.png`; plan §15
- Status: folded into the skill's references/skinning.md ("Sort every piece into one kind") (2026-11-24)

### 2026-11-23 · Modelling · Fit headwear to every head that wears it, judged by the outer face
A band rigid to `Head_M` is worn by every head of the races its fit reaches: for HUM_F, 31 female heads (human,
elf, half-elf, tiefling), all on the same `Head_M`. Their skulls are identical from the temples back and differ by a
few mm over the brow and forehead; ears differ most (elf ears rise 25 mm higher). Larian's own HUM_F circlet and
headband sink into every one of them, so a band's inner face may sit inside the skull. What must not happen is
skin coming out through the outer face. Fit the inner face a little off the median head, push it out only where the
largest head would come near the outer face, and accept a few mm of gap on the smallest. Sample each head by ray
casts against its surface: the largest vertex in a small window is noisy where vertices are sparse (the forehead),
and smoothing a noisy floor bridges into gaps of 4–8 mm. Smooth with the floor re-applied each pass, or the
smoothing pulls the band into bulges (the first test band came within 0.08 mm of the head it was fitted to).
- Evidence: `tools/measure_aerobics_heads.py`, `tools/create_aerobics_sweatbands.py`,
  `projects/aerobics-sweatbands/review/heads-check*.json` and `stage3-bands.json`; plan §14
- Status: folded into the skill's references/modelling.md ("Building blocks") (2026-11-24)

### 2026-11-23 · Builder · Camp accessories go in the Underwear slot; its parent is in SharedDev
For an accessory worn with camp clothes (a headband, wristbands, jewellery), use the Underwear slot: qmdrss and
Sugewa ship camp accessories there. The `underwear` preset inherits `ARM_Underwear` (stats `_Underwear`: Slot
Underwear, Weight 0.1) and the root template `Underwear_Humans_A` (d40b567d), whose visuals use the visual slot
`Underwear`. That template is in SharedDev, not Shared, and its chain ends in Shared's `BASE_ARMOR`, so the race map
reads both extracts (`reference/game/RootTemplates.lsx` + `RootTemplatesDev.lsx`); the other nine presets resolve
exactly as before. Wearing the item takes the slot from the character's underwear, so `"keep_parent_visuals": true`
lists the vanilla underwear visual after the item's own on each fitted race. Vanilla often gives one race several
visuals (3,151 entries). The vanilla HUM_F underwear visual masks `Private_Parts`, `ModestyLeaf`, `Nipple Covers`.
- Evidence: `bg3outfits/model.py` (PRESETS, OPTIONAL), `bg3outfits/reference.py` (race_map),
  `projects/aerobics/review/stage1-plan.md` §13.2; tests `test_race_map_crosses_files_and_the_later_file_wins`,
  `test_keep_parent_visuals_lists_the_items_visual_then_the_parents`
- In game (1.0.0.13, crude test bands): "the bands show with the leotard on and underwear stays"
  (`docs/validation.md`, Aerobics section). Some hairstyles clip a circlet-fit headband; the user accepts that for an
  optional piece.
- Status: folded into the skill's SKILL.md (stage 1, Slot); docs/windows-workflow.md ("Create a project") (2026-11-24)

### 2026-11-23 · Dyes · Key matching parts of an outfit's items to the same channel
A dye colours each item on its own, by channel. Parts of different items meant to look alike stay alike under every
dye only if they share the channel, the default colour and the BM tone. Same colour alone isn't enough: a white
belt in `Cloth_Secondary` beside white shoes in `Leather_Primary` follows the laces under a dye, not the shoes. The
Aerobics pairs since 1.0.0.12: leotard and warmers `Cloth_Primary` (Heartwarder, tone 0.95); belt and uppers
`Leather_Primary` (white, tone 0.97); buckle frame and slider with the soles `Leather_Secondary` (off-white, tone
0.96, the leotard script reads the soles' default from the footwear's `material.json`). The user asked for it: "make
sure these components are keyed the same". Check it across the items: the same MSK colour for each channel and
equal defaults wherever two items share one.
- Evidence: `tools/texture_aerobics_leotard.py` (BELT, HARDWARE); `projects/aerobics/review/stage1-plan.md` §12.11;
  in game on 1.0.0.12, undyed and with one dye on both items: "everything looks great" (`docs/validation.md`)
- Status: folded into the skill's references/texturing.md ("Before you start") (2026-11-24)

### 2026-11-23 · Workflow · Strip metadata from every image, without asking
The user made it a standing rule. A scan found 148 of the repo's 301 images carrying metadata: Blender render
stamps on the older review sheets (with the `.blend` path), resolution EXIF on PIL-written textures, XMP and EXIF
on CC0 scans, and C2PA on three turnaround sheets. Old copies of the Derethee art in ignored backups held the image
generator's full prompt (`Generation`). `python outfit.py strip-metadata` (`bg3outfits/imagemeta.py`) strips at
chunk or segment level and checks the pixels; the builder strips the publish logo itself.
- Evidence: `--check projects docs` reports 0 after the pass; four blobs with metadata remain in git history.
- Status: folded into `AGENTS.md`, `release.md` §1 and `failure-modes.md` (2026-11-23)

### 2026-11-23 · Tooling · meta.lsx's first Version64 is the game's, not the mod's
Reading a built `meta.lsx` for the mod's version, the first `Version64` in the file belongs to the GustavX
dependency (it decoded to 4.8.400.x). The mod's own is under `ModuleInfo` (and `PublishVersion`). Read the value
inside that node.
- Evidence: the Aerobics 1.0.0.11 build check (`projects/aerobics/review/stage1-plan.md` §12.10)
- Status: folded into docs/windows-workflow.md ("Create a project"); the skill's references/release.md §3; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Textures · Draw a knitted tube's stitches on its mesh grid, not its UVs
A knitted tube keeps its stitch count all the way round, so its ribs run straight even where the cloth bunches.
UVs can't show that: an unwrap of rolled cloth has to stretch one way or the other. The Aerobics warmers are a
grid of 80 columns × 73 rows, so the knit reads the column index (interpolated across each face) for the wales
and the arc length down each column for the rows. The ribs stay straight through all six rolls, and the back
column (the UV seam) is the knit's own seam. A sweep or grid generator gives this for free; record its vertex
layout (`create_aerobics_legwarmers.py`: vertex `j * NR + i`, column 0 at the back) and spot-check it in the bake.
- Evidence: `tools/texture_aerobics_footwear.py` (`warmer_corners`, `knit_relief`);
  `projects/aerobics/review/stage6-knit-candidates.png`. The user picked B, the procedural worsted rib
  (2026-11-23). In game on 1.0.0.11 the user found the outfit "pretty darn good" (`docs/validation.md`).
- Status: folded into the skill's references/texturing.md §2 (2026-11-24)

### 2026-11-23 · Textures · Give procedural bumps a profile that eases out at the rim
A knit stitch drawn as a round dome, sqrt(1 − q), rises vertically at its rim: 196 height-step texels on the
warmers at 11° mean tilt. (1 − q)² over the same ellipse eases out and gave 0. A random factor per stitch must go
with each leg's own stitch, not the texel's cell, or it steps where a neighbouring row's leg reaches in. The 3
steps left on the chunky candidate were real geometry: the hem's tight under-fold, where texels 0.26 mm apart in
3D lie 0.6 mm apart along the cloth (`--debug-steps`).
- Evidence: `tools/texture_aerobics_footwear.py` (`v_stitches`; `--debug-steps`)
- Status: folded into the skill's references/texturing.md §2 (2026-11-24)

### 2026-11-23 · Review · Cycles' denoiser smudges fine relief on white at low samples
At 48 samples, the denoised render of the white sneaker leather showed grey blotches over the heel. At 512 samples
without the denoiser they were fainter: part was my 1.5% tone mottling, which reads as smudging on white (cut to
0.6%), and part was the denoiser. Review white or pale materials at 128 samples or more, and check a suspect
patch with `render_aerobics_review.py --select=<panel> --samples=512 --denoise=0` before changing the maps.
- Evidence: `projects/aerobics/review/stage6-footwear-textured.png` (128 samples)
- Status: folded into the skill's references/texturing.md §4; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Textures · A densely packed atlas can leave `clear_block` no room; search by real distance
The cut-out shader needs a see-through block (the builder wants 0.1%, a 65 px square at 2048).
`Atlas.clear_block` searches `Atlas.far()`, what lies beyond the gutter fill's reach. The fill updates in place
and wraps round the edges, so its 24 steps reach much further than 24 texels. On the Aerobics footwear's atlas
(69% fill, 8 px margins) only 1.0% of the map was beyond the fill, though 7.8% was over 24 texels from an island,
and no block of even 72 px was found. `texlib.free_block` searches by true chessboard distance (wrapping) and
found a 128 px block. The footwear script falls back to it only when `clear_block` finds none, so earlier maps
don't change.
- Evidence: `tools/texture_aerobics_footwear.py` (the clear block), `texlib.free_block`;
  `projects/aerobics/review/stage6-footwear-texture-report.json` `clear_block_px`
- Status: folded into the skill's references/texturing.md ("Pitfalls"); the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · UVs · Unflip both diagonals on mirrored pieces
`uvlib.unflip` moved a quad's corner only when its own loop triangles flipped. The mirrored twin has its vertex
order reversed and can split on the other diagonal, so a slightly concave UV quad that exports clean on the left
flipped on the right (the Aerobics footwear: 1 face). `unflip(o, nl, both_diagonals=True)` also moves the reflex
corner of any concave laid-out quad; with it the right side came out clean. The default is off, so Dorothy's
scripts give the same output.
- Evidence: plan §12.7 trials 1–2; `reference/game/workbench/build-stage5-footwear/uv-v1.json` (flipped_right 1),
  `uv-v2.json` (0)
- Status: folded into the skill's references/uv-layout.md ("Method", step 7); the skill's references/failure-modes.md (2026-11-24); follow-up: make it the default for mirrored pieces

### 2026-11-23 · UVs · Cut a wrap-around overlay where a real shoe joins it, or it packs badly
A sneaker's overlay panel (toe cap, mudguard band, heel counter as one ring) cut only at the back unrolled into a
bow tie with the toe cap in the middle, and the packer left half the 2048 atlas empty around it: 49% fill, 3,044
texels/m. Cut across the mudguard on each side, where a high-top's toe overlay meets its heel counter, it packed
to 69% and 3,625 texels/m. Look at the layout picture before tuning densities: one badly shaped island costs more
than every density choice. Also: seam paths follow the mesh's own rings, which may cross the foot at a slant, so
"the same y on both sides" may not exist (21 mm outside, 53 mm inside); a hard 4 mm pull to a target y capped out
on both rings and each side took its shorter path.
- Evidence: plan §12.7; `projects/aerobics/review/stage5-footwear-uv-layout.png`
- Status: folded into the skill's references/uv-layout.md ("Method", step 2) (2026-11-24)

### 2026-11-23 · UVs · Linings grown by normals leave pockets; join them
Growing a turned-in lining from its open edge across faces whose normals face the leg (normal . radial < -0.5)
went round 3 faces whose normals tilted just past the threshold, and they became a knit island of their own inside
the lining. Join every non-lining patch other than the largest to the lining. Smart projection on small rounded
hardware (eyelets) gave 86 fragments and two faces folded over each other; a plain unwrap gave one island each.
- Evidence: plan §12.7 trials 1 and 5; `tools/uv_aerobics_footwear.py` (warmer_layout, eyelets)
- Status: folded into the skill's references/uv-layout.md ("Method", step 2) (2026-11-24)

### 2026-11-23 · Skinning · Weight footwear by the angle round the joint, not by height
A sneaker much taller than the bare foot (vamp 9.7 cm high, collar 18 cm) under a bulky warmer. Weight it by
the angle round the ankle joint in the side view, measured from the shin's axis. The ankle is a hinge, so points
at one angle keep their places relative to each other at any distance from it. The warmer, the collar under it
and the tongue's padded top in front of it then move as one with no special cases. A height blend would put the
tall vamp on the shin.
- **Span.** A smoothstep over s degrees is steepest at 1.5/s, so the cloth in it folds once the joint turns past
  s/1.5. 45° spans bunched the instep's eyelets and laces at 25° up (443 and 596 pairs); 75° in front and 90°
  behind cleared them and hold past the game's 19° up and 40° pointed.
- **Core.** The angle turns full circle within millimetres of the joint's axis, which on a shoe is the
  malleoli, on the side walls. A roll moves the side walls up and down about a centimetre, and the overlay panel
  folded there. Ease the field to a constant within 3 cm.
- **Toes.** The same works round the Toes head for a tall toe box: Dorothy's y-only blend folded at 40°. Fade the
  toe share out with distance from the joint (10–14 cm); otherwise the shaft and the padded top carry about 1%
  Toes, and a tag lying 0.8 mm on the top slid through it. A narrower fan instead made the upper graze the cupsole
  lip at the ball.
- **Hardware.** Fit hardware to the piece it sits on: eyelets fitted to the upper touched the eyestays in 9
  poses, fitted to the eyestays in none.
- **Weight floor.** skinlib drops weights under 0.01, a step of 0.01 that moves a point about 0.7 mm at 30° and
  11 cm from the joint. Layers resting 0.2 mm apart in a blend's tail cross by that much: name it as residue.
- Evidence: `tools/skin_aerobics_footwear.py`; `projects/aerobics/review/stage1-plan.md` §12.6 (five trials);
  `stage4-footwear-poses.json`, `stage4-footwear-poses.png`
- Status: folded into the skill's references/skinning.md ("Closed footwear") (2026-11-24)

### 2026-11-23 · Skinning · Body Type 1's thigh passes 4 cm through its calf in the sprint
In the HUM_F sprint's deepest frames (knee 130–135°), the back of the vanilla thigh passes 39–45 mm through its
own calf skin [measured]. Anything worn on the calf near the knee is crossed there: the leg warmer's cuff, 2–7 mm
off the calf, by 3–7 mm in 4 frames. That is the body's residue, not the garment's; name it. The run (knee 101°)
doesn't reach it.
- Evidence: scratchpad probe in the 2026-11-23 session; `projects/aerobics/review/stage4-footwear-poses.json`
  (`sprint-0.00`, `-0.40`, `-0.70`, `-1.00`)
- Status: folded into the skill's references/skinning.md ("Test in poses"); docs/outfit-art-workflow.md ("Game animations for pose tests") (2026-11-24)

### 2026-11-23 · Tooling · cmd mangles `|` in a Blender argument; pass shot specs in a file
`cmd //c "blender.cmd ... fshots=a|b|c"` treated the `|` as a pipe even inside quotes; the renderer got no shots
and wrote an empty sheet without failing. `tools/render_aerobics_poses.py` now takes `fshots=@<file>`, one shot
per line.
- Evidence: `tools/render_aerobics_poses.py` (`item=footwear`)
- Status: folded into the skill's references/blender-recipes.md §5; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Skinning · Body Type 1's walk and sprint loops: knee to 66° and 135°
Body Type 1 (HUM_F) had only its run loop in `reference/game/anims/`. Its walk and sprint are
`Public/Shared/Assets/Characters/_Anims/Humans/_Female/HUM_F_Rig/HUM_F_Rig_DFLT_LOCO_Walk_F_Peace_01.GR2` and
`…_Sprint_F_Combat_01.GR2` in Models.pak, now extracted and converted to DAE. Knee bend through the loops
[measured, `tools/anim_poses.py`]: walk 66°, run 101°, sprint 135°. Ankle and toes over all three
[measured, `tools/check_aerobics_footwear_poses.py`]: ankle up to 19° (run), pointed to 40° (sprint), toes up to
32° (sprint), down to 8° (walk). The sprint is 18° past Body Type 3's 117°, so
anything on Body Type 1's lower leg or knee needs the sprint too, not only the run. The skinning guide's loop table
lacks Body Type 1's walk and sprint.
- Evidence: `python tools/anim_poses.py reference/game/anims/HUM_F_Rig_DFLT_LOCO_Sprint_F_Combat_01.dae HUM_F`
- Status: folded into the skill's references/skinning.md ("Test in poses", loop table); docs/outfit-art-workflow.md ("Game animations for pose tests") (2026-11-24)

### 2026-11-23 · Modelling · To put a shoe's tongue in front of a bulky warmer, give the tongue a top of its own
The user asked for the sneaker's tongue to stand in front of the leg warmer's bottom, as the reference shows.
Tucking the warmer behind the shell's own tongue failed. The tongue was fused to the collar, so the warmer had to
lift over the collar beside it, press in and drop again, column by column. Ramps two columns wide read as steps,
and squeezing 65 mm rolls into a 50 mm collar read as a pinch whatever the ramps, the taper height or the tongue's
size and lean (five trials). What worked: keep the approved shell and add the tongue's padded top as its own
piece. It stands on the collar's front, flares 12 mm forward and rises 2.6 cm in front of the warmer. The warmer
gets an allowed radius from rays out to the top's back face, widened as a cone (0.8 mm per degree round the leg,
0.5 mm per mm up), with a smooth minimum on it. Its hem lifts only where that leaves no room over the shoe
(19.8 mm, hidden behind the top). The rolls stay whole: 0 crossings, 1.2 mm off the top. When one piece must show
in front of a bulkier one, move the thin piece out; don't squeeze the bulky one in.
- Evidence: `tools/create_aerobics_sneakers.py` `build_flap`; `tools/create_aerobics_legwarmers.py` `ALLOW`, `HEM`;
  `projects/aerobics/review/stage3d-tongue-trial.png` (the squeeze), `stage3d-warmers.png` (the padded top)
- Status: folded into the skill's references/modelling.md ("Building blocks") (2026-11-24)

### 2026-11-23 · Modelling · Scrunched knit rolls: hang each roll over the next, and let the creases wander and fill
Six even, round rolls round a leg warmer read as stacked tyres. Three changes made them read as scrunched
knit, as the reference's on-leg views show: each roll's crest sits low (a third of the way up) with a long
gentle upper slope and a round turn-under, so it hangs over the crease below; the creases wave round the leg
(once, twice and three times round, keeping 40% of a roll between neighbours); and each crease's floor rises
over part of the leg, to 0.72 of the shallower roll beside it, so rolls merge and part. Put a row on every
crease (rows in each roll's own 0–1 coordinate) or the creases alias between rows. A tube built as a radial
field over (angle, height) can't cross itself.
- Evidence: `tools/create_aerobics_legwarmers.py` `creases`, `floor`, `bump`;
  `projects/aerobics/review/stage3d-warmers.png`
- Status: folded into the skill's references/modelling.md ("Building blocks") (2026-11-24)

### 2026-11-23 · Modelling · Smoothing a convex section's radius dips under its bulges
A snug cuff built off the calf's convex hull showed the hull's long straight edges as facets. Averaging the
radius round the leg (±8°) removed them but took the cuff's lining from 2.4 to 1.1 mm off the skin. Raise the
smoothed radius back to the hull wherever it fell short, then smooth again lightly (±4°): 1.8 mm.
- Evidence: `tools/create_aerobics_legwarmers.py` `_smooth`; stage-3d reports, 2026-11-23
- Status: folded into the skill's references/modelling.md ("Building blocks") (2026-11-24)

### 2026-11-23 · Tooling · Blender fits the ortho scale to the longer side of the frame
`render_aerobics_review.py`'s ortho scale spans the panel's longer side. Landscape panels span the width,
portrait panels the height. A composite that scaled a portrait panel by its width put the floor about 8 cm off
against the sheet. Use scale / max(width, height). A near clip tilted with the camera can't cut away one
leg without cutting the other from 18° above; compare with both legs, as the sheet's side views show them.
- Evidence: `projects/aerobics/review/stage3d-vs-sheet.png`
- Status: folded into the skill's references/reference-matching.md ("Reading a drawn sheet") (2026-11-24)

### 2026-11-23 · Modelling · Overlay panels with a real step: cut the shell along a field and raise the inside
A sneaker's toe cap, mudguard and quarter overlay are leather laid on leather, with a step at the
edge. Model them on the upper itself. Define the panel as a scalar field on the surface (negative
inside; a smooth minimum joins a toe cap, a mudguard band and a heel counter into one panel with
rounded corners). Cut every face along its zero line, moving a crossing within 12% of an edge's end
onto that vertex so no slivers form. Then offset the inside faces along the vertex normals and add
a wall of its own vertices along the edge, so both sides of the step render hard. Only the walls
cost extra triangles (146 quads a shoe), and the panel can't cross the shell it sits on. Keep the
raised vertices on an open bottom edge on that edge's line: a normal tilted down at the toe would
take them under the sole.
- Evidence: `tools/create_aerobics_sneakers.py` `g_overlay`, `split_field`, `raise_panel`;
  `projects/aerobics/review/stage3c-sneakers.png`. A candidate for `meshlib`
- Status: folded into the skill's references/modelling.md ("Building blocks") (2026-11-24); follow-up: `split_field` and `raise_panel` into meshlib

### 2026-11-23 · Reference · A turnaround's side views see the feet from above: compare footwear from the same angle
The sheet's body views are perspective renders from about chest height. At the feet they look down
about 18°, so the top of the shoe shows and its outline stands higher than a true side view. Our
sneaker's vamp looked about 2 cm too low in an ortho side view against the sheet's 90° and 270°
views. Rendered from 18° above (`--panels=sneakers-sheet`), it matched. A toe raised further to
match the ortho comparison read as a box and was rounded back. Measure lengths from the sheet's
side views; judge heights on top of a shoe from the same elevation. A detail panel such as the
sheet's breakdown gives the proportions within one shoe (sole to toe box, sole to back height).
- Evidence: `projects/aerobics/review/stage3c-vs-sheet.png`, `stage3c-sneakers-elevated.png`
- Status: folded into the skill's references/reference-matching.md ("Reading a drawn sheet") (2026-11-24)

### 2026-11-23 · Modelling · A swept sole's profile points take their height at their own position
The cupsole's top line rises 0.3 mm per mm at the toe (toe spring). With each profile point's
height taken at its station's y, the footbed's inner edge, 2.5 mm under the upper, stood 0.4 mm
above the line there and crossed the upper's bottom edge (2 crossings at the toe's inner side).
Evaluate every profile height at the point's own (x, y), as the Dorothy boots' `sole_profile`
does with height functions. Offsets that vary slowly (the sidewall's flare) can stay per station.
- Evidence: `tools/create_aerobics_sneakers.py` `sole_profile`; crossings 2 → 0, 2026-11-23
- Status: folded into the skill's references/modelling.md ("Building blocks") (2026-11-24)

### 2026-11-23 · Textures · To ship a dye the user likes in game, copy its preset's values
The user preferred the Heartwarder dye from the Faerun Colors mod to our solved neon pink. A
dye's MaterialPreset and the item's default preset (`bg3outfits/material.py` `default_preset`)
hold the same Vector3Parameters. So the dye's own Cloth_Primary and Cloth_Secondary values, set as
the item's default colours, make the undyed item look exactly as it did with the dye on. No
re-solve to a swatch is needed, and the maps stay byte-identical. Find the dye from its display name:
the English LOCA handle, then the root template with that DisplayName, then its `ColorPreset`
GUID, then that preset's resource under `Content/[PAK]_*`.
- Evidence: `tools/texture_aerobics_leotard.py` `DYE_FIXED`; extract in
  `reference/game/mods/faerun-colors/` (template 74940b8c, preset 2fed1fa7); 1.0.0.10 built
  2026-11-23
- Status: folded into the skill's references/texturing.md ("Before you start") (2026-11-24)

### 2026-11-23 · Modelling · A thicker turned edge has to grow inward or outward; inward eats the lining's skin clearance
The user asked for 2 mm edges on the leotard (rim radius 0.5 → 1.0 mm). With the outer cloth kept
where it is, the roll grows toward the body: the lining's closest approach to the skin fell from
1.9 to 0.91 mm [measured], at the back leg openings, the top of the shoulder, the back armhole and
the front neckline, all places that move. Lifting the outer cloth 1 mm within 10 mm of each edge
(`--edge-off=4.5`) keeps 1.9 mm at the rim and 1.4 mm under the front neckline [measured], and
makes the step from skin to cloth at the opening 1 mm taller too. Decide where the extra
thickness goes before saving, and pose-check the lining when it goes inward. For a section that
shows an edge's profile, aim the render at points the generator reports (its closest lining
points); sections aimed by guess showed only skin.
The user chose the outward option. Outward still failed between the thighs: the gusset is 16–21 mm
wide there, and its two thicker, lifted edges gave the run's thighs more to press through
(body crossings 6 → 36 and 22 → 50 in two run frames, 1.3–1.5 mm deep against 0.1–0.5 mm; new
ones in contrapposto and the sideways leg lift) [measured]. Keeping 1.0.0.8's 1 mm edge and
3.5 mm offset on the leg line below z 0.98 m, eased to the new edge by z 1.02 m
(`THIN_Z` [mine]), put every pose back at 1.0.0.8's counts or better (the kneel's thigh-crease
residue 14 → 16, 4.6 → 4.7 mm). A garment edge nobody sees can keep its old size. Any texture
step that mirrors the edge's size must take the same rule: with 2 mm assumed everywhere, the
gusset's band read 1.2 mm shallower (`FACING_THIN` in the texture script).
- Evidence: `tools/create_aerobics_leotard.py` `--turn-r`, `--edge-off` and the report fields
  `rim_skin_offset_min_mm`, `facing_under_1_5mm_at`, `edge_mm`; `projects/aerobics/review/edge-sections-2mm.png`;
  `projects/aerobics/review/stage4-leotard-poses.json` against `stage4-leotard-poses-1.0.0.8.json`;
  1.0.0.9 deployed 2026-11-23; the user in game: "I think this looks good"
- Status: folded into the skill's references/close-fitting.md §5 (2026-11-24)

### 2026-11-23 · Textures · A seam drawn along a UV seam needs smoothing over at least half the triangle zigzag's period
In game the leotard showed "a slight zigzag seam running down both sides underneath the arms". A layer split
(maps without the seam layer, without the fine detail, mesh only) showed only the drawn seam groove made it. The
knit crossed the UV seam without a line, and the exported normals don't split there. The groove follows the UV
seam's edge path, which zigzags over 8 mm triangle edges: its corners sit up to 4 mm off a smooth line, a period
of about 16 mm. A Gaussian of sigma s keeps exp(−2π²s²/λ²) of a wobble of wavelength λ: 3 mm keeps about half of
16 mm, while 10 mm keeps under 1%. After smoothing, press the line back onto the outer cloth (BVH on the shell and
band, not the facing 1 mm under it), or the groove fades where the line cuts inside the curve. Lesson: smooth a
line traced from mesh edges over at least the edge length, and judge it in a grey close-up render.
- Evidence: `projects/aerobics/review/side-seam-diagnosis.png` (layer split), `side-seam-fix.png` (3 mm, 10 mm,
  none); `texture-report.json` lines.seam_chains `edge_path_off_line_mm` (1.37 at 3 mm, 4.02 at 10 mm)
- The user chose the 10 mm line over no seam; shipped in Aerobics 1.0.0.8 (2026-11-23). In game: "The seam looks
  clean in game now".
- Status: folded into the skill's references/texturing.md §1 and §2; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-23 · Textures · A fabric scan at its real size leaves the cloth looking like plastic; scale it up to a model mod's tilt
The 2026-11-22 entry "at game density its knit is below a texel anyway" concluded that roughness alone sets the
look of fine stretch cloth. In game the user disagreed: the leotard read as plastic and they asked for fabric
texturing. Its weave was 0.19° of tilt after filtering, against the Dolphin Shorts' knit at 5.8° and the SLGerie
camisole's satin weave at 26° [measured, third-party-mod-study.md]. Mods scale their fabric past real size so it
reads. Poly Haven `cotton_jersey`'s loop rows are 0.69 mm apart [measured, FFT of its disp map], about 2.5 texels
at 3,600 texels/m. Scaled ×2/×3/×4 (loops 1.4/2.1/2.8 mm) at 6° tilt, the shell measures 5.5/6.1/6.4° (wrinkles
included). The far view barely changes; the knit shows from the mid view in.
- Evidence: `projects/aerobics/review/knit-candidates.png` (`texture_aerobics_leotard.py --weave=jersey
  --weave-scale=<x> --weave-tilt=6 --weave-tone=0.02 --weave-rough=0.05`, `render_aerobics_review.py --panels=knit`)
- The user picked ×3 ("Let's go with x3"); it shipped as the default in Aerobics 1.0.0.7 (2026-11-23). In-game
  look pending.
- Status: folded into the skill's references/texturing.md §2; the skill's references/failure-modes.md (2026-11-24); ×3 passed in game as part of 1.0.0.11

### 2026-11-23 · Textures · Fade every raised field out before the region that doesn't carry it
The leotard's binding rise (0.18 mm over the facing) stopped dead at the fold, and the rim beyond carries no band
field. Texels on either side are 0.22 mm apart in 3D, so it was a 0.8 slope: just under the step check's 1.0, and
invisible. The ×3 knit added its own slope and tipped 9 texels over, at the neckline and front armhole where the
band and rim are adjacent in UV. I wrongly blamed the ease first, then the facing depth's 2 mm bins; neither moved
the steps. `texture_aerobics_leotard.py --debug-steps` dumps each step texel's neighbours with their heights,
regions and band fields, and showed band → rim at fd ≈ 0.1 mm. The fix is the one the seams already had: fade the
rise over the last 1.5 mm to the fold. Lesson: give every height layer a fade at the edge of the texels it covers,
even when the check passes; a later layer adds slope. Debug a step by its neighbours, not by guessing.
- Evidence: `projects/aerobics/review/texture-report.json` (1.0.0.7: height_steps {}); the `rise` line in
  `tools/texture_aerobics_leotard.py`
- Status: folded into the skill's references/texturing.md §2 (2026-11-24)

### 2026-11-23 · Textures · Shiny cloth at roughness 0.45 reads wet in game; offer a gloss row before the first build
The aerobics leotard shipped at 0.45 (plan Q7), picked from an offline gloss test. In game the user found it too
shiny ("I want it less shiny"), as Neon's 0.44 had looked wet (plan Q7 note). Rendered side by side at 0.45, 0.57
(Shadowheart's leggings [measured]), 0.65 and 0.75 (near Phantom's matte parts, 0.76 [measured]), the user picked
0.65. It's a PM-only change: the BM, NM and MSK came out byte-identical, so nothing upstream reruns. For shiny cloth,
show a gloss row like this at stage 6 and start near 0.6, not 0.45. In game on 1.0.0.5 the user: "That looks better".
- Evidence: `projects/aerobics/review/gloss-candidates.png` (`render_aerobics_review.py --panels=gloss`,
  `texture_aerobics_leotard.py --cloth-rough=<v> --out=<dir>`); Aerobics 1.0.0.5 deployed and seen in game 2026-11-23
- Status: folded into the skill's references/texturing.md ("Before you start"); docs/outfit-art-workflow.md §4; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-22 · Modelling · Skin-tight cloth at a fixed offset copies the body's facets and small forms; rest it on an envelope
On Aerobics 1.0.0.3, in game, the lower belly showed soft blobs either side of the centre: "below the belt I don't
understand what we're seeing" (the user). Above the belt the same kind of shading reads as the ribcage, which the
user likes.
- **The cause is the mesh.** The blobs show with no maps, and the bare body in the same grey gloss is smooth. HUM_F's
  lower belly is faceted: its flat faces sit 4° off its smooth normals on average, up to 10° [measured]. The shell,
  held OFF (3 mm) off the faces, took half of that: 2.2° mean and 7° max off the smooth normals [measured]. It also
  hugged two slight lobes and bridged the groove between them, which left a 0.3 mm poke bump [measured].
- **A rounder skin wasn't enough.** Phong tessellation through the body's own normals only softened the blobs.
- **The fix: rest the cloth on a smooth envelope**, the method crotch_fit uses over the vulva (`belly_fit`). It runs
  on a grid of rays from one point inside the belly, and only inside the leg opening: past the leg line the rays
  reach the thigh and the distance jumps.
- **Smooth with a local quadratic fit, not a blur.** A plain Gaussian blur rode 0.7 mm over the belly's curve. At the
  region's edge, where the ray length climbs steeply, it rode up to 7 mm. A local quadratic fit in the same window
  (2D Savitzky-Golay, `local_quadratic`) is exact for slopes and curves, also at the edges.
- **The blur width.** At 15 mm the cloth still showed the lobes; at 25 mm it shows one broad highlight [mine].
- **The cost:** the cloth moves out by 1.1 mm median and 2.6 mm max below the belt; above it, ≤ 0.3 mm.
- **Lessons:** judge a garment's shading against the bare body in the same gloss and light (`render_aerobics_review.py
  --panels=lower-front --light=front --body-cloth=1`; `--plain` renders an unsaved generator result). A whole-garment
  offset copies whatever the body's mesh has, facets included. Choose per region what the cloth should follow.
- **Other mods get smoothness from density.** Their close-fitting cloth has about the body's own density over the
  belly: 19–40 vertices in a 12 × 12 cm box, edges 15–27 mm. Too coarse to trace the facets. The leotard had 262
  vertices (8 mm edges) at a fixed 3 mm. Where a garment needs dense mesh for detail elsewhere, keep the dense
  parts off the facets: rest them on an envelope, or keep them as coarse as the body (third-party-mod-study.md,
  "Close-fitting cloth over the belly"; `projects/aerobics/review/belly-vs-mods.png`).
- Shipped in Aerobics 1.0.0.4 (2026-11-22), with the belt-edge gathers softened at the user's request (CINCH depth
  0.45 → 0.2 mm, reach 14 → 9 mm: at full depth they read as streaks along both edges). Pose checks matched 1.0.0.3.
  In game (2026-11-23, the user): "The belly looks smooth in game now". Before/after:
  `projects/aerobics/review/lower-front-1.0.0.4.png`. The same check found a faint zigzag seam down both sides
  under the arms (the side seam), not yet diagnosed.
- Evidence: `projects/aerobics/review/lower-front-diagnosis.png` (layer split), `lower-front-fix.png`;
  `tools/create_aerobics_leotard.py` BELLY_* and belly_fit
- Status: folded into the skill's references/close-fitting.md §1; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-22 · Textures · On shared mirrored UVs, a pattern with a slope across x = 0 draws a centre line
On Aerobics 1.0.0.2, in game, the seat showed "a line running vertically" down its centre, and the groin
showed "odd patterns" (the user, dark test dye). Both came from one layer, the crotch drag fan. With it
removed, the mesh alone and the remaining maps render smooth. The halves share texels, so a height field from
3D position that slopes across x = 0 meets its own mirror image in a V-shaped crease. The fan's `abs(x)` made
7–9° creases on the seat's centre line at y 1.09–1.12 [measured: the NM's tangent-x beside the mirror line,
crease ≈ 2·asin|x|]. The wrinkles left 3° and the belt gathers 9° [measured]. The GLB's midline vertices were
split correctly (± tangent handedness, equal normals) and the mesh had no crease there, so the map alone drew it.
Fix:
- New `texlib.mirror_safe(p, band)`: |x| eased to zero slope over `band` mm. Feed it to every pattern computed
  from position (wrinkles, fans, gathers).
- Result: visible creases on the centre line ≤ 1.1°. The gusset's 9° at y 0.94 is under the crotch, between the
  thighs.
- The fan is dropped, because spandex pulled taut over the groin is smooth on the sheet.
- Method: `render_aerobics_review.py --panels=groin-seat --grey=0.5` reproduced both in-game marks before any
  change. A grey dye like the user's shows relief that hot pink hides.
- Evidence: `projects/aerobics/review/groin-seat-diagnosis.png` (layer split), `groin-seat-fix.png`;
  `docs/outfit-art-workflow.md` already noted Dorothy's "centre line … in the texture" without a cause.
- Status: folded into the skill's references/texturing.md §2; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-22 · Textures · Match a model mod's folds where its folds are, not over the whole garment
Aerobics 1.0.0.1 in game: "extreme lumpiness in the abdominal area" (the user). I had tuned the leotard's NM
to Shadowheart's leggings' fold tilt (3.87°): front 3.72°, using 2.6 mm wrinkles stretched round the body
(120 × 55 mm) plus a 4.5 mm crotch fan. Her folds are on her legs, where the body bends. Spandex stretched
over a torso stays nearly smooth, and at roughness 0.45 every undulation shows, so the torso read as
horizontal lumps. A Cycles sheet showed the cause before any change: the mesh alone, the 1.0.0.1 maps, and
the maps without the wrinkle layer. Only the wrinkles drew the lumps. The fix for 1.0.0.2 is wrinkles at
0.5 mm (100 × 70 mm) and the fan at 2.0 mm. Shell fold tilt is 0.7°, heights ±0.25 mm. Lessons:
- Compare like with like: a reference's leg folds set a target for legs, not for a torso.
- On glossy cloth, a whole-garment wrinkle layer should be faint (≤ 0.5 mm here). Shiny cloth needs less
  relief than matt cloth to read.
- `render_aerobics_review.py --panels=shading` gives the three-way split (mesh, maps, maps minus a layer)
  under a game-like key light.
- Evidence: `projects/aerobics/review/abdomen-diagnosis.png`, `abdomen-fix.png`; `tools/texture_aerobics_leotard.py` WRINKLES/DRAG comments
- Status: folded into the skill's references/folds.md §5 (2026-11-24)

### 2026-11-22 · Textures · Measure a model mod's wrinkles over the same body region with nm_region.py
The user asked what level of wrinkle other mods use. `scripts/nm_region.py` (new) answers it per body region:
it picks the faces in a HUM_F region on the mod's own mesh, masks their UVs and runs `nm_bands.py` there. On
torsos, plain open cloth in the studied mods is nearly flat (camisole 1.4–2.1°, ±0.3 mm). The big numbers
(Tifa's bustier 13.6°, Shadowheart's top 4–7°) are seams, stitching and boning. So measure the region you're
texturing, and check its preview before you trust its number. A whole-garment or leg number doesn't transfer.
Broad bands spaced like the body's contours (55–60 mm) read as body lumps under gloss even at 2°.
- Evidence: `docs/third-party-mod-study.md`, "Torso wrinkles"; `projects/aerobics/review/torso-wrinkles-mods.png`
- Status: folded into the skill's references/folds.md §1 and §5; the skill's references/reference-matching.md §8; the skill's SKILL.md (stage 1, References) (2026-11-24)

### 2026-11-22 · Tooling · texlib.chains walked through seam junctions; use split_junctions=True for crossing lines
After the Aerobics leg-line rework, the stage-6 report showed a "side" seam 420 mm long at z 1.172–1.205. The
waist UV cut (not drawn) had been chained onto the lower side seam where the two cross, so a groove would have
been drawn round the waist. `texlib.chains` keeps walking through a vertex where three or more edges meet. On a
test cross it also dropped the two edges at the junction. `chains(edges, split_junctions=True)` (new) ends every
polyline at a junction. The seams then come out as 33 + 168 mm of side seam and the waist cut is left undrawn.
Check the seam table (lengths, z ranges) after every remesh: it changed with the vertex layout, not with any seam rule.
- Evidence: `projects/aerobics/review/texture-report.json` (lines.seam_chains) against `texture-report-1.0.0.2pre.json`
- Status: folded into the skill's references/texturing.md §1 (2026-11-24)

### 2026-11-22 · Modelling · A spline through keys read off 5 mm sheet rows puts corners in an edge; measure its curvature
The user circled a corner on the Aerobics leg opening at the front of the hip (three-quarter view): "openings are
smooth arcs". The leg line was a Catmull-Rom spline through keys from the sheet's side and front views, whose
pixel rows are 5 mm apart on HUM_F. One side key sat about 4 mm above a smooth arc through its neighbours. A
spline that passes through every key turns sharply there. Along the line on chart P (psi × SP, z), the turning
angle over 10 mm peaked at 21°/cm at the front of the hip and 31°/cm at the back, against 3–5°/cm elsewhere.
Replacing the three keys on each side with a Hermite arc fixed it, level at the apex and meeting the next keys
along their own lines (the ARM_ARC method): at most 7°/cm, front-view widths within 1–4 mm of the sheet. Check
every outline's curvature profile for spikes before a review. Don't route a smooth edge through every key read
off a low-resolution sheet.
- Evidence: `projects/aerobics/review/hip-arc-closeup.png`, `hip-arc-renders.png`; `tools/create_aerobics_leotard.py` HIP_ARC
- Status: folded into the skill's references/close-fitting.md §4 (2026-11-24)

### 2026-11-22 · Modelling · Keying a leg line to a few sheet rows and then to the body's crease loses the drawing's arc
The user, on Aerobics 1.0.0.1: the leg openings should be "a smooth arc" that "tapers cleanly to the groin".
Measured per sheet row (pink edge, sub-pixel) against the exported mesh's front-view outline: from 9 cm above
the crotch up to the hip, ours is within about 1 mm of the sheet. In the bottom 7 cm it is 6–9 mm wider per side:
34 mm across at the tip against the sheet's 19, and 65 against 47 two centimetres up [measured]. (On a first look at
the overlay I also saw a corner at the hip; the row widths don't show one.) The cause is the edge held 2.5 mm
inside HUM_F's groin crease for coverage (the user's earlier request). The sheet's line sits 6–7 mm inside that
crease all the way down. The drawn figure's crotch is narrower than HUM_F's, so the drawing can't be matched
there without uncovering skin. The front panel also shades like a pouch, because the cloth bridges the hollows.
Measure the outline row by row before describing a difference; an overlay at a glance misled me.
- Evidence: `projects/aerobics/review/groin-vs-sheet.png`, `groin-options.png`; `tools/create_aerobics_leotard.py`
  LEG_KEYS comment; `projects/aerobics/review/stage3a-leotard.json` (groin_crease)
- Status: folded into the skill's references/close-fitting.md §4 (2026-11-24)

### 2026-11-22 · Textures · Never scale a relief by a face tag; fade it by a distance field
The Aerobics leotard's first compose stepped on 6,662 texels (`tl.height_steps`), with no stitching in
it. Bisecting with `--off=` found three causes:
- **Wrinkles** (5,321): their share was set per region tag (shell 1.0, binding band 0.35). The band is "shell
  triangles within 8 mm of the edge", so the tag boundary zigzags along the triangles, and a 2.6 mm wrinkle
  dropped by 0.65× in one texel there. A share eased by the distance to the edge's fold line steps nowhere.
- **A traced fold on the mirror line** (309): its only curve ran down the seat's centre, paired with its own
  mirror (folds.md §5 lists the trap).
- **Seam grooves stopping dead at the rim** (18), the one region the seam field didn't cover. Fading them out
  over the last 1.5 mm to the fold cleared the rest.

Region tags are fine for material (tone, roughness, dye), which may change at a hard line. Height may not
change there unless the geometry does.
- Evidence: `tools/texture_aerobics_leotard.py` (WRINKLES, FOLDS, SEAM comments); `projects/aerobics/review/texture-report.json` (`height_steps` 0)
- Status: folded into the skill's references/texturing.md §2 (2026-11-24)

### 2026-11-22 · Textures · A high-cut leotard sits where the body barely bends: its field folds only the crotch
Before tracing folds for the Aerobics leotard I sampled `foldlib.body_field` at its shell (left half, 2,524
vertices). Compression: median 0.005, p90 0.073, p99 0.188 [measured]. Everything from the waist up is under
0.02. Only the groin front (z 1.00–1.10, median 0.02, p90 0.08), the seat (back z 1.00–1.18, median 0.02–0.07)
and the crotch (z < 1.0, median 0.14–0.17) compress. The high-cut leg line leaves the hip crease itself bare.
So the field gives no underbust or waist folds, though the stage-1 plan listed them. Following folds.md ("don't
invent folds where the field has none"), the whole-garment look comes from wrinkles tuned to the model mod,
with traced folds and a drag fan only low on the front and seat; the belt's cinch is a pull, so it gets its
own small gathers. For comparison, Shadowheart's camp top (`Leather_Primary`, 1,490 texels/m) measures 8.7°
mean fold tilt, p90 21.5°, −2.8/+3.7 mm, 68 mm wavelength. Its NM carries panel seams and welts, so it's not a
clean fold number. Her leggings' whole main region gives 3.87° / 7.2° / −1.6..+1.5 mm / 63 mm, matching the
3.9–4.0° measured on their front and back panels.
- Evidence: scratchpad `probe_field.py` (2026-11-22); `scripts/nm_bands.py` on `reference/game/vanilla/shadowheart-camp/png/Shar_{Body,Pants}_1.png` with their MSK channel as the mask (local)
- Status: folded into the skill's references/folds.md §5 ("Close-fitting cloth over a torso is nearly flat"); the skill's references/close-fitting.md §8 (2026-11-24)

### 2026-11-22 · UVs · A one-piece garment: split the strap-to-crotch panels where a trim hides it
Stage 5 of the Aerobics leotard (`tools/uv_aerobics_leotard.py`, 2048 atlas, halves mirrored).
- **Sewn panels alone packed badly.** Cut as a leotard is sewn (side, shoulder and gusset seams, centre
  front and back on the mirror line), each half has a front and a back panel about 0.6 m long, strap to
  crotch. Unrotated, they filled 22% of the map: 2,588 texels/m on the cloth [measured]. A waist seam round
  the shell at the belt's mid-height, which the belt hides (within 5 mm of the belt's middle, under a band
  12.5 mm either side), split them into four. That doubled the fill to 43% and gave 3,640 texels/m
  [measured]. Before cutting extra seams, look for a trim that covers one.
- **Seams on a Poisson triangle mesh zigzag** by up to about half a triangle, from D_IN 6 mm [estimate],
  because a path must follow the edges. Since stage 6 bakes from 3D, the break doesn't show. Draw the seam's
  stitch row along a smoothed curve through the path, not along the edges.
- **Seams through turned edges:** run each seam from facing free edge to facing free edge through the rims,
  so the facings come out as strips. Keep the shell, band and rim as one surface, with no seam at the band's
  stitch line or at the fold. Cut the facing off along the rim at 0.3 density.
- **check_garment's "UV winding by side" sorts triangles by their polygon's centre**, not their own. So the
  expected count is the unique parts' triangles whose polygon centre is at x <= 0: 306 = buckle 198 + slider
  108 [measured]. Counted by triangle centroid it is 348.
- Evidence: `projects/aerobics/review/stage5-uv.json`, `stage5-uv-layout.png`, `stage5-uv-checker.png`
  (`render_aerobics_review.py --checker=64 --panels=uv`).
- Status: folded into the skill's references/uv-layout.md ("Method", step 2); the skill's references/close-fitting.md §8 (2026-11-24)

### 2026-11-22 · Skinning · Posed review renders lie about shading: draw them with the game's skinned normals
The user saw "odd lumpiness in the abdominal area" on the Aerobics leotard's run-0.80 review render, then asked me
not to change anything that wouldn't show in game: "I can't tell what is a mistake with your rendering versus
what's in the actual game model."
- **Blender recomputes posed normals; the game skins them.** A posed render takes each normal from the bent faces,
  so every change in the weights' slope shows as a facet, and Workbench cavity makes it louder. The game turns the
  exported rest normal by the vertex's blended bone rotations. Over the front panel in run-0.80 the two differ by
  p95 10 deg, max 33 deg [measured]. Per edge, the change in angle between neighbouring normals is rms 1.5 deg in
  Blender's normals and 0.4 deg in skinned ones.
- **The vanilla body shows the same facets** in the same pose with Blender's normals, and shades smoothly with
  skinned ones. If the naked body looks lumpy in a posed render, the render is wrong, not the weights.
- **The real geometry moved less than 1 mm** (high-pass of posed minus rest: p95 0.9 mm, max 1.6 mm) at 3 mm off
  the skin. That is too small to see in the silhouette.
- **Dead end:** a Gaussian smoothing of the front panel's weights (12, 20, 30 mm) cut the measured lumps by 12% at
  best, and 30 mm made them worse.
- **What was real:** two faint dimples under the belt (x +-20 mm, z 1.14). They are in the rest shell too: the
  cloth follows HUM_F's upper abdomen, two slight bulges either side of a 1.1 mm midline groove (skin y 117.6 vs
  116.5 mm), with the cloth's groove 0.9 mm. The soft ripples over the lower ribs in bend-forward-36 look the
  same with either kind of normal, so they also come from the rest shape. Look at rest before blaming the weights.
- **Fix:** `tools/render_aerobics_poses.py` now draws posed shots with the game's normals (`normals=game`, the
  default). Each drawn mesh becomes a posed copy whose custom normals are its rest corner normals turned by the
  blended bone rotations. Copy this into every outfit's `render_<outfit>_poses.py`; `render_dorothy_poses.py`
  still uses Blender's normals.
- Evidence: `reference/game/workbench/build-aerobics-stage4-gamenormals/` (`game-normals.json`, `close-*.png`,
  `full-*.png`, `rest-*.png`); comparison sheet `projects/aerobics/review/stage4-game-normals.png`.
- Status: folded into the skill's references/skinning.md ("Test in poses"); the skill's references/blender-recipes.md §5; the skill's SKILL.md ("Lessons that hold on every outfit"); the skill's references/failure-modes.md (2026-11-24)

### 2026-11-22 · Skinning · A high-cut leotard: smooth the seat over the back gusset, never the gusset's thigh edges
Stage 4 of the Aerobics leotard (`tools/skin_aerobics_leotard.py`, checks `tools/check_aerobics_leotard_poses.py`,
HUM_F run loop every 0.1 s plus the synthetic poses).
- **Copied body weights fold the seat.** The back V bridging the seat cleft folded on itself in pelvis-twist,
  leg-back and the run (up to 48 pairs). Smoothing there fixes it, but the zone has to reach forward over the back
  gusset to where its edges leave the thigh crease (y -0.012 on HUM_F): ended at y -0.03 the gusset folded
  where the zone stopped (up to 35 pairs).
- **Don't smooth the gusset's edges at the groin crease.** Dorothy's shorts zones (crotch |x| < 0.04, groin)
  pulled the high-cut edges off the inner thigh, which then came through in stride (60 pairs, 0.7 mm) and the run
  (72, 1.3 mm). Unsmoothed, the edges touch the thigh by 0.1-0.5 mm at most.
- **Rigid hardware: a buckle yes, a keeper no.** Following the belt vertex by vertex, the buckle's frame and its
  panel (0.38 mm apart) crossed in bends; rigid on the belt's weights at its centre, with the belt under it
  blended to the same weights over 12-22 mm, they don't. The back slider made rigid the same way crossed the
  leotard its ends rest on (58 pairs, 0.8 mm in bend-back); following the nearest of belt and leotard, only
  0.0 mm touches remain.
- **Read where the body crosses itself before calling residue.** HUM_F's 400-460 self-crossings per run frame
  are its fists (x +-0.7), not the hips; the hip-crease residue is in sit, crouch and kneel (146-190).
- **The turned edge's facing crosses the band** at the front gusset in three run frames (6-27 pairs): a 1 mm
  layer inside the edge; check region pairs (the check now reports them) before chasing it.
- Evidence: `projects/aerobics/review/stage4-leotard-poses.json`, `stage4-leotard-poses.png`.
- Status: folded into the skill's references/skinning.md ("Test in poses"); the skill's references/close-fitting.md §8 (2026-11-24)

### 2026-11-22 · Modelling · A belt on a flaring waist: gap along the normal; a drawn buckle from its detail panel
Stage 3b of the Aerobics leotard (`tools/create_aerobics_belt.py`, Dorothy's taut-hull belt reused).
- **Gap along the ring is not the offset.** The belt's edge rings stand BELT_GAP out along horizontal
  rays, but the leotard at z 1.19-1.215 flares about 30 deg toward the hips, so 1.1 mm along the ring
  was 0.95 mm along the normal [measured], under the 1 mm gate. Dorothy's 1.1 passed only because her
  waistband is near vertical. Set the ring gap to gate / cos(tilt) (here 1.25) or measure along the normal.
- **The cinch belongs to the garment underneath.** The plan's 1 mm cinch is a final step in the leotard's
  own generator, keyed to the belt's band (BELT_Z), after the pokes so nothing pushes it back out, easing
  back over 6 mm [mine] and never closer than 1.5 mm to the skin. Under the band the leotard is 2.0 mm
  off the skin [measured]. The belt is built on the cinched leotard, so rerun them in that order.
- **Read hardware from the sheet's detail panel, place it by how it works.** The worn views (5 mm/px)
  put the buckle's lower edge 2 px under the band (z 1.178); the detail panel shows a frame 1.2x the
  band's height centred on it, which a frame the belt runs through must be. The three views gave
  width/height 0.64, 0.77 and 0.87 for the frame; the build uses 22 x 31.5 mm. The back slider is a
  strip wrapped round the band's section, so its drawn height (about 32 mm) gave its thickness:
  band + 2 x (gap + thickness). The user chose the centred buckle over the plan's z 1.178 ("keep it
  centred"), 2026-11-22; stage 3b saved.
- Evidence: `projects/aerobics/review/stage3b-belt.json`, `stage3b-belt.png`; the sheet's belt detail
  panel at x 708-790, y 752-882.
- Status: folded into the skill's references/close-fitting.md §6 (2026-11-24)

### 2026-11-22 · Modelling · A crotch that reads female: steady V outline, one smooth surface over the vulva
The leotard's crotch over HUM_F read as "an odd bulge. Makes it look like a male is wearing it"
(the user). The user pointed at Primrose Lace's panties (slgerie,
`HUM_F_SLG_Primrose_Body_Queen_Squished_Ribbed`, object `Body.Panties`) as the structure to copy.
Two things made the male look, and both had to change:
- **The front outline was a pouch.** It ran nearly parallel for 4 cm and then rounded into the
  bottom: 41–44 mm half-width from 30 to 65 mm above the bottom. Primrose keeps widening above its
  bottom: 44.7 → 52 → 56 mm at 33, 48 and 58 mm [measured, front renders]. The cause was the sheet's
  lowest front leg-line row (43.6 mm at z 1.027), only 4.6 mm outside HUM_F's groin crease at z 0.988.
  Without that key the line widens steadily from the crease to the hip.
- **The cloth showed the labia.** At OFF over the skin, the vulva came through as two lobes, a
  dimple and a ridge across where the mound turns under. A smoothed fit body fixes it, as the nipple's
  dome did. On a grid of the crotch chart's rays, blur the skin's distance (11 mm, inside the leg line
  only), lift it by the local excess of skin over blur so it clears everything, and fade back to the
  skin within 2–8 mm of the leg line, so the elastic edge still sits in the crease
  (`crotch_fit` in `tools/create_aerobics_leotard.py`). The envelope stands 2–3 mm off the mound's
  front and underside [measured].
- **Dead end: putting the edge on the thigh wall.** Primrose's frontal sections are shallow arcs
  (edge 0.19–0.26 of the half-span above the arc's lowest point), and ours were 0.45 at y 0.06–0.07.
  So I put the edge on the thigh at Primrose's rise, 6–12 mm below the crease. The bottom corners
  then flared wider than the leg line above, a stronger bulb. The outline and the surface are what
  read; the section's depth didn't.
- **Check what the reference sits on.** Primrose's own body is cut open under the panel (the mod
  ships genitals separately), so its smooth panel is the cloth's own shape, not skin. Its body is also
  ~10 mm fuller than HUM_F at the pelvis [measured]. Compare a reference's shape with its own body
  before copying it onto ours.
- **Its name wasn't where the user said.** The user named the qmdrss pak, but Primrose is in slgerie.
  `grep -a -c` over the paks in `temp/` found it.
- The user on the result: "that looks much more natural" (2026-11-22, stage 3a approved and saved).
- Evidence: `projects/aerobics/review/stage3a-crotch.png` (Primrose / before / now);
  `stage3a-leotard.json`, `crotch_fit` profile
- Status: folded into the skill's references/close-fitting.md §3; the skill's references/failure-modes.md (2026-11-24)

### 2026-11-22 · Modelling · A gusset that covers the vulva: its edge goes to the groin crease
HUM_F's crotch has a flat underside about 19 mm wide, and the vulva reaches past it to the crease
with the thigh [measured, frontal slices]. The crease sits 12.5 mm from the midline at y −0.015,
15 at 0, 18.6 at 0.015, 23.5 at 0.03, 30 at 0.045 and 39 at 0.06. The first gusset, on the flat
underside and the sheet's narrow front, left the labia showing either side of it in the front view.
The user asked to widen it "just enough to cover the vulva" and keep the back's narrow V. The edge
now runs 2.5 mm inside the crease from y −0.015 forward [mine]; behind that it's unchanged.
- **Find the crease in frontal slices.** Cast rays in the slice from inside the pelvis, turning out
  from straight down. The crease is the last skin point before the rays pass over it into the thigh.
  The occlusion test found it everywhere. A "nearest the origin" fold test fired on the midline
  groove and on the labia.
- **Limit the chart's rays at the crease.** A ray from the crotch chart's centre that passes the
  crease lands on the thigh, as far down as the knee. Clamp the outline's projection to the crease
  keys' chart angle, interpolated between keys.
- **The thigh's wall across the crease** broke two solver steps:
  - Clearance pushes along a ray that points toward the wall (U·n < 0.3) ran the gusset away down
    between the legs. Skip those.
  - The check that pushes cloth out over body points read the thigh's wall as skin under the cloth
    and pushed the gusset into it. Only skin facing out along the ray (n·d ≥ 0.2) counts.
- Evidence: `tools/create_aerobics_leotard.py` (`crease_point`, `on_crotch`, `constrain`, probes); `stage3a-leotard.json`
  "groin_crease"; `projects/aerobics/review/stage3a-gusset.png`
- Status: folded into the skill's references/close-fitting.md §3 (2026-11-24)

### 2026-11-22 · Reference · Depth fractions off a drawn side view follow the body's bust: draw cuts as curves
The leotard's armhole front was keyed as fractions of the torso's depth read off the sheet's side
view. On HUM_F the depth peaks at the nipple, so the edge jumped 2 cm forward at z 1.394 and back.
The user circled it: it "shouldn't dip in like that, should be a smooth rounded area". A cut the
eye reads as one line (armholes, necklines, leg lines) should be one smooth curve in absolute
coordinates. Here that's a Hermite arc in the side view (y, z) that leaves the armhole's bottom
forward and arrives along the strap, then projected on the skin. Take only its ends and
tangents from the sheet.
- Evidence: `tools/create_aerobics_leotard.py` (`ARM_ARC`, `arm_front_arc`); `stage3a-leotard.json` keys "arm_front_arc"
- Status: folded into the skill's references/close-fitting.md §2 and §4 (2026-11-24)

### 2026-11-22 · Modelling · Nipples under skin-tight cloth: a dome on a fit body, not smoothing
The user asked for "some slight nipple formation but nothing overt". HUM_F's nipple stands 3.9 mm
over a 5 mm blur of the breast and is about 8 mm wide [measured], and the body stays drawn under a
camp body (only `Nipple Covers` is masked). So the cloth must clear the real tip, and the least
rise over the breast is relief + clearance − offset (3.95 + 0.4 − 3.0 = 1.35 mm). What worked:
- Fit the cloth to a **fit body**: round the tip, the skin's distance along rays is blurred (5 mm),
  plus a Gaussian dome (12 mm) just tall enough to clear the tip. Body points move along the rays.
- Use **one fixed origin** for those rays. Chart P's per-mm torso-axis origins jump up to 2 mm
  between rows at the bust, and they rippled the blur.
- To go below the least rise, **lift the cloth's offset** broadly round the nipple (+0.7 mm,
  Gaussian 25 mm wide). The dome drops by as much, to 0.75 mm [mine].
- Sample the cloth finer over the tip (3 mm against 6), with a vertex on the apex. The pushes that
  keep body points under the cloth must ask for the same clearance the dome was built for.

Dead ends: Taubin smoothing of the body moved the underbust fold 8.8 mm, and smoothing the cloth
slid HUM_F's dense nipple vertices sideways. The forward-most point isn't the nipple. A radial
press-in left a cone.
- Evidence: `tools/create_aerobics_leotard.py` (`fit_body`, `NIP_*`); `projects/aerobics/review/stage3a-leotard.json`
  ("nipple", "nipple_cloth_rise_mm_every_4mm"); sheet `stage3a-leotard.png`
- Status: folded into the skill's references/close-fitting.md §2 (2026-11-24)

### 2026-11-22 · Modelling · Relaxing cloth along fixed rays: step along the cloth's normal
A membrane step that moves each vertex along its ray by the umbrella offset's component *along the
ray* lets the offset's tangential part through wherever the ray is slanted to the cloth. On the
nipple (24°) that held the apex 0.4 mm over its constraint. Elsewhere it inflated the bridging.
Project the offset on the cloth's vertex normal and divide by the ray's cosine (floored at 0.7).
The leotard's p95 offset went 10.9 → 9.5 mm and the max 24.3 → 21.7 mm. Related fixes in the same
generator:
- Push-outs from the clearance check spread over 6 mm, so they don't stand one face up.
- The back weighs vertical edges 0.35 of horizontal ones, so the cloth follows the small of the back
  instead of bridging it (7–11 mm).
- Elastic edges keep their least offset and take no membrane step. Free, the V's point stood 18 mm
  off the sternum and the scoop's bottom 14.5 mm off the spine.

Bridging the spine groove itself is right: Shadowheart's camp top bridges it about 13 mm [measured,
18–24 mm at the midline against 5–11 mm at 60 mm out]. The leotard bridges about 9.5 mm.
- Evidence: `tools/create_aerobics_leotard.py` (relaxation, `POKE_SPREAD`, `V_BACK`, `free`); probe `scratchpad/probe_shar_back.py` (session)
- Status: folded into the skill's references/close-fitting.md §7 (2026-11-24)

### 2026-11-22 · Modelling · Evening out a graded patch pushes its fine vertices apart
Laplacian evening-out passes after a Poisson sampling with a finer spacing in one patch pulled the
patch's vertices out toward the coarse side. Only 3 vertices were left within 4 mm of the nipple's
tip against about 10 expected. Leave the fine patch out of the evening-out (Poisson spacing is even
enough there), and seed a vertex where the shape peaks.
- Evidence: `tools/create_aerobics_leotard.py` (`spacing`, the evening-out loop)
- Status: folded into the skill's references/close-fitting.md §7 (2026-11-24)

### 2026-11-22 · Modelling · A one-piece over the crotch: two charts, a gusset on HUM_F's ridge
No single chart covers a leotard from shoulders to crotch. Chart P (horizontal rays from the torso
axis, with a fan over the shoulders) holds the torso. Chart R (rays from the axis at z 1.06, swept
under the crotch) holds the strip below. They share a junction row at z 1.06, and each is
triangulated with a constrained Delaunay in its own coordinates. HUM_F's crotch is a narrow ridge
[measured, where the skin falls 6 mm below the midline]: its half-width is 9.5 mm from y −0.03 to 0,
21 mm at y 0.03 and 28.5 mm at y 0.045, and the thighs come within 10 mm of the midline at z 0.90.
The gusset follows that ridge 1.5 mm inside it: 16 mm wide under the crotch, narrowing to 6 mm where
it enters the seat cleft at y −0.06 [mine]. A wider one would hang over the thigh creases.
- Evidence: `tools/create_aerobics_leotard.py` (charts, `ridge_point`, `LEG_KEYS`); `stage3a-leotard.json` "gusset_ridge"
- Status: folded into the skill's references/close-fitting.md §3 (2026-11-24)

### 2026-11-22 · Reference · Scale a drawn sheet's widths by the body's at each height
The drawn figure isn't HUM_F: on the torso scale it is 16–21% wider at the top of the torso, 13% at
z 1.30 and 7% at the waist [measured: k 0.83–0.86, 0.88, and 0.112 against 0.105 m]. Cut lines read in sheet metres would land off the body. Scale each
width by k(z) = HUM_F's half-width ÷ the sheet's silhouette half-width at that height (front and
back tables), and keep heights on the torso scale. The comparison then matches the sheet's V, scoop,
leg line and gusset at their heights, with the figure's extra width showing outside them.
- Evidence: `tools/create_aerobics_leotard.py` (`SIL_FRONT`, `SIL_BACK`, `k_of`); `projects/aerobics/review/stage3a-compare.png`
- Status: folded into the skill's references/reference-matching.md ("Reading a drawn sheet") (2026-11-24)

### 2026-11-22 · Modelling · Turned edges: a facing of two segments follows curved cloth
A facing modelled as one straight step from the rim to its depth (8 mm) crossed the shell where the
cloth curves fast across the edge: 4 crossings at the groin (x 0.032–0.036, z 1.01). Placing two
facing points, at half and full depth, each a fixed thickness under the shell's nearest point,
cleared them.
- Evidence: `tools/create_aerobics_leotard.py` (`TURN_*`, the facing loop); crossings 4 → 0
- Status: folded into the skill's references/close-fitting.md §5 (2026-11-24)

### 2026-11-22 · Tooling · A comparison outline must let the body hide the garment
Rendering a garment's mask with the body hidden counted the inside of the leotard's front, seen
through the open back, as outline. Render the mask with the body black and the garment white, flat
lit, and threshold it.
- Evidence: `tools/compare_aerobics_turnaround.py`
- Status: folded into the skill's references/reference-matching.md ("Reading a drawn sheet") (2026-11-24)

### 2026-11-22 · Reference · Read a drawn turnaround's cut lines from pixel colours, scale per region
On the aerobics sheet, per-row runs of garment colour (pink, purple) and of foreground against the
white background gave the cut lines to about 1 px (5 mm): V bottom, strap edges, armhole, scoop,
belt band and leg line. Eye-read 25 px grids gave 1–3 cm errors in the stage-1 [prelim] values.
Scale each view by two landmarks in its own region (natural waist and crotch for a torso garment),
then check against a third: here the strap tops landed on HUM_F's shoulder top within 1 cm. The
sheet's legs are drawn longer than HUM_F's (soles at z 0.10 on the torso scale), so a drawn sheet
can't be scaled as a whole. Also check the shapes: the measured seat coverage was much narrower
than the eye-read plan said.
- Evidence: `projects/aerobics-leotard/art/source/reference/turnaround-landmarks.json`; plan, "Measured from the sheet"
- Status: folded into the skill's references/reference-matching.md ("Reading a drawn sheet") (2026-11-24)

### 2026-11-22 · Textures · A vanilla garment as a gloss-test stand-in: low-pass its NM first
To test leotard gloss before any mesh existed, I rendered Shadowheart's camp clothes pink with
`bi_stretch` at roughness 0.35, 0.45 and 0.55, keeping her NM for the folds. Her NM also carries
her leather grain, which covered every row, so the rows didn't show our material. A Gaussian
low-pass of 5 mm in UV space (from the item's UV density) kept her folds and dropped the grain:
her leggings' mean NM tilt went 10.2° → 4.4°, close to the 3.9–4.0° measured for her folds. The
renders without AO or fine wrinkles look smoother and more plastic than a finished BM/NM would.
- Evidence: `reference/game/vanilla/shadowheart-camp/review/gloss-test-bi-stretch.png` and
  `gloss-test-with-her-grain.png`; scripts in `reference/game/vanilla/shadowheart-camp/scripts/` (all git-ignored)
- Status: folded into the skill's references/texturing.md ("Before you start") (2026-11-24)

### 2026-11-22 · Textures · No CC0 scan of nylon or spandex; at game density its knit is below a texel anyway
The user pointed out that leotards are usually nylon (with spandex). Neither Poly Haven nor ambientCG
tags anything nylon, lycra or spandex. Their polyester assets don't fit: ambientCG Fabric046–049 are
quilted puffer vests, and Poly Haven `terlenka` and `bi_stretch` are matte wovens. `scuba_suede`
says "low sheen" in its own description, so it's wrong for a shiny leotard. Tricot is roughly 11–16
wales per cm [mine, typical gauge], a loop pitch of about 0.6–0.9 mm. That is about one texel at
2048 on a body-sized garment, so a scan's weave wouldn't read. The look of shiny stretch nylon comes
from roughness and soft folds; a fine procedural knit or `crepe_satin`'s faint grain is enough
under that. ShareTextures and cgbookcase (also CC0) give their fabrics generic names, and neither
labels any nylon, satin or silk. In close-ups of Poly Haven's renders, `bi_stretch` has the most
even surface (a faint vertical grain), `terlenka` shows a twill diagonal, `crepe_satin` a pebble,
and `scuba_suede` a nap. The user and I picked `bi_stretch`, with our own roughness. Measured: its
height scaled to a 1.2° mean slope at scan resolution (0.129 mm/px) falls to 0.19° once box-filtered
to 2,700 texels/m (0.37 mm, my estimate of the leotard's density). Its roughness and tone deviations
keep about 35% of their spread. So a fine scan's look at game density is set by the roughness value
you pick, not by the scan.
- Evidence: Poly Haven API tags and descriptions, ambientCG API v2 (searched 2026-11-22); contact sheet in the session scratchpad
- Status: folded into the skill's references/texturing.md ("Sources") (2026-11-24); its conclusion that roughness alone sets the look is superseded by the fabric-scan entry of 2026-11-23

### 2026-11-22 · Textures · Poliigon textures can't go in a mod, even baked or free ones
The user made a Poliigon account and asked whether its textures beat the CC0 picks. Poliigon has
the closest matches (a pink ribbed knit for leg warmers, several terry cloths for sweatbands,
pebbled white leathers), but its licence page answers "game mods, game maps or game add-ons" with
not allowed. Its rule against redistribution counts baked textures, and it covers every licence,
the free one included. Use only CC0 sources (Poly Haven, ambientCG) for anything that ends up in a
pak. Poliigon previews are fine for looking at.
- Evidence: Poliigon Help Center, "Asset Use & Licensing" (help.poliigon.com, article 8749749), read 2026-11-22
- Status: folded into the skill's references/texturing.md ("Sources") (2026-11-24)

### 2026-11-22 · Reference · Shadowheart's camp clothes as a model for skin-tight, shiny cloth
The user named them as the material model for the aerobics leotard. For Body Type 1 they're two visuals:
- **Top:** `HUM_F_CLT_Camp_Shar_Body`, 2,846 triangles, `CHAR_BASE_VT`. It masks only `Underwear_Bra` and
  `Nipple Covers`.
- **Leggings:** `HUM_F_ARM_Robe_Shar_Pants_A`, 1,616 triangles, `CHAR_BASE_VertCut_VT`. They mask
  `Thighs`, `knees`, `shins` and the underwear set.

Both are leather-look cloth on the leather dye channels, each with a 1024 virtual-texture set
(875 texels/m on the leggings, about 1,490 on the top) [measured]:
- **Gloss:** the leggings' main region (`Leather_Secondary`, 69% of texels) has roughness 0.57 ± 0.02.
  The top's main leather (`Leather_Primary`) is 0.46 ± 0.07. Its default dye is near-black (linear 0.12),
  and a dark colour shows highlights more.
- **Folds** (`nm_bands.py`, 3 mm band):
  - leggings front: 3.9° mean, 6.9° at p90, heights ±1.5 mm, 72 mm apart
  - leggings back: 4.0° mean, 9.0° at p90, −2.3/+2.1 mm, 88 mm apart

  That's about half the Dolphin Shorts' front (8.3° / 15.9°). The weave band holds a 4.8° leather grain.
- **Fit:** the leggings sit 2.9 mm off the skin (median) at the hips and seat, and 5 mm on the thighs and
  shins, with the body masked under them.
- Evidence: renders and the comparison in `reference/game/vanilla/shadowheart-camp/review/` (local);
  extraction method below
- Status: folded into docs/third-party-mod-study.md ("Skin-tight, shiny cloth") (2026-11-24)

### 2026-11-22 · Tooling · Extracting a vanilla garment's virtual textures; reading the body's hide codes
- **Page files.** A VT material's `GTexFileName` hash names both its tile set
  (`Albedo_Normal_Physical_<first hex>.gts`) and its page file
  (`Albedo_Normal_Physical_<first hex>_<hash>.gtp` in VirtualTextures.pak). Extract those two files.
- **Layers.** The companion-promo `read_vt.ps1` method then writes layers 0–2: BM, `bg3-ag` NM, and PM
  (R metal, G roughness).
- **The dye mask** is an ordinary DDS in Textures.pak.
- **Hide codes in Blender.** `color_attributes[0].data[i].color[1] * 255` on the imported HUM_F body
  didn't give its hide codes: it matched only 664 of the 2,321 faces it should have. Reading `COLOR_0`
  from the body's glTF and matching vertices by position did.
- Evidence: `reference/game/vanilla/shadowheart-camp/read_vt.ps1` (local)
- Status: folded into docs/outfit-art-workflow.md §4 ("A vanilla garment's virtual textures"); the skill's references/failure-modes.md (2026-11-24); the hide-code note is corrected there: the codes read correctly by corner index within ±2.5 (checked 2026-11-24)

### 2026-11-22 · Reference · Work from the original file, composited on white
An image pasted into the chat can arrive downscaled: the aerobics sheet came through at 1125 × 633, and
its original is 1672 × 941. Ask for the original file before measuring anything. That sheet is also
RGBA with junk colour under its transparent pixels, so crops read as noise until they're composited
onto white first. Check the PNG's text chunks while you have it open, since generator metadata must not
ship (this one has none).
- Evidence: `projects/aerobics/review/stage1-plan.md` §1; original kept in `temp/aerobics/`
- Status: folded into the skill's references/reference-matching.md §1 (2026-11-24)

### 2026-11-22 · Working with the user · A version they're unhappy with is discarded whole
The user wasn't happy with the Neon leotard and chose to discard all of Neon (leotard, leggings, bundle,
its four scripts and the workbench scene), build outputs and backups included, rather than archive it.
They kept the reference images (`leotard.zip`) for a possible redo. Deleting it broke the skill's and the
docs' pointers to Neon's scripts as worked examples (weight transfer by hand, saving a body-free source
blend, the preview material). The method had to be written into the skill instead. Write a general
technique into the skill or a library, and use an outfit's own script only as evidence.
- Evidence: [validation.md, "Neon campwear discarded"](validation.md#neon-campwear-discarded-2026-11-22);
  last Neon version in commit 8aba284
- Status: folded into the skill's SKILL.md ("Working with the user") (2026-11-24)

### 2026-11-22 · Modelling · Lacing squeezed harder than its hardware crowds the hooks
A refit that squeezes a lacing more than it scales the hooks leaves the laces no room round them. The
halfling's lacing came out 0.57 of Body Type 1's height (61.7 against 107.7 mm), while her hooks, one scale
per piece, came out 0.90. Her bow loops and lace ends sat down on the top hooks: 350 hook-against-lace pairs at
rest, against the gnome's 100. Compare the hardware's scale with the lacing's in each direction after a refit,
and expect the top hooks, under the bow, to crowd first.
- Evidence: `projects/dorothy/review/halfling-plan.md` §15; `review/halfling/stageF-lacing.png`
- Status: folded into the skill's references/other-bodies.md (§3, "Bands, rows and crowding") (2026-11-22)

### 2026-11-22 · Tooling · Clear a lace off a hook square to the lace, moving whole cross-sections
Lifting every crossing lace outward fails where the lace is caught under a hook's tip, as laces are meant to
be: it lifts the lace up into the tip. On the halfling the lace centres went from 1.6-2.6 mm above the facing
to 4.0-5.1, and 138 faces still crossed. What cleared her lace-ups was moving the lace ring by ring (whole
cross-sections, so the tube keeps its shape), from the centre of the hook part it crosses (post, tip or
washer) toward the span's nearest point, square to the span, never into the upper. Work from the span, not
the ring centres: a 6.4 mm span ran through a tip front to back while both its rings stood 2.5 mm clear.
Dead ends: sliding the hooks (no move within 3 mm along and 3 mm out clears), pushing away from the nearest
surface (it pointed along the span), and re-seating the laces where Body Type 1 has them (558 lace pairs).
- Evidence: `tools/clear_dorothy_lacing.py` (step 3); `projects/dorothy/review/halfling-plan.md` §15
- Status: folded into the skill's references/other-bodies.md (§4, "Clear crowded hardware and laces") and
  references/failure-modes.md (2026-11-22)

### 2026-11-22 · Tooling · Part a shell grazing itself across the plane; relaxing moves too much
A refit can leave a shell piece grazing itself by a fraction of a millimetre. The halfling's right heel tab
had one side-wall triangle 0.14 mm through the tab's back face. Relaxing it toward its neighbours, as for a
folded lace, moved a vertex 1.85 mm. Moving the stray vertices just across the other face's plane cleared it
with 3 vertices and 0.46 mm at most.
- Evidence: `tools/clear_dorothy_lacing.py` (step 0)
- Status: folded into the skill's references/other-bodies.md (§4, "Clear crowded hardware and laces") (2026-11-22)

### 2026-11-22 · Cloth · A collider sweep isn't smooth: judge the ends, and look at the resting tails
The halfling's deltoid stands 6.6 mm out of her fitted shoulder sphere, under the 8 mm rule, and her raised arm
took the shoulder tails 3.0 mm in (4 vertices, 5 frames). Growing the sphere did not improve things step by
step:
- +1.5 and +2.6 mm cleared the side raise but sent one vertex 5.3 mm into the bent arm.
- +3.6 mm cleared every move, but the tails' ends flicked out from the arm at rest (p95 23.4 mm off the skin,
  against 11.5).

Blender's cloth jumps between sizes, so compare the clean ends of a sweep and weigh the resting look, which
players see most, against a brief dip. Here the default is as fitted, with the grown set kept for stage G.
- Evidence: `projects/dorothy/review/halfling-plan.md` §14; `review/halfling/stageE-shoulder-tails.png`
- Status: folded into the skill's references/other-bodies.md §7, references/skinning.md ("Cloth parts") and
  references/failure-modes.md (2026-11-22)

### 2026-11-22 · Cloth · A tail dropped on a fast-tapering thigh stretches its pin row; check edge lengths
Body Types 1 and 3 kept every thigh-tail edge within 0.2% through the drop, and the gnome within 0.91%. On the
halfling, 54 of 736 edges at the pin line changed by more than 0.2%, up to +6.8%, where the free part turns
away from the pinned part. That is at most 0.44 mm, so the UVs stay. Compare edge lengths before and after
every drop, as well as the stand-off. A larger stretch would need `retarget_dorothy_tail_uvs.py`.
- Evidence: `projects/dorothy/review/halfling-plan.md` §14
- Status: folded into the skill's references/other-bodies.md §7 and references/skinning.md ("Cloth parts") (2026-11-22)

### 2026-11-22 · Tooling · Arguments through `blender.cmd` can't hold `|`
`tools/bin/blender.cmd` hands its arguments to `cmd`, which reads `|` as a pipe even inside quotes. An argument
such as `sets=a|path|id` failed with "'C:' is not recognized". Use another separator (`~`) in script
arguments that go through the wrapper.
- Evidence: [measured] halfling stage E, a capsule-clearance script's `sets=` argument (2026-11-22)
- Status: folded into the skill's references/failure-modes.md ("Blender") (2026-11-22)

### 2026-11-22 · Skinning · Size a drape's blend from the body's deepest fold, not from rest
A trim that drapes over another piece (the corset's side lace over the belt) blends to that piece's weights
near it. The blend's reach has to cover how close the two come in the body's own loops. On the halfling the
sprint folds the waist until the corset's hem comes down onto the belt. With the gnome's 12 mm reach, the
lace's front ends crossed the belt in every sprint frame (up to 270 pairs, 5.7 mm) and in side-bend (107).
25 mm cleared both [mine]. 40 mm went too far and pulled the lace into her body (77 pairs, 3.5 mm). Try two
or three reaches against the loops, and check the far one against the body as well as the piece below.
- Evidence: `projects/dorothy/review/halfling-plan.md` §13; `tools/skin_dorothy_outfit.py` DRAPE_BLEND
- Status: folded into the skill's references/other-bodies.md §6 and references/failure-modes.md (2026-11-22)

### 2026-11-22 · Skinning · Pick the knee smoothing by how far the body's own loops bend the knee
The stockings' smoothing behind the knee is tuned per body. The halfling's walk bends the knee 90° (the
gnome's 73°), close to Body Type 3's run (95°), so she takes Body Type 3's 4 passes, not the gnome's 12. That
cut the skin showing behind the knee by 12–14% in walk, run and sprint, left and right together. The
stocking's folds in the crease rose about 10%, hidden there. Measure the body's deepest knee bend in each
loop first. Then start from the body whose bend is nearest.
- Evidence: `projects/dorothy/review/halfling-plan.md` §9 (her loops), §13; the skill's
  `references/skinning.md` ("Smoothing tuned on one body is not tuned for another")
- Status: folded into the skill's references/other-bodies.md §6 ("Re-tune smoothing per body") (2026-11-22)

### 2026-11-22 · Tooling · Aim review close-ups at the crossing the check reports, from where it can be seen
A front view of the halfling's sprint showed no difference between the 12 and 25 mm lace blends. The
crossings were at the lace's front ends, under the corset's hem. A close-up aimed at the check's reported
position, looking up from below, showed the belt cutting through the lace. Pick before | after frames by the measure for the side the camera shows. The run
frame with the most skin showing in total bared the right knee, and the left-knee shot showed nothing.
- Evidence: `projects/dorothy/review/halfling/stageD-changes.png`
- Status: folded into the skill's references/other-bodies.md §5 (2026-11-22)

### 2026-11-22 · Tooling · `skin_dorothy_outfit.py --only=` reads the sources it doesn't skin from their bound weights
Before, `--only=` failed with a KeyError on any piece whose rule reads another piece: a trim's shell, the
vest under a bow, the belt under the lace. Rules read sources from this run's results. Now a source missing
from the run is read from its bound vertex groups. On the halfling, `--only` on four such pieces gives the
full run's weights exactly, and Body Type 1's full run is unchanged.
- Evidence: `tools/skin_dorothy_outfit.py` (`Union`); `projects/dorothy/review/halfling-plan.md` §13
- Status: nothing to fold: a tool's option, recorded in `tools/skin_dorothy_outfit.py`'s docstring (2026-11-22)

### 2026-11-22 · Modelling · A neckline set by midline heights can miss the breast; check its cover per body
Mapping a neckline's heights down the front midline puts it where the sternum is. A breast's height against
the sternum differs by body. The gnome's nipple sits 10 mm lower than the midline map puts it, so her
neckline came out 25 mm above it (Body Type 1: 14.9). The halfling's sits 7.9 mm higher, which left 6 mm, under
the 8 mm cover test. Keying the front neckline to the body's own nipple (`create_dorothy_corset.py
--neck-by-breast`) gave her 13.9 mm. On each new body, measure the cover margin before choosing the rule.
- Evidence: `projects/dorothy/review/halfling-plan.md` §12; `projects/dorothy/review/gnome-plan.md` §11
- Status: folded into the skill's references/other-bodies.md (§3, "Rebuilding a designed piece") (2026-11-22)

### 2026-11-22 · Modelling · Clearance rays cast sideways miss an edge level with them
A trim that hangs over another piece (the corset's lace over the belt) keeps its gap by rays cast sideways
from the torso axis at each row's height. Where a row lands level with the piece's top edge, the ray grazes
over it. On the halfling a face then cut the belt's rim (9 pairs), and a vertex rested 0.1 mm on top of it.
Check crossings and nearest distances to surfaces facing up as well, and push out until both clear (6 rounds
of 0.5 mm; Body Types 1 and 3 and the gnome need 0).
- Evidence: `projects/dorothy/review/halfling-plan.md` §12
- Status: folded into the skill's references/other-bodies.md (§4, "Test clearance in every direction") (2026-11-22)

### 2026-11-22 · Tooling · Lift a rigid rider whole with `keep_layer_clear.py --rigid=`
After the refit, one of the halfling's studs touched the vest (6 face pairs at 0.0 mm). `--under=DOR_Vest
--over=DOR_Studs --rigid=DOR_Studs` moves each stud by its vertices' mean push, so its shape is kept, and
restores the Body Type 1 gaps (smallest −0.03 → 0.15 mm, rest check FAIL cleared).
- Evidence: `projects/dorothy/review/halfling-plan.md` §12
- Status: folded into the skill's references/other-bodies.md (Tools; §4) and `tools/keep_layer_clear.py`'s docstring (2026-11-22)

### 2026-11-22 · Modelling · Hardware that threads a ribbon takes the ribbon's scale, not the body's
One scale per piece, from the surface under it, suits hardware that sits on cloth: buttons, studs,
clips. A buckle threads a belt, and the refit keeps the belt's width. On a wider body the belt gets
longer, not taller, so the body's stretch oversizes the buckle. On the halfling it came out ×1.127
over a belt of Body Type 1's height, sank into it, and stood a third larger than her ×0.86 buttons.
The gnome's ×1.004 only hid this. Fix: set Body Type 1's buckle on the belt in the belt's own frame,
scaled by the belt's height ratio (`tools/layout_dorothy_fly.py --buckle-to-belt`; ×0.965, Body Type
1's 0.29 mm gap, 0 crossings).
- Evidence: `projects/dorothy/review/halfling-plan.md` §11
- Status: folded into the skill's references/other-bodies.md (§3, "Hardware") and references/failure-modes.md (2026-11-22)

### 2026-11-22 · Skinning · A boot's toe box inherits the seam ring's shin weight; check it per body
When a boot's height blend tops out below the body's feet-hide seam ring, the upper above it copies
the nearest visible skin. At the front that is the ring at the ankle, not the foot beneath. That
ring's shin share differs by body: gnome 0.52-0.58, halfling 0.70-0.73, while both hidden insteps are
at most 0.13. On the halfling, the toe box took 0.65-0.73 shin weight and rode into the sole in a
35-degree ankle flex (132 pairs); the gnome's boot in the same frame stayed clear. Scaling the copied
share to the gnome's tested 0.53 below the ring cleared it (2 pairs).
- How to compare: the bodies share a skeleton, so play each body's loops on the other's boots. That
  separates an animation cause from a weight cause in one run.
- Dead end: copying the hidden foot's own skin instead. It creases sharply under the lacing, and the
  laces crumple (self-crossings 822; 784-1096 even after smoothing the upper 8-14 mm).
- Evidence: `projects/dorothy/review/halfling-plan.md` §10; `tools/skin_dorothy_boots.py` `LEG_SCALE`
- Status: folded into the skill's references/other-bodies.md §6 and references/failure-modes.md (2026-11-22)

### 2026-11-22 · Tooling · In one-off scripts, mask hide regions with `skinlib.hidden_by_code`
The body's COLOR_0 green ×255 reads 151 and 184 in Blender for the feet and thighs regions (the docs
give 150.5 and 185), so a rounded exact match on 150 misses the feet. `color_srgb` gives other
numbers entirely. `skinlib.hidden_by_code` already matches within ±2.5; reuse it in throwaway render
or check scripts. A frame render that showed bare toes through the boots was this.
- Evidence: halfling stage B frame renders (664 faces masked by exact match, 3,390 within ±2.5)
- Status: folded into the skill's references/skinning.md ("Limit the source") and references/other-bodies.md §5 (2026-11-22)

### 2026-11-22 · Game data · Female halflings have the gnome's skeleton, with more girth
HFL_F's rest skeleton matches GNO_F's within 0.24 mm, joint for joint, so a fit that solved the
gnome's short legs carries to her as tool options. Her body differs from the gnome's in girth,
not height: hips 383 mm wide (gnome 318, Body Type 1 373), thighs 25% wider and closer together, the
bust further out. Larian's halfling camp shirt and trousers are the gnome's mesh and UVs, moved a
median 13-23 mm and widened 11-17%. Her mesh is only partly the shared base: 8,075 vertices, 71% of
UV positions shared with Body Type 1, but the body map still anchored 93.5% with `--bone-scale`.
- Evidence: `projects/dorothy/review/halfling-plan.md` §3-4
- Status: folded into docs/outfit-art-workflow.md ("Bodies fitted so far", "Gnome and halfling females") and the
  skill's references/other-bodies.md (the principles, §1) (2026-11-22)

### 2026-11-22 · Tooling · `tools/body_map.py` has no `--help`
Any arguments it doesn't parse fall back to the default HUM_F to HUM_FS map, which it rebuilds and
writes over the local copy. Read its docstring instead. The rebuilt copy gave the released numbers.
- Evidence: `projects/dorothy/review/halfling-plan.md` §8
- Status: folded into the skill's references/other-bodies.md (Tools) (2026-11-22); fixed 2026-11-22:
  `body_map.py` now takes exactly two extracted bodies and `--bone-scale`, and stops on anything else
  before writing (`tests/test_outfits.py`, `BodyReferenceToolTests`)

### 2026-11-22 · Working with the user · Say "female", not "women", for the bodies
The user's wording for the bodies an item fits: "female gnomes", "female half-orcs", not "gnome
women". Body Types 1 and 3 stay numbered. With each new race, the mod.io summary (250 characters)
needs a cut somewhere; plan the next race's wording when you write the current one.
- Evidence: the user, 2026-11-22; `projects/dorothy/publishing/modio-listing.md`, review questions 10-11
- Status: folded into the skill's references/release.md §2 (2026-11-22)

### 2026-11-22 · Toolkit and release · Read what's installed from the pak, not the profile
The profile entry for Derethee read 1.1.0.4 while the Mods-folder pak was still 1.1.0.3's Publish
Local: 1.1.0.4 had been synced but never published locally. Before saying which build the game
has, read the pak's own date and size, or its `meta.lsx`. Also, Publish Local's `meta.lsx`
`FileSize` is the previous pak's size, not the new one's.
- Evidence: `docs/validation.md`, "Derethee gnome female, 1.1.0.5"
- Status: folded into the skill's references/release.md §3 and references/failure-modes.md (2026-11-22)

### 2026-11-21 · Export · Clear every rest crossing at the stage that makes it, not at export
The export gate fails any face crossing another at rest (`check_garment`: "no self-intersecting faces"), even a
crossing a stage review accepted. The gnome's boots stage counted 262 crossing pairs in the lacing at rest, up to
1.9 mm, and judged them like the crossings Body Type 1's lacing has in motion. Stage F's export then stopped on
149 faces. Crossings in poses may stay if they look right. A refit stage's gate should be zero at rest, measured
on the item's pieces joined, as the exporter joins them.
- Evidence: `projects/dorothy/review/gnome-plan.md` §9 (stage B) and §14 (stage F)
- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit"), references/other-bodies.md §5
  and references/failure-modes.md (2026-11-22)

### 2026-11-21 · Modelling · Clearing crowded hardware and laces: move parts whole, carry, lift, relax
The order that cleared the gnome's squeezed lacing (149 faces to 0), moving as little as it could:
1. Rigid parts (hooks, washers) step out of the surface under them whole.
2. Laces near a moved part move with it, tapering.
3. Laces still crossing lift outward along the carrier's normal, tapering along the lace's edges. Measured in
   space, the taper also lifts the strand underneath.
4. A tube folded on itself in a tight bend is relaxed toward its neighbours' mean; lifting it only moves the
   fold.
5. A rigid part still piercing a slanted lace slides along its surface.
Pushing laces off each part along that part's own normal sent them into the next part. Weights, UVs and
topology stay; in motion every pose got better (crossing pairs 20,744 to 8,015).
- Evidence: `tools/clear_dorothy_lacing.py`; `projects/dorothy/review/gnome-plan.md` §14;
  `review/gnome/stageF-lacing.png`
- Status: folded into the skill's references/other-bodies.md (§4, "Clear crowded hardware and laces") (2026-11-22)

### 2026-11-21 · Cloth · Preview cloth in the body's own idles, not only a stand-in
Measure each body's idle arm angle from its game animation before trusting a stand-in pose. Body Type 1's
standing idle holds the upper arm 76-78 degrees below level and the preview's stand-in idle gives 76; the
gnome's neutral idle is 65-71 (the stand-in gives her 67). Her still idle holds the right hand on the hip,
with the upper arm 15-18 degrees below level, and no symmetric stand-in shows that. Held there, her right
shoulder tails lie along the top of the arm and the front one bunches at its end. None goes in. The
preview now takes `anim_idle=<dae>` as a static pose with shots of both shoulders.
- Evidence: [measured] `tools/anim_poses.py` world_pose on `*_Rig_DFLT_IDLE_Still_Peace_01` and
  `GNO_F_Rig_DFLT_IDLE_Neutral_Peace_01_Loop`; `projects/dorothy/review/gnome-plan.md` §13;
  `review/gnome/stageE-shoulder-tails.png`
- Status: folded into the skill's references/other-bodies.md §7, references/skinning.md ("Cloth parts") and
  docs/outfit-art-workflow.md ("Gnome and halfling females") (2026-11-22)

### 2026-11-21 · Cloth · Vanilla collider sets don't scale with the body; re-drop skinned cloth shapes per body
The gnome's vanilla set has the same 0.15 m chest sphere as Body Type 1's, on a body 0.68 as tall, and a
110 mm knee capsule on a 47 mm knee. Her thigh tails sit 17-24 mm inside her vanilla leg capsules (Body Type
1: 34-44), so tails that hug a leg still can't be cloth on her and ship skinned in the dropped shape. Drop
them again on each body and measure first: Body Type 3's drop moved them up to 24 mm, the gnome's only
11 mm. The UV rule held: 725 of 736 tail edges stayed within 0.2%, and the 11 others sit on the pin line,
at most 0.05 mm longer.
- Evidence: [measured] `GNO_F_NKD_Body_ClothCollider` (9b7be97b-...); `projects/dorothy/review/gnome-plan.md`
  §13; Body Type 3 plan §15
- Status: folded into the skill's references/other-bodies.md §7 and docs/outfit-art-workflow.md ("Gnome and halfling
  females") (2026-11-22)

### 2026-11-21 · Skinning · A piece that drapes over another takes that piece's weights where it touches
A trim hung from one piece (the corset's side lace) that comes down over another (the belt) crosses it in
every bend if it keeps its own piece's weights: they sit on different bones (corset Chest/Spine2, belt
Spine2/Spine1). Blend by distance to what it hangs over, all theirs within 2 mm, all its own from 12 mm
[mine]. Measure the distance at the body's own positions, so a body where it never comes close keeps its
weights exactly. On the gnome, lace × belt in the bends went from up to 156 pairs (5.2 mm) to 0–3.
- Evidence: `tools/skin_dorothy_outfit.py` DRAPE_BLEND; Body Types 1 and 3 weights unchanged (30 pieces,
  0.000000); `projects/dorothy/review/gnome-plan.md` §12
- Status: folded into the skill's references/skinning.md ("Blend between kinds by distance") (2026-11-22)

### 2026-11-21 · Skinning · On a short torso the skin's weights change fast, so offset layers fold; smooth them
On the gnome (torso about 0.6 of Body Type 1's height), the vest's lower front folded on itself in
bend-forward (92 pairs) and side-bend (39), studs with it, and the corset's cup cord crossed its cups (up to
150 pairs). A garment 4 mm off the skin turns on a wider radius than the skin, so a steep weight change
folds it. Smoothing the vest's weights there (8 passes) and letting the cord follow the shell under it, as
on Body Type 3, cleared both.
- Evidence: `projects/dorothy/review/gnome-plan.md` §12
- Status: folded into the skill's references/other-bodies.md §6 (2026-11-22)

### 2026-11-21 · Skinning · The shoulder bows' knots read the vest at the back of the neck, not under each knot
`bow_weights` took one centre for both knots together, which lies at the back of the neck. So every knot
was Chest_M 0.95 while the vest under it is Scapula 0.67. That passed in game on Body Types 1 and 3. On the
gnome, her walk and run move the shoulder blades enough that the knots and loops sank up to 30 mm into her
shoulders. Per-side knot weights (as the thigh bows already do) are on for the gnome only, so the released
bodies keep their weights. Check a rigid part's single weight source against where the part actually sits.
- Evidence: `tools/skin_dorothy_outfit.py` KNOT_PER_SIDE; gnome walk-1.00 957 vertices inside before
- Status: folded into the skill's references/skinning.md ("Give one weight function to parts that meet") and
  references/failure-modes.md (2026-11-22)

### 2026-11-21 · Tooling · Test the body's own gait loops; synthetic poses miss shoulder and hip motion
The check's synthetic poses showed nothing wrong at the shoulder knots. The gnome's own walk, run and sprint
(`anim=`, every 0.1 s) showed knots 30 mm inside her shoulders. The pose check now also reports bare skin:
uncovered masked shin near the ankles (`shin_holes_mm2`) and skin coming through the stockings
(`skin_exposed_mm2`, back of the knee split out).
- Evidence: `tools/check_dorothy_outfit_poses.py`; `projects/dorothy/review/gnome-plan.md` §12
- Status: folded into the skill's references/skinning.md ("Test in poses") and references/other-bodies.md §6 (2026-11-22)

### 2026-11-21 · Modelling · On a short-waisted body, pieces that keep their size crowd the space between them
The gnome's front from the navel up is ×0.55–0.59 of Body Type 1's, but the belt (×0.96) and the
waistband (37.6 mm) keep their size. Rebuilt by the body's own heights, the corset's hem point sits
4.6 mm over the belt (Body Type 1: 16.9), and the side lace (its drop ×0.90) reaches past the belt's
top edge: the space from the hem to the belt at the side went 55 → 23 mm. So the lace drapes over the
belt there (troughs 1 mm off it). Before refitting, measure the vertical space between stacked pieces
on the new body, not just each piece's gap to the body.
- Evidence: [measured] `projects/dorothy/review/gnome-plan.md` §11
- Status: folded into the skill's references/other-bodies.md (§3, "Bands, rows and crowding") (2026-11-22)

### 2026-11-21 · Modelling · A strip between two rows must clear what tops out between them; solve bottom-up
The corset's lace places each row clear of the shorts and belt at the row's own height. On the gnome
the belt's top edge falls between the last two rows, and the straight strip between them crossed it
(122 face pairs). Dead end: pushing the upper row out as far as the belt reaches anywhere down to the
next row put it 14–18 mm off the skin (Body Type 1: 2.5–8). Instead, work bottom-up and move the
upper row only as far as the straight strip, at its troughs, needs to pass the edge: rows over the belt
at 2.6–12.5 mm, crossings 0. Body Types 1 and 3 rebuild unchanged.
- Evidence: [measured] `tools/create_dorothy_corset.py` (the lace rows), `gnome-plan.md` §11
- Status: folded into the skill's references/other-bodies.md (§3, "Bands, rows and crowding") and
  references/failure-modes.md (2026-11-22)

### 2026-11-21 · Modelling · A mirrored part on a body that isn't symmetric: test the mirror image too
The cup cords are laid on the left and mirrored (`ml.pair`), but the corset shell's right half is laid
on the body's own right side. On the gnome the mirrored right cord cut one cup face (4 pairs; none on
Body Types 1 and 3). The cord's lift test now checks its mirror image against the shell too and lifts
both where either cuts: 0.90 → 1.05 mm at most.
- Evidence: [measured] `tools/create_dorothy_corset.py` (`lay_cord`)
- Status: folded into the skill's references/other-bodies.md (§3, "Cover and symmetry on the new body") and
  references/failure-modes.md (2026-11-22)

### 2026-11-21 · Modelling · A hem that covers a masked region: test the gap itself, on the new body's own boundary
Each body's mask boundary is authored on its own, so a mapped hem doesn't keep its cover. The
gnome's shins mask ends 10–16 mm above the ankle at the front-inner and front-outer, and the
stocking hem covered it by 1.0 mm at rest (Body Type 1: 8.0). The check's seam cover, measured as
height along the shin, said −6.3 mm in her run. Measured directly (masked triangles whose normal ray
meets neither the stocking nor visible skin), the holes were at most 20 mm² in 6 of 135 frames, all
hidden by the flexed foot in renders. A 9 mm lowering cleared half of them and stretched the knit by
27%, so it was parked. Sample inside triangles, not just centroids: a hole along the bottom row hides
between centroids.
- Evidence: [measured] `projects/dorothy/review/gnome-plan.md` §10 "The stocking hem over her bare foot"
- Status: folded into the skill's references/other-bodies.md (§3, "Cover and symmetry on the new body") and references/skinning.md
  ("Test in poses") (2026-11-22)

### 2026-11-21 · Textures · Hardware sits on its baked shadow: refit the cloth under it at one scale
The shorts' base map has a shadow baked under each fly button. The gnome map stretches her front
unevenly (×0.55 mid-front, about 1.0 at the bottom), so even button gaps put them 3–15 mm off their
shadows: a dark blob showed between two buttons. Placing the buttons on their shadows over the
map's arc gave 17–34 mm gaps. The fix is to lay the rows under the fly at one scale (each column's
source arc mapped linearly), blended into the map's scale below the last button. Then each button
goes to its texture anchor and the gaps come out even. Check hardware against UV spots, not just
spacing.
- Evidence: [measured] gnome plan §10 "The waistband and fly"; `tools/layout_dorothy_fly.py`
- Status: folded into the skill's references/other-bodies.md (§3, "Bands, rows and crowding") and
  references/failure-modes.md (2026-11-22)

### 2026-11-21 · Modelling · On a smaller body, bands keep their size and the rows below give it back
Larian's gnome camp clothes keep torso bands, collars and cuffs at 0.9–1.1 of human size. The body
map shrank Derethee's waistband to 26.8 mm (Body Type 1: 44) under a belt and buckle that kept
their height, so the waistband button no longer fitted. Laid out again at the hardware's scale
(×0.852: 37.6 mm), with the rows below taking the difference, everything fitted. To find each
column, walk the quad grid: the next vertex down is the neighbour that shares no face with the last
edge. An angle-based walk missed 66 seat vertices.
- Evidence: [measured] gnome plan §10; `tools/layout_dorothy_fly.py`
- Status: folded into the skill's references/other-bodies.md (§3, "Bands, rows and crowding") and
  references/failure-modes.md (2026-11-22)

### 2026-11-21 · Tooling · Refit failure modes at the centre line and in the crotch
Four new refit behaviours, from the gnome's lower clothes:
- **The crotch folds into slivers** under the clearance push (12 pairs). `--untangle`: the
  vertices of newly crossing faces move to their neighbours' centroid until nothing crosses.
- **Halves cross at the spine.** In the spine's groove the body normals point across the centre
  line, so the push carries each side over (belt, 24 pairs, 0.02 mm). `keep_sides` puts back any
  vertex beside the centre line that changed sides.
- **Off the mirror plane, mirrored UVs register as folds.** A vertex 0.02 mm off the plane joins the
  mirrored UV islands across it: 184 "folded" UV triangles in the check. Plane vertices now keep
  x = 0.
- **A piece sewn to two others** (belt loops on belt and shorts) needs both as carriers, blended
  softly by distance (1 mm). One carrier crossed the other piece (34 pairs); a hard switch folded the
  loops (17–19).
- Evidence: [measured] gnome plan §10; `tools/refit_to_body.py` (`untangle`, `keep_sides`, `CARRY_BLEND`)
- Status: folded into the skill's references/other-bodies.md §4 and references/failure-modes.md (2026-11-22)

### 2026-11-21 · Tooling · Check false positives on new bodies: quads, far faces, fixed heights
Three check fixes from the gnome. Each leaves Body Types 1 and 3's results unchanged.
- `check_garment.py` tested self-intersection on quads. A twisted quad's own split can cross a
  surface the exported triangles don't, so it now tests loop triangles.
- The outfit check's "inside the body" took the nearest visible face at any distance. On short
  shins the foot's faces come within 5 cm of the calf, so it now requires the vertex to lie over
  the face.
- A fixed height can't pick out a ring that tilts on another body. The stocking's fold ring is now
  the ring next to its open edge.
- Evidence: [measured] gnome plan §10 "Rest check"
- Status: folded into the skill's references/other-bodies.md §5 and references/failure-modes.md (2026-11-22)

### 2026-11-21 · Skinning · A gnome's ankle flexes up to 45° in her run; test boots with her loops
Her run flexes the ankle up 45° (33° in 0.1 s frames), her sprint 32°, against 19° in Body Type 1's
run. The pose check's synthetic ankle bend stops at 25°. The lace-up's lacing crossed itself only
in her 27–33° frames (up to 548 pairs, 3 mm deep). `check_dorothy_boot_poses.py anims=tag:<dae>,…`
now poses the boots with a loop's frames.
- Evidence: [measured] `projects/dorothy/review/gnome-plan.md` §9 "Stage B results";
  `review/gnome/stageB-boot-poses.json`
- Status: folded into the skill's references/skinning.md ("Test in poses") and docs/outfit-art-workflow.md ("Bodies
  fitted so far") (2026-11-22)

### 2026-11-21 · Skinning · Parts that touch need the same weights
The lace-up's top hooks sit 0.4 mm from their washers. The refit already moves them as one solid
(rigid parts closer than 0.6 mm merge), but the skinning fitted each one's weights on its own. In
every ankle bend they crossed: 211 face pairs in her sprint. Averaging the weights within each
rigid group over 6 mm (`PAIR_SMOOTH`) brought that to 18. Global eyelet smoothing didn't help: it
traded the crossings for facings ones.
- Evidence: [measured] `tools/skin_dorothy_boots.py` `PAIR_SMOOTH`; gnome plan §9
- Status: folded into the skill's references/skinning.md ("Give one weight function to parts that meet") (2026-11-22)

### 2026-11-21 · Skinning · In a deep knee bend the thigh comes down onto a tall boot's collar
In her run and sprint (knee 140°), the back of the red boot's collar (0.16–0.17 m up) sat up to 8.9 mm
inside the back of her thigh. Her own thigh crosses her own calf in the same frames (41–43 face
pairs), so the contact comes from the animation. A different weighting of the boot wouldn't remove
it. Count the body's own thigh-on-calf crossing before blaming a collar's weights.
- Evidence: [measured] gnome plan §9 "Stage B results"; `review/gnome/stageB-red-boot-poses.json`
- Status: folded into the skill's references/other-bodies.md §6 ("Count the new body's own self-crossings") (2026-11-22)

### 2026-11-21 · Fitting · Shrunk boots need pushing off a foot that didn't shrink
A gnome's foot is as tall as Body Type 1's (the body's top along the foot: 21–60 mm on both), so
Larian's ×0.6 heights press a boot's instep and heel counter into it. Larian's gnome boots sit closer
to the foot but never in it. The fix is the clothes' clearance push applied to the upper after the
foot rule: keep the source gaps over the body and over the stockings, held at the sole's rim, with
the facings, laces and eyelets riding on the upper. Dead end: an open layer (a stocking that ends at
the ankle) reads as 30–40 mm deep below its edge. Count its gap only where a point lies over one of
its faces (offset within 25° of the face normal). A second dead end: carrying the lacing on the
unpushed upper and then applying the same push gave 386 and 310 lacing crossings at rest. Carried on
the pushed upper, it gave 107 and 100.
- Evidence: [measured] `projects/dorothy/review/gnome-plan.md` §9; `tools/refit_to_body.py`
  `keep_off`, `--foot-clear`
- Status: folded into the skill's references/other-bodies.md (§3, "Footwear") and references/failure-modes.md (2026-11-22)

### 2026-11-21 · Fitting · Scale a piece's hardware by one factor, not part by part
Scaling each rigid part by the shrink of the body under it gave the lace-up's eyelets ×0.73–1.24 and
the shorts' buttons ×0.76–1.03, and a buckle's frame (×0.94) and prong (×1.07) crossed in 44 face
pairs. Parts built alike should stay alike: give the piece the median of its parts' scales
(`--rigid-scale=piece`), and a ribbon one width ratio along its length.
- Evidence: [measured] `projects/dorothy/review/gnome-plan.md` §9
- Status: folded into the skill's references/other-bodies.md (§3, "Hardware"), SKILL.md ("Lessons that hold on every
  outfit") and references/failure-modes.md (2026-11-22)

### 2026-11-21 · Game data · Larian's gnome boots are about 0.6 as tall, soles included
Six vanilla boots (`ARM_Footwear_Leather_C/D/E`, `_Cloth_A`, `_Metal_A/C`), UV-matched between HUM_F and GNO_F:
every height band shrinks, near the ground (10–40 mm: ×0.5–0.8) as well as up the shaft (×0.55–0.75). The
shaft tops keep their share of the shin (0.73–0.88 on HUM_F, 0.79–0.89 on GNO_F), and the feet get about 12%
shorter. So the foot rule that kept Derethee's soles on Body Type 3 is wrong for gnomes. Kept at 66 mm, the
platform dwarfed a lace-up whose shaft followed her half-length shin: a clog, with its lacing squeezed from
90 mm to 29 mm.
- Evidence: [measured] `reference/game/vanilla/gnome-compare/`; `projects/dorothy/review/gnome-plan.md` §9
- Status: folded into docs/outfit-art-workflow.md ("Gnome and halfling females"), the skill's
  references/other-bodies.md (§3, "Footwear") and SKILL.md ("Lessons that hold on every outfit") (2026-11-22)

### 2026-11-21 · Skinning · Gnome women run with the knee bent to 140°
Her own loops bend the knee much further than Body Type 1's: run 140° (Body Type 1: 101°), sprint 142° (117°), walk
73° (66°). Her bind pose already bends it 10° (Body Type 1: 2°). Behind the knee is where Body Type 3's stockings
first showed skin, at 95°, so test a gnome fit with her run and sprint, not the human loops.
- Evidence: [measured] `python tools/anim_poses.py reference/game/anims/GNO_F_Rig_DFLT_LOCO_<loop>.dae GNO_F`;
  `projects/dorothy/review/gnome-plan.md` §8
- Status: folded into the skill's references/skinning.md ("Test in poses"), SKILL.md ("Lessons that hold on every
  outfit") and docs/outfit-art-workflow.md ("Bodies fitted so far") (2026-11-22)

### 2026-11-21 · Tooling · The public blender-skills set adds nothing for BG3 outfits
`arjun988/blender-skills` (MIT, 95 skills, commit 904f095) holds short guides for any game engine (Unreal,
Unity, Godot), written for driving a live Blender through MCP. Ours already cover what applies to clothing,
with measured BG3 rules. Several of its defaults are wrong here: OpenGL normals and ORM packing (BG3 has its own
NM and PM packing), soft pin falloff (the game's `COLOR_0` cloth pins are 0 or 1), AgX for material review (our
review renders use Standard). Its broad triggers (texture, UV, cloth, garment) would also compete with
`bg3-outfit-blender` in this repo. Not worth importing [mine].
- Evidence: read 2026-11-21: cloth-sim, uv-workflow, texture-workflow, rigging, character-artist, qa-review and
  `references/reference-image-match.md` in full, the rest skimmed
- Status: nothing to fold: the set has nothing to import; this entry is the record (2026-11-22)

### 2026-11-21 · Tooling · The body map's skeleton warp can't carry a body with shorter limbs
`tools/body_map.py` warps one body onto the other with each bone's rest-to-rest transform, which is rigid. Between
Body Types 1 and 3 that's close enough. Between Body Type 1 and the gnome it isn't: her shin is 48% as long, so
shin vertices bound to the knee land below the floor. The first map anchored 81.6% (Body Type 3: 92%), turned 446
triangles over (Body Type 3: 1), and sent Body Type 1's shin and ankle (y 0.10–0.25 m) onto the gnome's sole
(y 0.00–0.01). Fixed with `--bone-scale`: each bone's move also stretches along its segment, so its child joint
lands on the other body's. The gnome map then anchored 93.0% and turned 24 triangles (fingertips, toes, 6 slivers at
the crotch); 99.8% of faces lie within 1.3 mm of her surface. Off by default, so the released HUM_FS map reproduces.
- Evidence: [measured] `python tools/body_map.py HUM_F GNO_F [--bone-scale]`, 2026-11-21;
  `projects/dorothy/review/gnome-plan.md` §3, §8
- Status: folded into the skill's references/other-bodies.md §2 and references/failure-modes.md (2026-11-22)

### 2026-11-21 · Game data · The gnome female body is Body Type 1's base mesh; Larian's gnome camp clothes are refits
`GNO_F_NKD_Body_A` has Body Type 1's 8,044 welded vertices, 16,068 triangles, 82 bones and 12 hide codes, and 96%
of its UV positions. Larian's gnome camp shirt and trousers keep the human ones' triangles, UVs (100%) and
material, so one texture set serves both. Their small details move with the body: collars and cuffs on the
torso keep 0.9–1.1 of their size, and 30–39 mm details on the trouser legs shrink to 0.5–0.75 in every axis.
- Evidence: [measured] `reference/game/vanilla/gnome-compare/` (HUM_F/GNO_F_CLT_Shirt_A, _Pants_C);
  `projects/dorothy/review/gnome-plan.md` §3
- Status: folded into docs/outfit-art-workflow.md ("Bodies fitted so far", "Gnome and halfling females") and the
  skill's references/other-bodies.md §1 (2026-11-22)

### 2026-11-21 · Tooling · `reference --bodies` rewrites the bodies manifest with only the bodies named
`python outfit.py reference --bodies GNO_F` replaced `reference/game/bodies/manifest.json` with one GNO_F record;
the HUM_F record went. The extracts themselves stay. Name every body you need in one call, or treat the manifest
as the last call's record.
- Evidence: [measured] the manifest before and after, 2026-11-21
- Status: folded into docs/windows-workflow.md ("Fit and skin original art") (2026-11-22); fixed 2026-11-22:
  `--bodies` now merges into the manifest (`bg3outfits/reference.py`, `merge_body_records`); the local
  manifest was rebuilt from the six extracted bodies

### 2026-11-20 · Toolkit and release · The mod.io status call can hang; read the release from the Toolkit
`bg3_modio` status for Derethee sent no response for 30 minutes and was aborted, which blocked the session. The
mod.io ID and uploaded version are in the Toolkit workspace's `meta.lsx` (`PublishHandle`, Version64) and the
Mods-folder pak that Publish wrote, so take the release record from those. Leave the live file and visibility
as "not read" until the call works or the user checks the page.
- Evidence: `docs/validation.md`, "Derethee Body Type 3 text, 1.1.0.4"
- Status: folded into the skill's references/release.md §3 and references/failure-modes.md (2026-11-22)

### 2026-11-20 · Skinning · Test with the game's own run: the gait poses bend the knee too little
The pose check's walk and stride bend the knee 35° and 60°. BG3's female run loops bend it 95° (Body Type 3)
and 101° (Body Type 1); the sprint reaches 117° and the walk 66°. Derethee passed stride on Body Type 3, and the
user then saw skin through the stockings behind the knee when running. `tools/anim_poses.py` samples a vanilla
animation and poses the workbench rig with it; the outfit pose check and renders take `anim=` and `times=`.
- LSLib's DAE of an animation GR2 holds only the bone tracks (row-major local matrices). Blender's Collada import
  makes nothing from it. Take the hierarchy and bind pose from the body's reference glTF.
- The loops: `HUM_F_Rig_DFLT_LOCO_Run_F_Peace_01` (Shared), `HUM_FS_Rig_DFLT_LOCO_Run_F_Peace_01` (SharedDev),
  both in Models.pak; extracts in `reference/game/anims/`.
- Evidence: [measured] `python tools/anim_poses.py <dae> <BODY>`; the plan's §17
- Status: folded into the skill's `references/skinning.md` ("Test in poses"), `references/blender-recipes.md` §3a and SKILL.md stage 4, and `docs/outfit-art-workflow.md` ("Game animations for pose tests") (2026-11-20)

### 2026-11-20 · Game data · Body Type 3's knee mask stops further below the knee joint
The `knees` hide region ends 21 mm below the knee joint on Body Type 1 (mask top 0.542 m, joint 0.563) and 36 mm
below it on Body Type 3 (0.561, 0.597). More visible thigh skin lies in the band that folds when the knee bends,
so a stocking that hides the fold on Body Type 1 can let it through on Body Type 3.
- Evidence: [measured] COLOR_0 green 15 on each `*_NKD_Body_A.gltf`, and the bind pose's `Knee_L`
- Status: folded into `docs/outfit-art-workflow.md` ("Body Type 3 (HUM_FS) against HUM_F"), the skill's `references/other-bodies.md` §1 and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Toolkit and release · Publish leaves its build in the workspace and the Mods folder
Pressing Publish (to mod.io) works like Publish Local: it adds one to the build number, writes the pak to the
Mods folder, and writes the new Version64 and the mod.io ID (`PublishHandle`) into the workspace's `meta.lsx`.
The next sync keeps the handle and takes the version from the build. Read the handle from that file, and back up
the Mods pak before the next Publish Local replaces it.
- Evidence: `docs/validation.md`, "Derethee on mod.io, 1.0.0.31"
- Status: folded into the skill's `references/release.md` §3 and `references/failure-modes.md`, and `docs/windows-workflow.md` ("Release on mod.io", step 7) (2026-11-20)

### 2026-11-20 · Builder · Bodies that read one texture must share its DDS
The builder converted and shipped textures once per body, even when every body read the same file. Derethee's
first two-body build was 110 MB. Bodies that resolve to the same texture file now share one DDS and one
TextureBank entry, named after the first body in `RACES` order, so the first body's names and IDs don't
change. The pak is 59.2 MB; a second body costs only its GR2s.
- Evidence: the plan's §16; `bg3outfits/assets.py` `shared_textures`; the unit test
  `test_bodies_that_read_one_texture_share_its_dds_and_resource`; the smoke test's 19 → 15 files
- Status: folded into `docs/windows-workflow.md` ("Paint textures"), the skill's SKILL.md ("Limits of this pipeline") and `references/other-bodies.md` §8 (2026-11-20)

### 2026-11-20 · Export · Compare UVs across bodies per triangle, not per vertex
The glTF exporter orders vertices differently for each body, so comparing UV arrays index by index reports
false moves. Compare each triangle's three UV corners as a set: Derethee's Body Type 3 meshes match except 6
triangles per mesh, n-gons split along the other diagonal with the same corners and area.
- Evidence: the plan's §16, "No UV moved"
- Status: folded into the skill's `references/uv-layout.md`, `references/other-bodies.md` §8 and SKILL.md stage 7 (2026-11-20)

### 2026-11-20 · Export · A re-export differs only in tangents; keep the committed file
Re-exporting an unchanged Body Type 1 mesh changed its md5. Only TANGENT differed, by 1e-4 at most (solver
noise). Restore the committed GLB so a release's mesh stays byte for byte what was tested in game.
- Evidence: the plan's §16, "Body Type 1 is untouched"
- Status: folded into the skill's SKILL.md stage 7 and `references/other-bodies.md` §8 (2026-11-20)

### 2026-11-20 · Builder · A build overwrites dist's pak under the old version
`outfit.py build` writes the bundle's pak to `dist/` under the manifest's version, so building new work before
raising the version leaves a pak named like the release but holding untested content. It's harmless while
nothing leaves the repo, and the release rebuilds from its commit. Raise the version before any sync or deploy.
- Evidence: the plan's §16, "Not yet"
- Status: folded into the skill's SKILL.md stage 8, `references/release.md` §3 and `references/failure-modes.md`, and `docs/outfit-art-workflow.md` §6 (2026-11-20)

### 2026-11-20 · Cloth · A round collider can't follow a bulging deltoid; set its size from the moving arm
Fitted capsules are circles. Where a muscle bulges out of the circle, it moves through cloth resting on it as
the arm moves. Body Type 3's deltoid stood 11.6 mm out of its fitted shoulder sphere (Body Type 1's: 5.5), and
with the arms raised to the side the shoulder tails went 4.7 mm into the arm (Body Type 1: 1.4). Growing the
sphere fixes the move but lifts the resting tails off the arm. Sweep the size and look at both.
`fit_dorothy_colliders.py bulge_mm=` grows a joint sphere until no skin in its capsule's end tenth stands out
more than that. Body Type 1's set meets 6 mm as fitted. On Body Type 3, 8 mm (+3.6 mm) brought the raise to
0.9 mm, with the idle tails 11 mm off the skin (median) against 7.4 before.
- Evidence: body-type-2-plan.md §15; scratch sweep (shoulder sphere +0, +1.5, +3.6, +5.7 mm)
- Status: folded into the skill's `references/skinning.md` ("Cloth parts"), `references/other-bodies.md` §7 and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Cloth · One partial-ring slice fattens a fitted sphere
The collider fitter fits a circle per slice. A slice that holds only part of the limb's ring fits a wider circle:
Body Type 3's forearm had one slice of 67 mm among 49–53. The fitter now drops slices more than 4 mm and 3× the
median off the radius line [mine]. Body Type 1 has none, so its shipped sets refit identically (checked).
- Evidence: `tools/fit_dorothy_colliders.py` (`dropped_mm` in its report)
- Status: folded into the skill's `references/skinning.md` ("Cloth parts") (2026-11-20)

### 2026-11-20 · Cloth · The thigh tails hang free of the leg capsules; their shape is the pin and gravity
Under the hanging thigh tails, the fitted leg capsules sit 4–17 mm inside the stocking, and no tail vertex comes
within 4 mm of one, on either body. So the drop's shape comes from the pinned root and gravity. A body whose
thigh tapers more below the bow hangs the tails further off the leg: Body Type 3's settled tails stand off the
stocking by 25.7 mm median and 62 mm at most, against Body Type 1's 16.8 and 39.7. The drop is settled at 150
frames on both bodies (300 frames gives the same; dropping Body Type 1's shipped tails again moves them 5 mm),
and rerunning it on `dorothy-pre-thighskin.blend` reproduces 1.0.0.12's numbers exactly. The drop keeps the
tails' edge lengths within 0.2%, so their UVs need no re-spacing.
- Evidence: body-type-2-plan.md §15
- Status: folded into the skill's `references/skinning.md` ("Cloth parts") and `references/other-bodies.md` §7 (2026-11-20)

### 2026-11-20 · Cloth · Dead end: dropping the tails against the stocking mesh
Colliding the thigh tails with the stocking mesh itself (2 mm distance), instead of round capsules, held them
6–9 mm off the stocking even beside the pin. That's a solver artefact, not a resting shape, and it hung them
further out than the capsules did on both bodies. `bake_dorothy_thigh_tails.py collide=stocking` keeps the
option, but don't use it for shipped shapes.
- Evidence: body-type-2-plan.md §15
- Status: folded into the skill's `references/skinning.md` ("Cloth parts") (2026-11-20)

### 2026-11-20 · Skinning · On another body, read every skinning rule at the same place, not the same height
A skin script's zones and blends (smoothing zones, bow-tail blends, the frill's blend off the shorts) were tuned
on Body Type 1. On Body Type 3, test each garment rule at the Body Type 1 rest position of the same vertex (the
refit keeps the mesh), and each body rule at the Body Type 1 point of the same skin spot (through the body map).
Copy the weights themselves from the new body at its own positions. The rules read at Body Type 1's heights did
worse: stride 88 shorts crossings against 9, kneel 454 against 277, and 4 new vest crossings in the arm poses.
Body Type 1 then weights exactly as before (largest difference 0.000000).
- Evidence: `projects/dorothy/review/body-type-2-plan.md` §14; `tools/skin_dorothy_outfit.py --body`
- Status: folded into the skill's `references/other-bodies.md` §6 (2026-11-20)

### 2026-11-20 · Modelling · A refit can pinch a bridging seam; check a piece's gap to its own other half
On Body Type 3's fuller thighs the refit squeezed the shorts' leg panels beside the crotch seam toward the
midline. The tightest gap between the halves fell from 4.17 mm to 0.30, while the skin stayed 5 mm or more away,
and the panels crossed each other in pelvis-twist and contrapposto. `tools/keep_layer_clear.py --halves` pushes
the halves apart to their Body Type 1 gap, up to 4 mm [mine]. Crossings went from 86 to 51 and from 58 to 27, and
the deepest from 1.2 mm to 0.67. The rest is weights (next entry). The cost: the lace frill moved 0.9 mm closer
to the inner thigh (2.57 to 1.66 mm; 2.49 on Body Type 1), with no new crossing in any pose.
- Evidence: plan §14; `stageD-poses.json`
- Status: folded into the skill's `references/other-bodies.md` §4, `references/modelling.md` (pitfalls) and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Skinning · Dead end: Body Type 1's weights in a bridging zone on Body Type 3
Body Type 3's skin under the crotch carries less Root_M (0.16–0.43 at the seam, against 0.39–0.63). Copying
Body Type 1's tested garment weights into the crotch zone cleared the pelvis poses, but walk, stride and sit then
pushed the body 2–17 mm through the shorts and lace. Smoothing harder (20 or 40 passes) changed almost
nothing. Weights must come from the body that's wearing the piece. The crotch residue stays: 0.67 mm at most,
between thighs that meet on this body.
- Evidence: plan §14 (trials tc, tz, r20, r40)
- Status: folded into the skill's `references/other-bodies.md` §6 (2026-11-20)

### 2026-11-20 · Skinning · A trim over a steep weight change should follow its shell
The corset's cup-seam cord copied the skin at its own points. Under Body Type 3's fuller bust, its nearest skin
points and the shell's carry different weights, so the cord crossed the shell in bend-forward-36 (76 pairs).
Following the shell's weights instead (as the shorts' and vest's trims do) brought that to 4 pairs, 0.48 mm deep.
Body Type 1's released weights were left alone.
- Evidence: plan §14; `TRIM_FOLLOWS_SHELL` in `tools/skin_dorothy_outfit.py`
- Status: folded into the skill's `references/skinning.md` (the v2 redo list) and `references/other-bodies.md` §6 (2026-11-20)

### 2026-11-20 · Tooling · `bpy.data.libraries.load` fills the list you hand it
`into.objects = names` replaces the elements of `names` in place with the loaded objects, so code that later
looks things up by those names finds nothing, and fails silently. Pass a copy: `into.objects = list(names)`. The
Body Type 3 pose renders aimed at Body Type 1's points until this was fixed.
- Evidence: `tools/render_dorothy_poses.py`
- Status: folded into the skill's `references/blender-recipes.md` §6 and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Skinning · Count the body's own self-crossings in the pose check
`check_dorothy_outfit_poses.py` now reports the visible body's self-crossings per pose. Body Type 3's toes cross
at rest (54 pairs), its fingers in arms-forward-90, and its front hip crease in sit, crouch and kneel (158 against
Body Type 1's 96 in sit). That's the body's residue, not the clothes'. It separates "the clothes got worse" from
"this body folds more".
- Evidence: `stageD-poses.json`, `stageD-poses-bt1.json`
- Status: folded into the skill's `references/skinning.md` ("Test in poses", step 3) and `references/other-bodies.md` §6 (2026-11-20)

### 2026-11-20 · Modelling · Lay a designed piece out again on a new body; don't carry it
The vertex map follows Larian's reshaping of the body, and in the chest that reshaping moves the inner breast
out: a line 60 mm out on Body Type 1 lands 101 mm out at Body Type 3's bust. Carried, the corset's cup seam
bent into an arch, and the cleavage panel came to lie over the breast and hid its form. A piece built by rules
(a create script) should be rebuilt on the new body by those rules:
- heights through a height map read off the vertex map down the midline
- widths as fractions of the new body's own section
- the garment's own sizes kept
- the mesh kept identical (`--keep-mesh`), so one texture set serves

Fitted cloth can stay carried. Check first that the Body Type 1 piece still rebuilds exactly from its script
(Dorothy's corset: 0.0000 mm). After the rebuild, push the layers above clear of it (`tools/keep_layer_clear.py`).
- Evidence: `projects/dorothy/review/body-type-2-plan.md` §13; `tools/create_dorothy_corset.py --body`
- Status: folded into the skill's `references/other-bodies.md` §3 and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Working with the user · Review against the body's form, not just "no hollow"
The user judges a garment by the form it should show ("this is where the breasts are, so that area needs to
show that form"). Slices and a dip map found no hollow, yet the cloth was wrong: it bridged the breast at
7–17 mm instead of following it at the cup's 5 mm. Measure what the cloth does over the body part under it,
at its design offset, as well as its own curvature.
- Evidence: `projects/dorothy/review/body-type-2-plan.md` §13
- Status: folded into the skill's SKILL.md ("Working with the user") and `references/other-bodies.md` §5 (2026-11-20)

### 2026-11-20 · Modelling · Hardware: lift groups away from the surface under them; let the cloth give
Three fixes in `tools/refit_to_body.py`, found when the clearance push changed the cloth under the hardware:
- **Direction.** The mean of a closed part's own vertex normals is close to zero, so lifting along it is
  noise: a garter clip plate went 1 mm into its own button. Lift (and floor) along the normal of the
  nearest surface under the part instead, turned to the part's side (`away_from`).
- **Groups.** Lift a rotation group as one solid, so a clip and its button stay together.
- **Floors from vertices above only.** A vertex beside a strap's edge reads as "under" the strap without
  crossing it. The buckle's floor asked for 7.4 mm and moved it 1.5 mm. Crossings are the lift's job.
- **Cloth gives.** A clip whose bar is inside the strap folded over it can't move out. Press the stocking in
  under it instead: 0.31 mm over 19 vertices brought the clip from 0.02 mm back to 0.30 mm over the welt
  (Body Type 1: 0.34).
- Evidence: `projects/dorothy/review/body-type-2-plan.md` §12
- Status: folded into the skill's `references/other-bodies.md` §3 and `references/modelling.md` (pitfalls) (2026-11-20)

### 2026-11-20 · Modelling · A smoothed field undershoots bulges: push it back out, defined on the body
A Gaussian mean of displacements undershoots a peak. On Body Type 3's bigger trapezius, deltoid and the side
of the breast, the corset cups came to 1.0 mm off the skin (5.0 on Body Type 1), the vest's shoulder 1.0
(5.0) and the shoulder bow tails 1.0 (2.3) [measured]. That is where the shoulder moves most, so it would clip.
The fix pushes the field out where a cloth vertex lost gap against its own Body Type 1 gap, never in.
- What worked: deficit vectors (along the body normal) averaged onto the target body's vertices, and every
  point of every piece moves by the value at its own nearest body point, over a few passes. Layers over one
  spot move together.
- Dead end 1: each point pushed along the normal at its own nearest point, with a lift_clear taper. The
  normals part in the crotch, and the shorts and frill folded (92 and 41 crossing pairs).
- Dead end 2: a Gaussian mean taken at each point itself. Close layers drifted apart: the shorts came to
  0.68 mm over the frill (1.55), and a stocking rose under its garter clip.
- Result: cups 4.82 mm, vest shoulder 4.64, and the lower clothes back to Body Type 1's gaps.
- Evidence: plan §12; `review/body-type-2/stageC2-measures.json`, `stageC1-measures.json`
- Status: folded into the skill's `references/other-bodies.md` §4 and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Modelling · Exact carry copies the target body's own stretch behind the knee
Body Type 3's knee is 33.6 mm higher than Body Type 1's, but its skin takes up most of that in two vertex
rows behind the knee: those body edges run from ×0.36 to ×3.5 [measured]. A garment carried exactly
(nearest point plus offset) inherits it. The stocking's rows there rose 18, 6, then 31 mm, with edges from
×0.35 to ×3.5. The field smoothed in space (σ 8 mm) spreads it over four rows, ×0.89 to ×1.9, with the same
clearance. When a refit looks oddly different from an earlier one in one spot, compare its edge stretch with
the body map's own edges there before blaming the newer method.
- Evidence: `projects/dorothy/review/body-type-2-plan.md` §11, "Behind the knee"
- Status: folded into the skill's `references/other-bodies.md` §5 (2026-11-20)

### 2026-11-20 · Modelling · After smoothing, put back the smallest gaps, and keep mirrored halves mirrored
Two fixes the smoothed refit field needed (`tools/refit_to_body.py`):
- **Gap floors.** Smoothing brought some layers much closer than on Body Type 1: the stocking to 0.08 mm
  off the ankle (0.72), a button to 0.04 mm over the placket (0.25), a garter clip to 0.04 mm over the welt
  (0.34). Each piece now keeps at least its smallest Body Type 1 gap (1 mm at most [mine]). Cloth is pushed
  out with a spatial taper, and hardware as a whole part. A part threaded through or wrapped by a piece on
  Body Type 1 takes no floor from it: measured against the strap folded over its bar, a garter clip asked
  for 7.6 mm and drove its plate into its own button.
- **Symmetry.** The checker treats an edge on x = 0 as a mirror seam only if both ends are within 0.01 mm
  of the plane. Refitted vertices on the corset, vest and shorts seams drifted off it, the halves joined
  into one UV island, and the garment check failed with 8,024 "folded" triangles. A mirror-symmetric field
  (average each point with its mirror point's value, mirrored) keeps them on the plane. Weld vertices
  within 1 µm, not 0.1 µm: the belt's halves meet at copies 0.26 µm apart, and solver noise swapped them
  across the plane (9 crossing pairs).
- Evidence: [measured] refit OUT lines, `projects/dorothy/review/body-type-2/stageC1-refit.json`, `stageC1-rest-check.json`
- Status: folded into the skill's `references/other-bodies.md` §4 and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Modelling · Refit clothes with one field smoothed in space, not exact offsets
The self-crossings in the refitted clothes (entry below) were not the field's fault alone. Blender's
Surface Deform, bound to the map's Body Type 1 surface, folded the shorts the same way (137 pairs). Forcing
every vertex back to its exact Body Type 1 offset off the skin brought the folds back too (115). The cause:
where the body's closest point jumps (the crotch, under the bust), a shell and the facing 1.5 mm inside
it can't both keep their exact offset. What works (`tools/refit_to_body.py --spatial=DOR_Garment:0.008`):
- Smooth the displacement in 3D across every piece of the item at once. Each vertex takes the Gaussian
  mean of the displacements within 3σ. Rigid pieces read the field but don't add to it.
- At σ 8 mm [mine], self-crossings drop from shorts 119 / corset 203 / vest 138 / frill 25 / belt 14 to
  8 / 14 / 4 / 0 / 0. Clearance changes by 1–2 mm at most, and nothing goes inside the body. 6 mm left
  the corset at 40; 10 mm moved the frill's clearance 2 mm.
- What's left is thin layers lying on their own piece: the shorts' placket, the corset's cup cords, the
  vest's facings. They ride the rest of their piece (`--layers`), as boot facings ride the upper. Hardware
  rides the piece it sits on (`--carriers`).
- Evidence: [measured] scratchpad experiments 2026-11-20 (`try_sdef.py`, `try_field.py`); `projects/dorothy/review/body-type-2/stageC1-refit.json`
- Status: folded into the skill's `references/other-bodies.md` §4 and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Modelling · Keeping a strap's width: weld its seams, find "across" from the quad grid
Hardware keeps its size, so a strap threaded through a slider or buckle has to keep its width too. So do
the ribbons (plan §8). `--ribbons` finds the edges across a strap from its quads. Cross one pair of a
quad's opposite edges again and again and you walk the width (to the edge, or round a box strap's
section). Cross the other pair and you walk the length. The pair crossed on the longer walk (in metres)
lies across. Those edges keep their source length, and every other edge keeps the field's vector, solved
by least squares (conjugate gradients). Two traps:
- End caps built as their own island share positions with the strap end but not vertices. Narrowing
  the strap left them behind: garters 40 crossing pairs, loops 18, belt 5. Weld coincident vertices for
  the solve, and the count goes to 0.
- Hardware parts that touch at shared positions (a garter clip's button on its plate) must move as one
  solid. Fitted with a centre each, they opened 0.05 mm offsets and crossed (13 pairs). Parts that are
  only close (an eyelet and hook 0.43 mm apart) still keep a centre each (stage B).
- Lift rigid parts off what's under them *after* the rigid fit, each part as a solid. Lifted before the
  fit, a garter clip went back into the stocking (5 pairs).
- Evidence: [measured] refit OUT lines 2026-11-20; across-edge length ×1.04–1.12 → ×1.00
- Status: folded into the skill's `references/other-bodies.md` §3 and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Modelling · Lifting a layer off another: taper in space, test both diagonals
On Body Type 3, the lace-up's heel strap and lacing-panel tips (built 0.25 mm over the upper) were
crossed by the upper's vertices bulging between theirs. Lifting them off took three tries:
- Lifting only the vertices of crossing faces folded the facings into themselves (32 pairs).
- Tapering the lift over mesh neighbours was worse (285 pairs). The strap lifted, but the keeper loop
  over it is a separate island and stayed put.
- Tapering by distance in space (8 mm) works. Stacked layers lift together: 203 vertices, at most
  0.4 mm, no new crossings.

Test crossings on both triangulations. One non-planar quad pair crossed only when split along the
other diagonal, which is how BVHTree splits the faces as modelled. `check_garment.py` tests those,
not the loop triangles.
- Evidence: [measured] `tools/refit_to_body.py` `lift_clear`, `poly_tree`; plan §10
- Status: folded into the skill's `references/other-bodies.md` §4–5 and `references/modelling.md` (pitfalls) (2026-11-20)

### 2026-11-20 · Modelling · A refit can fold a piece into itself: count its own crossings
Stage A checked clearance off the body and edge stretch, but not whether a piece's faces cross each
other. When the refit started counting crossings per piece (and between pieces of one item), the
clothes all came out with folds that Body Type 1 doesn't have: shorts 119 pairs, corset 203, vest
138, shorts lace 25, belt 14. The body's field, smoothed along each piece, bends layered and folded
panels by different amounts. Every refit report now prints these counts before and after.
- Evidence: [measured] `tools/refit_to_body.py` OUT lines, 2026-11-20 run; `projects/dorothy/review/body-type-2/stageB-refit.json`
- Status: folded into the skill's `references/other-bodies.md` (principles, §5) (2026-11-20)

### 2026-11-20 · Skinning · Weight blends centred on a joint must use the new body's joint
A refit carries the boot's shape, but Body Type 3's `Toes` head is not where the foot fit puts Body
Type 1's. The fit maps y 0.065 to 0.094, but the bone sits at 0.108, 14 mm further forward. The ankle
is 4 mm behind. So weight rules tied to the boot (blend heights over the sole, the heel's rigid zone)
can be read off the refitted mesh at the same vertices. Rules tied to a joint (the ball blend round
`Toes`) must be centred on the new rig's bone.
- Evidence: [measured] bone heads in `dorothy.blend` and `dorothy-fs.blend`; `tools/skin_dorothy_boots.py`, the HUM_FS values
- Status: folded into the skill's `references/other-bodies.md` §6 (2026-11-20)

### 2026-11-20 · Modelling · Refit footwear: a straight-line foot fit under a kept sole
The body's field can't carry a sole (entry below). What works (`tools/refit_to_body.py --foot`):
- Lengths and widths: one 2×3 affine fit of the map's foot pairs, with the right foot mirrored onto
  the left so the pair stays mirror images. Drop pairs over 3× the median residual, twice. For HUM_F
  to HUM_FS: x ×1.188, y ×1.161 + 17.9 mm (the heel stays put). Residual: median 1.5 mm, 95% 4.4 mm.
- Heights: everything at or below the sole's rim keeps its z. The rim is the sole piece's highest
  point per 5 mm of length. Above the rim, height over the rim grows by the feet's own height ratio
  (×1.174).
- A smoothstep by original z, from 0.10 to 0.17, hands over to the body's field, which carries the
  shaft with the leg. The two disagree there by 5–6 mm median, and up to 26 mm on the red boots.
- Facings and laces ride the upper (`--carriers`), and eyelets ride the facings.
- Hardware islands closer than 0.6 mm share one rotation but each keeps its own carried centre. As
  one solid, the 0.43 mm gap between the top eyelet and hook stayed 0.43 mm and closed in ankle
  bends. Turned separately, they touched at rest.

Result: both soles flat on z 0 with the same 246 contact points as Body Type 1, platform and heel
65.6 and 65.4 mm as before, no boot point inside the visible leg, and eyelets on the facings as on
Body Type 1. In 18 poses no boot crosses the leg or stocking.
- Evidence: [measured] `projects/dorothy/review/body-type-2/stageB-refit.json`, `stageB-boots-refit.png`,
  `stageB-boot-poses.json`; plan §10
- Status: folded into the skill's `references/other-bodies.md` §3 (2026-11-20)

### 2026-11-20 · Modelling · Refit: hardware must follow the piece it sits on
`tools/refit_to_body.py` moved each rigid island (stud, eyelet, button) by the body's field, as a
best-fit rigid motion. Pieces standing off the body are smoothed along their own mesh, so the vest's
fronts and the boot facings moved differently from the islands on them. On Body Type 3, 15 of 26
studs sank into the vest (up to 7.7 mm) and 26 of 52 eyelets into the facings (up to 7.2 mm). Buttons
and the buckle stayed on. The fix: carry hardware, bows and trims by their carrier piece's motion,
the same rule skinning uses ("on another piece").
- Evidence: [measured] stage A check, `projects/dorothy/review/body-type-2/stageA-first-look.png`
- Status: folded into the skill's `references/other-bodies.md` §3 and `references/failure-modes.md` (2026-11-20). Boots fixed in stage B with `--carriers`
  (eyelets: 26 sinking → 1, the same one as on Body Type 1, at −0.6 mm); clothes in stage C.

### 2026-11-20 · Modelling · Refit: soles need their own rule
Carried by the body's field, both pairs of boot soles ended 7 mm below the ground with only part of
the outsole touching. The sole's height grew from 66 to 86 mm, and its length from 287 to 325 mm
(the foot is 30% longer). A sole must stay flat on z 0 with the platform height set by the plan (§8
Q3), so it gets its own rule, not the body's field.
- Evidence: [measured] lowest z −7.1 mm (lace-up), −7.4 mm (red)
- Status: folded into the skill's `references/other-bodies.md` §3 and `references/failure-modes.md` (2026-11-20). Fixed in stage B by the foot rule
  (entry above).

### 2026-11-20 · Tooling · Building a body-to-body map
Connectivity alone can't pair two bodies whose quads are split along different diagonals. Growing
across shared edges paired 40% of HUM_F with 4,400 conflicts. What works (`tools/body_map.py`):
- Seed with UV-unique vertices, checked against a skeleton warp (each vertex moved by its own bones'
  rest-to-rest transforms).
- Grow best first, scoring each neighbour pair by the parent pair's displacement.
- Anchor only pairs whose every neighbour lands within the partner's two-ring. The skeleton warp's
  residual is no test: it changes by up to an edge length between true pairs.
- Fill the rest harmonically, project onto the target surface, and un-anchor round any triangle that
  turns over.

Result for HUM_F → HUM_FS: 92% anchors, one turned triangle, faces within 1.3 mm of the surface (99%).
- Evidence: the script's OUT lines; `docs/outfit-art-workflow.md`, "Body Type 3 (HUM_FS) against HUM_F"
- Status: folded into the skill's `references/other-bodies.md` §2 (2026-11-20)

### 2026-11-20 · Game data · Body Types 1 and 3 are probably one base mesh
`HUM_F` and `HUM_FS` have the same 9,359 vertices and 16,068 triangles. They also have the same
12 hide regions (COLOR_0 green codes) with the same vertex counts, except two that trade 36
vertices along their shared border. The vertex order differs: matching by UV alone lines up 59%
of triangles. So a vertex-for-vertex map is probably recoverable, which would let a finished
garment be carried from one body to the other precisely. The male pair `HUM_M` and `HUM_MS`
share 95% of their UV positions; `HUM_F` and `HUM_M` share 34%.
- Evidence: [measured] from `reference/game/bodies/*/…_NKD_Body_A.gltf`;
  `projects/dorothy/review/body-type-2-plan.md` §3
- Status: confirmed by stage A (98% of vertices pair, about 2,100 quads split the other way); folded
  into `docs/outfit-art-workflow.md`, "Body Type 3 (HUM_FS) against HUM_F" (2026-11-20)

### 2026-11-20 · Game data · Body Type 3 has no Shoulder_Twist bones
`HUM_FS`'s skeleton lacks `Shoulder_Twist_L` and `Shoulder_Twist_R`. Derethee's `HUM_F` mesh
lists both among its skin joints. A refit to Body Type 3 must take its weights from Body Type 3's
own body and export with Body Type 3's own armature. Proportions also change unevenly: shoulder
joints sit 41% further out, feet are 30% longer, and the body is 12% taller.
- Evidence: [measured] glTF node names and bone heads; the plan's §3 table
- Status: folded into `docs/outfit-art-workflow.md`, "Body Type 3 (HUM_FS) against HUM_F" (2026-11-20)

### 2026-11-20 · Game data · Who wears a Body Type 3 mesh
A camp item's race map lists Human Strong Female by name, so a fitted `HUM_FS` replaces that
entry.
- Body Type 3 humans, elves, drow and half-elves name Human Strong Female directly (player
  templates `*_Player_Strong`).
- Through `DefaultParent` (inferred, not yet seen in game): Tiefling Female Strong, Half-Orc
  Female, and Karlach in two steps (Tiefling Karlach → Tiefling Female Strong).
- Dragonborn women don't get it: the camp maps give Dragonborn Female its own vanilla visual and
  a `ParentRace` of none.

Lookup tip: in `EquipmentRaces.lsx` a race's id attribute is `Guid`, not `UUID`. Player root
templates carry the `EquipmentRace` they use.
- Evidence: [measured] `reference/game/EquipmentRaces.lsx`, `reference/game/RootTemplates.lsx`,
  Derethee's generated root templates
- In game (Derethee 1.1.0.3, 2026-11-20): Karlach and a Body Type 3 drow wear the fitted mesh well. A
  female half-orc gets it too but clips badly: her body is not Human Strong Female's. Lae'zel (githyanki)
  keeps the vanilla camp clothes. See `docs/validation.md`, "Derethee Body Type 3, 1.1.0.0".
- Status: folded into the skill's `references/release.md` §2, SKILL.md stage 1 and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Tooling · Divine's glTF interleaves vertex data
Divine writes each body mesh's attributes into one buffer view with a 72-byte stride (position,
normal, tangent, colour, UV, joints and weights). Reading an accessor as a tightly packed array
ignores `byteStride` and returns garbage: the first comparison reported nonsense UVs. Read with
the stride, or load the file in Blender.
- Evidence: [measured] accessor layout of `HUM_F_NKD_Body_A.gltf`
- Status: folded into the skill's `references/blender-recipes.md` §6 and `references/failure-modes.md` (2026-11-20)

### 2026-11-20 · Tooling · Python skips paths of 260 characters or more
`pathlib`'s `rglob` and `is_file` silently skipped extracted icon paths of 260 characters or more.
The Publish Local audit then reported a file "missing" that was there. Extract to a short folder,
or compare with `find` and `sha256sum`.
- Evidence: `docs/validation.md`, "Derethee items thumbnail, 1.0.0.29"
- Status: folded into the skill's `references/release.md` §3 and `references/failure-modes.md`
  (2026-11-20)

### 2026-11-20 · Promotional renders · Companion idle animations are available locally
Shadowheart and Karlach each have a named `DFLT_IDLE_Still_Peace_01` animation in
Models.pak under SharedDev. Divine exports their sampled local joint matrices to
an animation-only Collada file, whose visual scene is empty. Apply these through
the original model joint hierarchy rather than expecting an imported skeleton.
- Evidence: ignored `reference/game/companion-promo/anims/`, `pose.py`, `extracted.json`
- Status: folded into the bg3-character-render skill (SKILL.md stage 2, references/character-data.md §1)
  (2026-11-22); local rendering research, no game test implied

### 2026-11-20 · Tooling · Extract individual game virtual textures with LSLib
A virtual-texture resource gives `GTexFileName`, a hash. Its first hexadecimal
character selects `Albedo_Normal_Physical_<character>.gts`. LSLib.dll exposes
`VirtualTileSet.FourCCMetadata.ExtractTextureMetadata()` and
`ExtractTexture(level, layer, metadata).SaveDDS(path)`. At level 0 the interior
tile is 128 pixels (144 including its 8-pixel border). `GetTileInfo` identifies
which GTP files to extract; each of these companion textures used just one.
For accessories the layers are albedo, normal and physical; skin uses CLEA,
normal and HMVY. PowerShell can call the .NET API
directly; VTexTool.exe itself is a builder, not an extraction command.
- Evidence: ignored `reference/game/companion-promo/read_vt.ps1`, `vt/textures.json`
- Status: folded into the bg3-character-render skill (references/character-data.md §2) (2026-11-22); extracted
  Shadowheart/Karlach hair accessories and Karlach body maps

### 2026-11-20 · Character materials · Body tattoo atlas has five rows
`Skin_Atlas_Body_UNI_Tattoo_A_MSK1` is 4096 × 5120: four columns and five rows.
The head makeup atlas has four rows. Reusing its 0.25 UV scale on the body atlas
selects the wrong markings. Karlach uses BodyTattooIndex 4 and intensity 0.8.
- Evidence: extracted texture dimensions; `reference/game/companion-promo/render.py`
- Status: folded into the bg3-character-render skill (SKILL.md stage 3, references/character-data.md §5)
  (2026-11-22); used for local companion renders

### 2026-11-20 · Promotional renders · Pose matrices must use updated parent transforms
Setting every pose bone matrix in sequence without a dependency update can use
stale parent matrices and stretch a transferred game animation. Compute the
desired global matrices first, then derive each matrix_basis using the desired
parent, its rest matrix and the bone rest matrix. This keeps hierarchy updates
independent of evaluation timing.
- Evidence: ignored `reference/game/companion-promo/pose.py`; successful companion idle renders
- Status: folded into the skill's references/blender-recipes.md §3a (2026-11-20) and the bg3-character-render
  skill (SKILL.md stage 4) (2026-11-22); used in the local rendering helper

### 2026-11-20 · Character renders · Use the actual head shader, including its atlas
The first companion renders used flat skin colours and the universal makeup atlas.
The installed companion head shader instead binds the shared (SHR) makeup atlas.
Its compiled deferred DXBC provides the HMVY colour calculation, masks and
roughness; evaluating it with the actual material/origin presets recovers freckles,
lips and makeup directly. Do not substitute flat tinting for this calculation.
- Evidence: ignored `reference/game/companion-promo/shaders/CHAR_Skin_Head_v3_1.asm`,
  `bake_face_shader.py`, `Shadowheart-shader.json`, `baked-faces/`
- Status: folded into the bg3-character-render skill (SKILL.md stage 3, references/character-data.md §4)
  (2026-11-22); incorporated in the revised companion renders; the user's likeness review is still pending

### 2026-11-20 · Character renders · Native eye masks and encoded normal blue matter
Karlach's actual eye material binds cat-eye region/parts/iris-normal maps. The first
render substituted a circular pupil. Both companions' eye colours can instead be
baked from the installed deferred eye shader at a front-facing view. For native
AG normals, pass blue directly to Blender's normal-map blue input: the game
decodes it with `2*B-1`. The earlier extra `0.5+0.5*B` remap caused bright artifacts
on Karlach's face. Native neutral face poses replace the manual jaw closure.
- Evidence: ignored `reference/game/companion-promo/shaders/CHAR_Eye_Parallax*_1.asm`,
  `bake_face_shader.py`, `render.py`, `renders/*-face-native-B.png`
- Status: folded into the bg3-character-render skill (SKILL.md stage 3, references/character-data.md §4–§5)
  (2026-11-22); incorporated into the companion render correction; shader lighting remains a Blender
  approximation

### 2026-11-23 · Promotional images · The four-view Derethee sheet came from screenshots
`Derethee-360-Tpose.png` was created with the built-in image generation tool from
four in-game screenshots, with the arms changed to a T-pose. It is separate from
the generic Blender title render and the save-based Serelith studio render. Its
saved prompt records the reference order and the actual 1983 × 793 output, despite
requesting 3840 × 1536. Preserve this distinction when reusing the process; no
save-file character identity is established by the prompt.
- Evidence: [original generation record](../projects/dorothy/art/promo/Derethee-360-Tpose-prompt.txt)
- Status: folded into docs/screenshot-turnaround-workflow.md (2026-11-24); no skill changes

### 2026-11-23 · Save references · Recheck appearance and component owners in the latest save
In the latest `Campsite - 8h 53m` save (SaveTime 1795473148), Serelith keeps
runtime entity `ea16f301-49e6-f443-02b7-da38b67e3fdc`, but her appearance owner
is now 131, creation row 5 and appearance row 6. Her current portrait has pale
hair with bangs, unlike the earlier auburn pigtails. Join creation, appearance
and custom-icon rows through their owner lists; neither old row indices nor
portrait order alone establish identity.
- Evidence: ignored `reference/game/aerobics-promo/save-latest/appearance-owners.json`,
  `owner-131-portrait.webp`, `meta.lsx`; original comparison in
  [Serelith's capture notes](serelith-capture.md)
- Status: nothing to fold: its rule (identify a character by owner, not by row number) is already in the
  bg3-character-render skill's references/character-data.md §3 (2026-11-24); user selected Serelith's latest saved appearance; used in the
  [aerobics turnaround](../projects/aerobics/art/promo/README.md)

### 2026-11-23 · Promotional references · Current Serelith hair and image input limit
Her new hair selection `a92615b1-e2f3-4da5-9e12-01fafa2a9b60` resolves to
`EF_Pony4` in Tav's Hair Salon: high ponytail, straight bangs and jaw-length
face-framing strands. A four-view geometry reference avoids guessing its back.
The image tool rejects more than five reference paths; combining the three
current item renders into one labelled technical sheet left room for the saved
portrait, layout reference and hairstyle sheet.
- Evidence: [generation record](../projects/aerobics/art/promo/Aerobics-Serelith-360-Tpose-prompt.md),
  ignored `reference/game/aerobics-promo/EF_Pony4.gltf` and `render_hair_reference.py`
- Status: nothing to fold: it records one character's hair and one image tool's limit, kept in
  [projects/aerobics/art/promo/README.md](../projects/aerobics/art/promo/README.md) (2026-11-24);
  generated master and 1080p copy saved; user likeness review pending

### 2026-11-23 · Thumbnails · Use the character and references named by the brief
The aerobics thumbnail brief specifies an original instructor and the three item
icons as clothing references, even though a Serelith turnaround was just made.
Keep those separate assets separate: the cover follows its brief. Its generated
1672 × 941 frame was uniformly fitted to 1920 × 1080; the title remains readable
at 320 × 180. A targeted edit moved the gold leader dot onto the belt buckle.
- Evidence: [thumbnail brief](../projects/aerobics/thumbnail-brief.md),
  [validated output and prompt record](../projects/aerobics/review/thumbnail-validation.md)
- Status: nothing to fold: docs/modio-thumbnail-template.md already has the brief name the character and the files to
  read (2026-11-24); final saved as the sole bundle `art/modio/` PNG; no publication or build

### 2026-11-30 · Turnarounds · Check what a garment-only render exposes through the body

Hello Owlie's garment-only back render shows the front garter drops through the
empty thighs. The first generated sheet put those drops on the back. The worn
rear view shows the thigh bands and their rear adjusters. Check the construction
or a dressed render when a body would hide parts of a garment-only reference.
Evidence: [garter construction](../tools/create_hello_owlie_garters.py#L3).
- Status: folded into the skill's references/reference-matching.md §1 (2026-11-30)


### 2026-12-01 · Icons · Previews from game maps, and a jewellery set laid out for sale

- An outfit whose textures are written straight as BM/NM/PM/MSK has no stage-6 previews for `iconref.py`. The icon
  reference script makes them from the game maps: tone times the default dye of the channel MSK names, the normal
  unpacked from bg3-ag (`previews` in `tools/render_mulhorandi_icon_refs.py`). A dithered see-through cloth is drawn
  by linking the albedo's alpha straight to the shader instead of the 0.5 cut.
- A complete outfit as worn in the A-pose leaves arm rings and cuffs far out to the sides; lowering the arms 35°
  [mine] with `ir.still(o, rig, pose)` brings them beside the skirt. A jewellery set stands in a row in front of the
  collar, each piece turned so its arm axis is upright. Six icons passed the 64 px look first time
  (`projects/mulhorandi-priestess/review/icons-v1.png`); the user's verdict is pending.
- Status: folded into the skill's references/release.md §1 (2026-12-01); the icons were kept and look good in game

### 2026-12-01 · Badge · An outfit of jewellery has no place for the badge: give a linked belt its clasp

- Nothing on the Mulhorandi outfit had 57 x 24 mm of flat surface. The user picked a clasp plaque at the centre of the
  belt's back in place of two discs (of four places offered); a linked belt needs a clasp, so the part is a real
  object and not a label. `belt` in `tools/create_mulhorandi_cloth.py`: the discs slide round by the remainder so two
  meet at the back centre (1.3 mm here), and the plaque is bent to the path, rigid, with a raised border.
- Its island needs 700 x 300 texels at 10 a mm. The 2048 atlas had no room, so the skirt's strip now starts at v .385
  instead of .30 (`SKIRT_V0` in `tools/mulhorandi_lib.py`); the weave is drawn in metres, so only its density across
  the height fell, by 13%. Leave a free block in a scripted atlas for the badge from the start.
- The plaque's u runs against the belt's path, so the letters read from behind in game (workbench mirror-handed);
  checked in a flipped close-up (`projects/mulhorandi-priestess/review/badge-plaque.png`, `--item=badge` in
  `tools/render_mulhorandi_icon_refs.py`). Built as 1.0.0.11; not seen in game yet.
- Status: folded into the skill's SKILL.md (stage 1, the maker's badge) and references/uv-layout.md (Pitfalls) (2026-12-01); the plaque passed in game in 1.0.0.11

### 2026-12-01 · Distance versions · Jewellery and beaded sandals

- `tools/make_lods.py` with Hello Owlie's settings (0.75 / 1.75 / 3 mm from 6 / 12 / 25 m) on the four Mulhorandi
  items without cloth: crown and jewels 35,148 -> 12,410 / 8,052 / 6,668 triangles, sandals' own mesh 43,328 ->
  22,605 / 15,346 / 10,704 (skin piece kept), every level under 0.4 px off the close-up surface
  (`projects/mulhorandi-*/review/lods.json`). 1.8 mm wire rings and 2.2 mm bead cords survive every level. The Regalia
  and the Wrap have cloth, so they keep one level (the builder refuses cloth with levels). Built as 1.0.0.12.
- Status: folded into the skill's references/accessories.md §10 (2026-12-01)

### 2026-12-01 · Rigid joins · A blade on a band starts as the band's own section

- The crown's plumes were flat upright blades in one plane at the front; the band curves round the head and leans
  21° with the skull there, so in game the blades met it at another angle and jutted out (the user, on 1.0.0.12; the
  same fault as the bandeau's centre bar). Now each plume's foot is the band's section where it stands (curve,
  thickness, lean), and the lean eases to upright over the first quarter of its height [mine]
  (`tools/create_mulhorandi_crown.py`). Rule: a rigid part that rises from another starts from that part's surface
  and direction at the join, measured there, not from the outfit's front plane. Built as 1.0.0.13.
- Status: folded into the skill's references/accessories.md §10 and references/failure-modes.md (2026-12-01); passed in game in 1.0.0.13

### 2026-12-01 · Thumbnail · A save character's looks without rebuilding her head

- The user asked for a save character's looks on the cover ("Naeris Stillbrook ... I would like to use her looks").
  Instead of the full Blender reconstruction (head, hair, baked face shaders), the paint pass took two pictures: a
  render of the outfit on the fitted body in the game's idle with a placeholder head, and the character's saved
  portrait enlarged to 1024 px. One call, first candidate usable (`projects/mulhorandi-priestess/thumbnail-brief.md`).
  The save is read from a copy; component indexes differ between saves, so `naeris/capture.py` finds them by name.
- `tools/render_lods.py`'s scene serves as the figure render when its definitions are run up to its own loop
  (`naeris/render_hero.py`): hide `_Proxy` and the distance levels, give `_Skin` meshes the skin material, blend the
  dithered skirt's alpha.
- `tools/compose_thumbnail.py` has three panels. Six combination items were shown as the three that hold every piece.
  Long item names need a line break in the label (write the spec with json.dumps, not sed).
- Status: folded into the skill's references/release.md §1 and the bg3-character-render skill's SKILL.md (Working with the user) (2026-12-01)

### 2026-12-01 · Turnaround · The four-view sheet from renders alone, through the API

- With no screenshot at all, four renders of the dressed body (front, both sides, back; `naeris/render_hero.py` with
  `view=front|xp|back|xm`) plus the painted thumbnail figure as the identity picture gave a clean FRONT / LEFT / BACK /
  RIGHT sheet in one call at 2560 x 1024, which the API accepted (2.5:1, the workflow's shape). The slit stayed on her
  left, the back shows the counterweight and the belt's clasp plaque
  (`projects/mulhorandi-priestess/art/promo/MulhorandiPriestessOutfit-NaerisStillbrook-360-Tpose-prompt.txt`).
  Check which way each side render faces by looking at it; `xp` faces picture left after the script's mirror.
- Status: folded into the skill's references/release.md §1 (2026-12-01)

### 2026-12-01 · Cloth · A held skirt's ease is measured against the run and the sneak, not the rest pose (Mulhorandi)

- The user on Publish Local 1.0.0.15: a slight clip at the right hip crease in the run (plain on dark skin under the
  pale skirt), and the brief's cords showing through the skirt.
- `tools/mulhorandi_cloth_poses.py` (called by `create_mulhorandi_cloth.py -- --poses`) poses the body with the game's
  run, walk, sneak and idle and counts body and brief vertices outside the skirt's held part. At 8 mm ease: the crease
  6.4 mm through in the run and 8.7 in the sneak; the cords 1.6 mm outside at rest (their outside was 5 mm off the skin,
  the skirt 4 mm off the hull under the belt).
- Fix: ease 20 mm (run 0; sneak 4.1 mm on one vertex at the wrap's open edge), 6 mm under the belt growing over 65 mm,
  cords' middle 1.5 mm off the skin (worst 1.6 mm on 9 vertices in the sneak), belt discs 2 mm further out (24 discs
  now, plaque 67.6 mm). Built as 1.0.0.16; not seen in game yet.
- General: check a skinned or held garment against the moving body before the first game build, and size what lies
  under it (cords, straps) to stay inside its closest point.
- Status: folded into the skill's references/cloth.md §8 and §9 and references/failure-modes.md (2026-12-01); its 20 mm all round was replaced (the entries below)

### 2026-12-01 · Cloth · The run's hip-crease patch was the held top's weights, not its ease (Mulhorandi)

- 1.0.0.17 (ease 20 mm) in game: "I didn't notice any difference"; the user's video frame shows a skin patch just under
  the belt on the covered hip in the run.
- My first check sampled the run at 8 times and missed it. At 24 it shows: 3.1 mm of skin through the held top at the
  crease (frames 13-14), and a clay render of that frame has the patch where the user's frame has it
  (`projects/mulhorandi-priestess/review/run-hip-crease-before.png`, `-after.png`; the workbench is mirror-handed).
- Cause: the held top took the skin's weights blurred over 30 mm, so the cloth over the top of the thigh carried pelvis
  weight, lagged the lifting thigh and folded into the crease. At 20 mm blur: run, walk, sneak and idle all 0 for skin
  and brief (`create_mulhorandi_cloth.py -- --poses --poses-fine`). 12 and 6 mm were worse.
- Not solved offline: the sprint (Sprint_F_Combat) still counts skin outside the held top; the knee rises through where
  the cloth is simulated in game, so the count can't be read without the game.
- General: sample a loop at its frame rate, and render the frame the user reports before changing the shape.
  `--shot <animation> <share>` poses the clay pictures.
- Built as 1.0.0.18; not seen in game yet.
- Status: folded into the skill's references/cloth.md §3, §9, §11, SKILL.md (Lessons, "Test what the game does") and references/failure-modes.md (2026-12-01); passed in game in 1.0.0.19. The sprint was not judged

### 2026-12-01 · Cloth · A wider close skirt meets the hanging hand's collider (Mulhorandi; wrong, see the next two)

- 1.0.0.19 in game: the run's patch is gone ("That fixed it"), but the cloth puffed out at mid thigh beside the hanging
  hand. `create_mulhorandi_cloth.py -- --hands` measures how far the garment's own arm and hand colliders reach into
  the skirt's skinned shape: with the ease at 20 mm all round, the fingers' sphere reached 15.2 mm in the idle (174 deg,
  z 0.82, where the puff is); at 8 mm, 3.4.
- The ease and the weights both count at the crease: 8 mm with the 20 mm weights still left 3.7 mm in the run.
- Now 20 mm only within 60 degrees of the front (fading out by 80), 8 mm at the sides and behind: run, walk, sneak and
  idle 0, the hands' reach as in 1.0.0.15. Built as 1.0.0.20; not seen in game yet.
- General: before widening held cloth, measure the hand colliders' reach in the idle and the walk as well as the skin.
- Status: nothing to fold: the reading was wrong (the two entries below) (2026-12-01)

### 2026-12-01 · Cloth · The bubble was the ease itself, not the hand (Mulhorandi; corrects the entry above)

- 1.0.0.20 (20 mm in front, 8 at the sides) in game: "I can't see a difference ... something on the upper leg pushing
  the skirt outward", circled from the belt to mid thigh on the covered side. The proxy's rest shape shows in the
  standing cloth, so 12 mm of extra room all the way down reads as an air pocket. The hand-collider reading was wrong.
- Now the extra room is over the crease only: within 60 degrees of the front, above z .93, gone by .84, and 17 mm (the
  least that measures 0 in the run with the 20 mm weights; 8: 3.7 mm, 13: 1.9, 15: 1.0). Built as 1.0.0.21; not seen
  in game yet.
- General: a close skirt's ease shows as shape. Add room only over the place that needs it, in the held part.
- Status: folded into the skill's references/cloth.md §3 and references/failure-modes.md (2026-12-01)

### 2026-12-01 · Cloth · The "air pocket" on the upper thigh is the body's own collider (Mulhorandi; corrects the two entries above)

- 1.0.0.21 in game: "no difference, the air pocket is still there". The change was in (the GLB's side radius at the hips
  is 194 mm = hull + 8). Clay of the idle pose shows no bubble in the skirt's skinned shape at either weight blur.
- Measured (`COLL - CLOSE` per height and angle): over the front of the covered thigh (135-165 degrees, z .75-.90) the
  body's own cloth colliders stand 10-14 mm outside the skirt's shape and 30-50 mm off the skin; above z .94 and below
  .70 the skirt is outside them. Simulated cloth is pushed out to them, so a local pocket stands there. It does not
  depend on the ease or the weights, so it has been there since the test skirt [reasoned, not seen side by side].
- General: for a close simulated skirt, map where the body's colliders stand outside the garment's shape before the
  first build; that map is where the cloth will stand off the body.
- Status: folded into the skill's references/cloth.md §1, §7, §9, §11, SKILL.md (Working with the user; stage 1, hanging parts) and references/failure-modes.md (2026-12-01); the user left the pocket as it is

### 2026-12-01 · Cloth · The area's wind moves a skirt (Mulhorandi wind test, 1.0.0.22-23)

- The user asked whether a skirt can move in a constant breeze. `ClothParams` has wind fields; in the game's 7,997
  sets the cloth's own wind fields are all 0 and `OverrideAtmosphericWind` is never on; `AtmosphericWindEnabled` is on
  in 239.
- Test: Regalia = own wind (`AtmosphericWindEnabled` + `OverrideAtmosphericWind`, main speed 3, variance 1, frequency
  .5, `ClothWindSpeed` 3, direction offset 30 at .3; all guesses); Wrap = `AtmosphericWindEnabled` only.
- Result (the user, in game): the Wrap's setting works, "very slight and looks natural. definitely keep this". Both
  skirts now have `AtmosphericWindEnabled` only (1.0.0.23). The cloth's own wind fields were not judged.
- General: turn `AtmosphericWindEnabled` on for hanging simulated cloth; offer it on the next outfit with a skirt.
- Status: folded into the skill's references/cloth.md §6, SKILL.md (stage 1, hanging parts) and docs/windows-workflow.md ("Cloth settings and proxies") (2026-12-01); the cloth's own wind fields were not judged

### 2026-12-01 · Modelling · A strap grows out of the edge piping; it doesn't lie on the cloth (Harlequin 1.0.0.3)

- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit"), references/modelling.md ("Straps on a surface"), references/skinning.md ("Rigid items"), references/failure-modes.md and references/release.md §3 (2026-12-01). The method is still in the outfit's own scripts
- Laid 6 mm onto the cloth (1.0.0.2) the straps still read as "somewhat disconnected" zoomed in; the user asked for
  clasps to hide the joins, then: "is there no way to make them naturally a part of the leotard rather than a separate
  thing?" -> "Rebuild them as continuations of the piping, without the extra clasps."
- Method (`tools/create_harlequin_straps.py`, `Worn.join`, `strap_on`): per lane across the strap, find where it reaches
  the piping's outer wall (the piping, not the cloth: the cloth's rim shows 1 mm outside it and parts the golds); cut the
  end to that line 0.15 mm off; put the strap's top level with the piping's top; widen 35% over the last 9 mm. Limits
  that cleared the crossings: no lane runs on more than 6 mm past the middle one, no steeper than 1.3 across, and three
  times the bulge of standoff round a convex corner (cup top, back corner: 51 crossings -> 0).
- Weights: strap vertices within 12 mm of the piping take the piping's weights, blended out
  (`tools/skin_harlequin_motley.py`): the join's slide in the 36 degree twist went 1.4 -> 0.1 mm
  (`projects/harlequin/review/stage4-poses-1003.json`).
- Sheet: `projects/harlequin/review/stage3c-straps-v3-joined.png`. Straps 8,692 -> 14,320 triangles (9 rows across).
- Tooling: `outfit.py deploy` fails with WinError 5 while the Toolkit (Glasses.exe) is open: it holds the installed pak.
- In game, 1.0.0.3 (2026-12-01): "That looks absolutely perfect. make a note of this, because this is absolutely the way
  to do straps in the future." A standing rule for every outfit: fold into `references/modelling.md` (straps) and
  `references/skinning.md` (the join's weights), and move the method from the outfit's script into a library.

### 2026-12-01 · Footwear · An ankle boot and thigh-high stockings from the Sock Hop heel's fork (Harlequin, stage 3)

- Status: folded into the skill's references/footwear.md §1 and §3, references/accessories.md §10 (the buckle's normal) and references/release.md §3 (deploy with the Toolkit open) (2026-12-01)
- `tools/create_harlequin_boots.py` forks `tools/create_sock_hop_shoes.py` (last, platform, reshaped leg as passed in
  game). Three changes carried the design: shoelib's own collar at the rim instead of the Mary Jane cut (a closed ankle
  boot, first run); a stiletto made by drawing shoelib's block heel in below its seat (the top ring and cap stay, so it
  still fits the sole: 0 crossings); and no skin piece, because a thigh-high stocking covers the whole reshaped leg, so
  the leg is only a form and no race needs a skin twin.
- A stocking as its own tube of rings round the leg's middle line: rays alone pass between the body's vertices and the
  thigh showed through as slivers. Raising ring points to any vertex made ribs (a vertex between two rings on a tapering
  calf lifts the lower ring too far). What worked: lift the four corners only by what the tube, interpolated at the
  vertex, is short; then a smooth cover (ten rounds of max(form, smoothed)). Clay: `projects/harlequin/review/stage3-boots-v1.png`.
- Tooling: a flat buckle on a round shaft must take its normal from the strap where it sits (widest point), not an axis:
  on +x at the spine's y it never cleared the strap (8.3 mm lift, 16 crossings).
- The clay passed ("I kinda like the clay model as shown. We'll go with that for now"); the rim's touches are cleared
  (a turned-in last row folded on itself: the rim now ends in a small bevel), 63,270 triangles for the pair.
- Weights (`tools/skin_harlequin_boots.py`): the boot rigid as the Sock Hop heel; the stocking reads the body's weights,
  made rigid below z .25, at the nearest place on the reshaped body (`boots-form.npz`). In 566 game frames no rigid piece
  crosses another or the stocking on its own foot; the floor numbers are the Sock Hop last's within 1-2 cm (idle 1.6 cm
  under, sneak 5.5, kneel 10.9) (`projects/harlequin-boots/review/stage4-poses.json`, `stage4-boots-poses.png`).
  `tools/render_sock_hop_poses.py` draws it as is (item=HQ_BootsItem mask=150,36,15 hide=HQ_Leg_Form). Not seen in game.

### 2026-12-01 · Modelling · Lines inside a panel are painted; only edges and what hangs off them are built (Harlequin 1.0.0.5)

- Status: folded into the skill's SKILL.md ("Lessons that hold on every outfit": build what is detachable, paint what lies in the surface, as the user put it on 2026-12-01), references/garment-details.md §2, references/texturing.md §2 and references/failure-modes.md (2026-12-01)
- The Motley's overlaid band, its gold edging, the line across the purple half and the centre seams were raised strips
  (0.8-1 mm). In game their ends, which stopped 2-3 mm short of each other, read as "disconnected gold strands", and the
  user added that separate strips shift against each other as the body animates. The user: "paint the interior lines and
  the band", and "you might be able to simulate 3D by coloring it in a particular way".
- Now drawn on the shell's texels in one frame, (mm along the body's section from the midline, height), the frame the
  pinstripes and dots already used, so every line meets the next exactly (`tools/texture_harlequin.py`, "painted").
  Depth is painted: relief in the normal map (0.45 mm ridge, the band 0.30 mm), a soft shadow on the cloth beside each
  line and outside the band's edges (38% at the line, gone in about 5 mm), a 10% lighter ridge. Preview:
  `projects/harlequin/review/stage6-motley-painted-lines.png`.
- The piping round the outer edges, the straps and the hardware stay geometry (silhouette; the straps grow from the
  piping). The item went 44,408 -> 38,638 triangles.
- This narrows the "real depth, not painted" rule (2026-11-29): a line or panel lying flat inside a garment's surface,
  1 mm proud or less, is paint; depth is for edges and for what stands or hangs off the surface. My reading of two
  cases (this and Hello Owlie's zip); ask the user before making it a rule.
- In game, 1.0.0.5: "the painting looks good". Two faults, fixed in 1.0.0.6 (textures only): painted lines and the
  built leg piping stopped at z .985-1.00 and "just terminate" seen from behind: they now run on under the crotch,
  the leg line's gold painted below where its piping ends; and a painted shadow must stay off the gold itself: the
  band's shadow over the first millimetres of the line from its corner read as the line "not quite connecting".
- 1.0.0.6 still read as off at that corner: a line that leaves a banded shape's corner must start on the edging's
  middle line, as the edging carried on, not centred on the corner's point (it sat half its width outside). Fixed in
  1.0.0.7. A painted join needs a close-up crop at the game's zoom before the build, not only the torso view.

### 2026-12-01 · Accessories · A long fingerless glove from the Mosh Pit glove's fork (Harlequin, stages 3-4)

- Status: folded into the skill's references/accessories.md §11, references/garment-details.md §2 and references/failure-modes.md (2026-12-01)
- `tools/create_harlequin_glove.py` forks `tools/create_mosh_pit_glove.py` (the arm's own triangles as smooth patches,
  faired, 1 mm out). The cuts became one field, the least of three planes: square to the upper arm at the top, across
  the four fingers through the index and little knuckles 9 mm past them, across the thumb 5 mm past its middle joint
  (the thumb's plane only for thumb-weighted points). Each finger then has its own opening, with the webs between.
- A turned edge that works at any opening: move each rim point in along the skin's normal to 0.15 mm off the skin, and
  wind the face away from the face its edge belongs to. Where two rims meet at a sharp angle (the thumb's web) the
  turned faces cross: leave out the few that do (5 here).
- Clay and poses: `projects/harlequin/review/stage4-glove-poses.png`.
- In game (1.0.0.8): "looks really good", but the gold band's highlight ended on a slant. A trim raised in the mesh needs
  mesh fine enough to carry it: 0.5 mm of rounded lift over triangles 4 to 13 mm across lit in facets. Flat mesh with
  the relief in the normal map is even all round (1.0.0.9); or give the trim its own edge loops. A band drawn by tagged
  faces was a ragged sliver for the same reason: draw it by place in the texture.


### 2026-12-02 · Intake · Dragon Officer Outfit started; camp clothing is the standing default

- Status: folded into the skill's SKILL.md ("Working with the user": camp clothing is the default) (2026-12-02)
- The user, asked whether leather pauldrons meant armour: "always assume camp clothing. I will never have plans to
  create standard armour unless I explicitly ask for it." Don't ask the slot question at intake; state the camp slots.
- Intake as done: seven enlarged crops of the 1024 x 1536 source (collar and chest, shoulders, waist, hips, hem, boot
  tops, feet) before writing a row; 18 rows in two items (`projects/dragon-officer/reference/pack/objects.md`).
- Agreed: two items (tunic dress with pauldrons, belt, book, satchel and vial built in; boots); name "Dragon Officer
  Outfit". The rows, the back, dyes and masks are not yet confirmed.

### 2026-12-02 · Accessories · Nothing hangs at the side of the hip: the hands own it (Dragon Officer, stage 1)

- Status: folded into the skill's references/accessories.md (§1) and SKILL.md ("Working with the user") (2026-12-02)
- `tools/check_hip_gear_hands.py` carries every arm joint of the game's idle, walk, run and sneak (HUM_F and ELF_F
  loops) into the pelvis's rest frame and measures candidate boxes for a belt-hung piece. Radii are mine (forearm
  35 mm, wrist 25, fingers 10); the body's hip is at |x| 0.185 at z 0.90.
- A piece on the side of the hip (|x| 0.17-0.27, z 0.78-0.98) is entered in the idle, the walk and the human run on
  both rigs. Even 4 cm thick it takes the wrist in every walk: the wrist passes about 12 mm off the hip's skin.
- Just behind the side (|x| 0.10-0.19) the forearm grazes it in the walks (-4 to -32 mm). Rear centre (|x| under
  0.11, behind the belt, z 0.93-1.09) clears every loop by 28 mm or more. The front between the thighs' middles
  (|x| 0.05-0.16, z 0.84-1.00) clears the hands by 9 mm or more, but lies on the front of the thigh, which lifts.
- For intake: hip-hung things painted beside the hip are a picture's habit (the source hid the hands behind the back).
  Run this check before promising them. The user: relocate once, "don't try and force it", else drop them.

### 2026-12-02 · Footwear · Queen's Garments' tall heeled boots, read for structure (Dragon Officer, stage 1)

- Status: folded into the skill's references/footwear.md (§1, a tall shaft on the shin alone) (2026-12-02)
- The user's examples: Bifrost Boots, Eternal Heels, Pillar Heels, Royal Knight Boots. Dumped with `tools/dump_gr2.ps1`
  to `reference/game/mods-dump/eqlngerie-boots` [measured]:
  - Eternal Heels (`HUM_F_Queen_Dress_Physics_02_Boots`): boot 10,968 triangles to z 0.483 plus the shared heel-posed
    leg skin (`HUM_F_NKD_Body_A_Mesh`, 3,392, to z 0.542) in the same GR2; every vertex on `Knee_L`/`Knee_R`.
  - Pillar Heels (`HUM_F_Queen_Lingerie_Pillar_Boots`): boot 9,752 to z 0.46 plus its own leg piece (3,394); knee only.
  - Bifrost (`HUM_F_VHL_Bif_Boots`): boot 4,328 to z 0.554, knee only, flat underside from heel to ball (a wedge or
    platform), the shared leg listed beside it.
  - Royal Knight (template stats `RKN_Boots`; mesh not traced, probably the Artoria boots): 5,080 triangles to z 0.787,
    on hip, knee, ankle and toes, so that one flexes; no leg piece.
- So three of four are rigid from the knee down over a heel-posed leg piece that reaches 6-8 cm above the boot's top.
  Our Sock Hop and Harlequin heels use the same structure (`references/footwear.md`).

### 2026-12-02 · Modelling · A fitted dress cut from Larian's doublet, skirt regrown from above its vent (Dragon Officer, stage 3a)

- Status: folded into the skill's references/modelling.md ("Start from a garment the game already wears") and references/failure-modes.md (2026-12-02); the neck's signed-distance reading was not settled
- Example search: nine of Larian's garments extracted to `reference/game/vanilla/tunics` and rendered side by side.
  `HUM_F_CLT_Doublet_Rich_A` is the fitted one with a stand collar: one wall of 1,464 points, sleeves as two separate
  islands (762 each), a ruff of two layers and 22 button islands, hem at z 0.967 with a back vent up to 1.082.
- `tools/create_dragon_officer_dress.py`: ruff and buttons removed by island; sleeves cut by one plane square to the
  upper arm; the wall cut level at z 1.09 (above the vent: growing a skirt from the vented hem puckered the seat); one
  subdivision; the wall lifted to 5 mm outside each slice's convex hull (697 points, up to 34 mm at the bust, which
  pokes through Larian's doublet as shipped); the skirt as rings from the cut edge, plumb from the widest outline
  above, with slit columns doubled in the grid from the start (splitting vertices afterwards left spikes).
- A blend from the cut edge's radius to the skirt's rule let the seat through until the blend was floored at the
  slice's own outline plus 5 mm.
- The signed distance to the skin reads 730 points "inside" at z 1.4-1.6 near the open neck (the neck is on the head
  mesh); the render shows none. Not yet settled which: check against the head mesh.
- Sheet: `projects/dragon-officer/review/stage3a-dress-shell-v1.png`. Saved in the workbench, unapproved.

### 2026-12-02 · Modelling · A skirt's side is taut down its length too; slits and edge cord (Dragon Officer, stages 3a-3b)

- Status: folded into the skill's references/modelling.md ("Start from a garment the game already wears"), references/garment-details.md (§2, edge cord) and references/failure-modes.md (2026-12-02)
- The user circled a dip in each side of the first shells: a jut under the cut, a hollow, then a corner at the hip.
  **Cause:** the skirt followed the body level by level (each ring taut, plumb below the widest), starting at the cut.
  **Fix:** the profile down each column is the upper hull of (drop, radius) from the waist, so the cloth runs straight
  from the waist over the hip to the hem; the source garment between waist and cut is eased onto the same profile
  (not only raised: raising alone left a crease at the cut). The user: "yes" (continuous flow). `tools/create_dragon_officer_dress.py`.
- A bust on a hanging dress: 45% of the way from the skin's own surface to the slice's hull read as two breasts with
  a shallow valley; the full hull read as one shelf.
- Slits: double the slit's column in the grid from the start, and spread the opening over 12 columns each side. Moving
  only the slit's own column 20 mm past its 7 mm neighbours folded the strip beside it.
- Edge cord: a tube swept along each free-edge loop, wholly beyond the edge, mitred at corners
  (`tools/create_dragon_officer_dress_details.py`). Touching the edge exactly counted as 45 crossings; 0.4 mm beyond
  it, 0. Two cords in a slit need the slit at least 2 cords and a gap wide just under its apex (5.5 mm a side).
- Larian's doublet crosses itself as shipped: 478 pairs where each sleeve island runs through the body wall at the
  armhole, 7 in the body. Open: must be cleared or counted before export.
- Sheet: `projects/dragon-officer/review/stage3b-dress-details-v1.png`.

### 2026-12-02 · Accessories · Belt, hip strap and layered shoulder plates as objects (Dragon Officer, stage 3c)

- Status: folded into the skill's references/accessories.md (§10) (2026-12-02)
- `tools/create_dragon_officer_leather.py`. A belt over a waist that flares is a cone's frustum: straight across its
  width, leaning (16.9 mm over 41 mm here); set its height from the lean so the wall itself measures the width
  (41.00 mm all round; read level it was 41.0-44.3). The hip strap is a band in one tilted plane (0.30 m per m).
- **Shoulder plates wrap the arm's axis, not a front-to-back axis.** Arcs of a cylinder about a front-to-back line
  through the joint are seen edge-on from the front and float as hoops. As arcs of cones about the shoulder-elbow
  line, stepped down the arm, they read as the painted lames at the first try. Radii come from the cloth's own
  reach about that axis in each plate's band, plus clearance.
- Open at the first showing: 30 crossings between plates and dress and 24 between plates; square corners; no studs
  on the belt or strap; the strap's front is an arc where the painting has a V.
- Sheet: `projects/dragon-officer/review/stage3c-leather-v1.png`.
- 2026-12-02, second pass, after the user's "the simple tilted band looks good to me. Pauldrons look fine so far":
  plate and stud crossings cleared (0 between any two pieces). A lower plate tucked under the one above needs the
  upper one's radius set from it (cloth + clearance + two thicknesses + 1.2 mm), or tucking pushes it into the cloth.
  A dome on a band's wall takes the wall's own normal (square to the ring's tangent and its lean): the radial
  direction on an oval ring is up to 25 degrees off and sank a 3 mm dome 1.3 mm. Plates' lower corners drawn in as a
  quarter ellipse over the last third. 19 studs on the belt, 22 on the strap. Sheet `stage3c-leather-v2.png`.

### 2026-12-02 · Footwear · A low-heeled knee boot from the high heel's generator (Dragon Officer, stage 3d)

- Status: folded into the skill's references/footwear.md (§3) (2026-12-02)
- `tools/create_dragon_officer_boots.py` forks `create_harlequin_boots.py` for structure only (the user: not a copy;
  a pointier toe; a low block heel). A clean shell at the fourth run: 0 self-crossings, 0 against the reshaped leg.
- What turned a 10 cm heel's tables into a 4 cm one: underside and insole scaled by 0.40 with a thin sole (6 to 9 mm);
  calf strength 0.40 (the ankle rises 3.4 cm); the box's top lowered by only what the leg dropped (1.3 cm) behind and
  over the ankle, more at the instep and toe box. Lowering the counter by the heel's full 6 cm tore the back open:
  the box behind the ankle must still reach the shaft's lowest section.
- `SHAFT_N` is the number of shaft sections, not a density: left at the ankle boot's 24 the shaft's shape stopped at
  z .29 and the calf came through above it. Set it from the rim's height. The leg's ray tree needs raising too (z .52).
- The rim's turned-in facing met the shin's front at 5.5 mm off the leg; 11.5 mm off at the rim clears it.
- Toe: +45 mm, half widths drawn in from the ball, exponent 1.6: an almond in plan (54 mm wide 3 cm from the tip).
- A length read over the whole boot took the calf's back for the heel (29.2 cm); over the foot only it is 28.4 cm
  against the bare foot's 24.8, 1.3 cm of it past the toes.
- Not yet: cuff, lacing, toe cap, trim; the game's loops (floor, sneak, kneel). Sheet
  `projects/dragon-officer/review/stage3d-boots-shell-v1.png`.
- 2026-12-02, the boot's shape after the user's marks: a hump on the front where the shaft meets the vamp was the high
  heel's instep peak (z .146 at y 0) left in the box's top line; the line now only falls from the shin's front forward
  (front profile measured: one-way bend from shaft to toe). A dent in the side of the ankle was the leg column's lower
  end inside the foot box: it moved with `TUBE_LOW` (.100, .075, .055) and went at .040, under the insole's line. On a
  low heel the column can run right down; the high heel's rule (end it above the arch) is for a steep foot.
- Cuff, eyelets and laces (`DO_BootCuff`, `DO_BootEyelets`, `DO_BootLaces`): a slab on the shaft's wall with a V notch
  and a point; 9 pairs of ring eyelets 23 mm apart; cords laid on the wall point by point (a straight chord between
  eyelets dived into the round shaft: 926 crossings) and ending at the rings' rims (through the rings' middles two cords
  and the ring all crossed: 1,792). 0 crossings. Sheet `stage3e-boots-cuff-laces-v1.png`.

### 2026-12-02 · Skinning · A knee boot on the shin alone; shoulder plates weighted as Larian's (Dragon Officer, stage 4)

- Status: folded into the skill's references/footwear.md (§1), references/skinning.md ("Rigid items") (2026-12-02)
- Boots (`tools/skin_dragon_officer_boots.py`, `check_dragon_officer_boots_poses.py`, 566 poses): on `Knee_*` alone,
  0 poses with a crossing on one foot. With the heels' 20% on `Ankle_*` the shaft crossed the leg inside it in 545
  poses (the leg in a 37 cm shaft can't share the ankle's turn), for 0.5-3.6 cm less sinking. Knee alone is kept, as
  Queen's Garments' tall boots.
- The floor, sole's lowest point where the bare foot stands, this boot / the Harlequin heels that passed in game (cm):
  idle -2.1 / -1.6, walk -3.5 / -1.8, run -6.6 / -4.3, sprint -6.0 / -3.8, sneak -7.7 / -5.5, sneak walk -11.8 / -8.4,
  jump -12.8 / -9.1, kneel -15.9 / -10.9, sit -4.3 / -3.6. Deeper by 0.5 to 5 cm: the longer toe and no foot share.
- Tunic (`tools/skin_dragon_officer_tunic.py`): Larian's weights kept on the doublet; the skirt from the skin, smoothed
  35 mm and eased from the cut edge over 6 cm; bands from the dress under them; studs and rings rigid on their band's
  weights (on the dress's they dug into the band in 12 poses).
- **Larian's shoulder pads are not rigid plates** (`HUM_F_ARM_Bandit_A_Shoulderpads`, Astarion's): Scapula and Chest
  by the neck, the upper arm's twist bones over the sleeve, per vertex. Plates rigid on mixed shares crossed each other
  608-1,512 times with the arms raised. On the dress's weights under each point, smoothed 45 mm across all three
  plates: 0 with the arms raised (check_garment's pose), 350 at arms-up-100, and 142-924 plate/dress pairs in the arm
  poses (30 mm: plates cross plates; 60 mm: plates cross the dress more). To be judged in the game's own arm moves.
- The dress itself: +119 to +968 self-crossings in the arm poses and +474 in the crouch, over Larian's 485 at rest.

### 2026-12-02 · UV · An imported mesh's islands were left out of the pack (Dragon Officer, stage 5)

- Status: folded into the skill's references/uv-layout.md (Method) and references/failure-modes.md (2026-12-02); the fix still belongs in uvlib.pack_item
- `tools/uv_dragon_officer.py` (a fork of `uv_mosh_pit.py`), first pass: tunic 2,872 texels/m on the cloth at 4096,
  boots 4,359; boots' gate all zeros; the tunic has 13 overlapping cells left and its front island stretches
  0.63-3.1 (the bust and collar in one piece).
- **`uvlib.pack_item` packed every object but the dress:** 2.25 million overlapping cells, 3,056 loops outside 0-1.
  The dress is Larian's mesh from a glTF import and its UV loops are not selected; Blender's pack takes selected UVs.
  With `tool_settings.use_uv_select_sync = True` before the pack it takes the selected faces. (To move into
  `pack_item`.)
- `uvlib.lay_out` needs the tag attribute on every object: pieces made without one get an empty `DO_Region` first.
- Sheet: `projects/dragon-officer/review/stage5-uv-sheet.png`.
- 2026-12-02, the tunic's layout after the user's "cut along the princess seams": the front and back each cut into a
  centre panel and two sides along a seam line by height (through the slits, in at the waist, over the bust's point,
  out to the armhole), the stand collar cut off at the neck seam, each ring cut into a face and a back of four arcs.
  Gate all zeros; cloth 2,566 texels/m at 4096; one stretched island left (the collar's front, 0.74-2.98).
  Correction to what the user was told: the floor is 1,300 texels/m at 2048, an absolute density, not 2,600 at 4096.

### 2026-12-02 · Texturing · Base maps from two painted swatches (Dragon Officer, stage 6)

- Status: nothing to fold: the swatch method is already references/painted-textures.md §1; the boots' height steps were never looked at (2026-12-02)
- `tools/texture_dragon_officer.py` (a fork of `texture_mosh_pit.py` without wear, art and cards) and
  `render_dragon_officer_textured.py`. Swatches: red damask cloth and brown leather, 20 cm a frame, $0.066 each
  (`reference/game/dragon-officer/refpack/prompts/swatch-*.txt`). 44 s and 40 s an item.
- Tunic: cloth tilt 2.6 deg mean, leather 3.4; 1 height step. Boots: leather 4.6 deg; 47 height steps (not yet looked at).
- In the first render the vanilla shin and foot show through the boots as white patches: the render draws the whole
  body, not the masked one with `DO_Leg_Skin`. A render fault, to fix in the render script.
- Sheet: `projects/dragon-officer/review/stage6-base-maps-v1.png`.

### 2026-12-02 · Texturing · Embroidery and tooling painted over flat renders and read back as gold (Dragon Officer, stage 6)

- Status: folded into the skill's references/painted-textures.md (§5) (2026-12-02)
- Six paint-overs (tunic front and back 1440 x 2112, boots four sides 1056 x 1200, at 2.4 px/mm; $0.44; prompts
  `reference/game/dragon-officer/refpack/prompts/paint-*.txt`): image 1 our flat render, image 2 the pack view's crop.
  Every outline held except the collar's top, which the front painting reshaped.
- Read back in `tools/texture_dragon_officer.py` ("painted detail"): a gold measure on the painting (bright, green/red
  0.33-0.48 up, blue/red under 0.55), weighted over the views a texel faces; past 0.45 the texel becomes gold thread
  on the gold channel (metal 0.6, raised 0.22 mm). Leather that stays leather takes the painting's brightness over
  the render's local mean as tooling. Tunic: 451,565 cloth and 104,974 leather texels turned gold; boots 776,952.
- No test for what hides what: a texel behind another piece takes that piece's paint. Not seen to matter in the
  first renders; to check on the inner sides of the boots.
- Height steps rose (tunic 1 to 150, boots 47 to 1,140): the raised gold's edges. Not yet looked at.
- The render now draws the body as the game will with the boots on: feet, shins and knees removed, `DO_Leg_Skin`
  shown. The white patches of the first render are gone.
- Colour: the cloth's dye at 0.55 of the swatch's mean after the user's "deepen the red".
- Sheet: `projects/dragon-officer/review/stage6-painted-v1.png`. Calls so far $1.34 of $10.

### 2026-12-02 · Export · Dragon Officer Outfit 1.0.0.1: first build installed (stages 7-9)

- Status: nothing to fold: this build's record; the source mesh's crossings passed as by design are in references/modelling.md; the boots' far-level texture slide was never looked into (2026-12-02)
- `tools/export_dragon_officer.py`: tunic one mesh, 45,092 triangles, 29,612 vertices in the GLB (Larian's 485
  self-crossings passed as by design; the exporter's own check counts 277 self-intersecting faces); boots 71,348
  triangles and 45,838 vertices, plus the Skin mesh (2,604). The tunic's GLB holds an edited Larian mesh: git-ignored.
- Distance versions (`art/lods.json` copied from Harlequin): tunic 22,742 / 13,680 / 11,039; boots 9,499 and 7,915 at
  the far levels. The boots' texture slide reads 61 and 326 mm at the 99th percentile on the two far levels (surface
  2.8 and 4.1 mm): not looked into; probably the laces and eyelets collapsing.
- Built and installed as 1.0.0.1, items direct in the Tutorial Chest (no bag yet, placeholder tooltips): BM BC3 sRGB,
  NM DXT5, PM and MSK DXT1, 4096; `Version64` decodes to 1.0.0.1; installed pak matches the build; one mod-list
  entry, 24 others kept.
- Not yet seen in game. Not done: the tunic's body masks beyond the underwear set, the vial, the maker's badge, the
  collar's V, icons, bag, text.

### 2026-12-02 · In game · Dragon Officer 1.0.0.1 seen; 1.0.0.2 answers three faults

- Status: folded into the skill's references/skinning.md ("Short skinned skirts"), references/painted-textures.md (§5), references/modelling.md and references/failure-modes.md (2026-12-02)
- The user on 1.0.0.1: "Over all this looks pretty good". Faults: skin through the skirt at the thighs in the sneak
  walk; from behind in the sneak the skirt parts between the legs "almost like she is wearing shorts"; the painted gold
  round the boots' tops, heels and toe tips, the collar and the dress's lower edges "inconsistent and broken in places".
- **Thighs:** as the Sock Hop dress: `Thighs` masked, the thighs back below z .95 as `DO_Thigh_Skin`
  (`tools/create_dragon_officer_thighs.py`: `meshlib.skin_piece` with the region codes zeroed above the cut), exported
  as the tunic's Skin mesh. Nothing is drawn between z .95 and the slits' apex at .977.
- **The parting:** each half of the skirt followed its own thigh right to the middle. Toward the middle a skirt point
  now takes the mean of its weights and the same weights for the other leg (half and half at the centre line, its own
  from 13 cm out) (`skin_dragon_officer_tunic.py`).
- **A painted border is drawn from the mesh instead.** Two paintings of one border from two sides never agree where
  they meet. Hem, collar, sleeve-band and cuff borders and the toe cap's edge are cleared of paint and drawn at one
  distance from their edge (open edges of the cloth, a slab's sharp edges, a distance from the toe's tip); the heel
  counter's arcs are dropped; the remaining painted gold is closed by a 2-texel dilate and erode in the atlas
  (101,201 and 80,029 texels added). Free-form work stays painted. Sheet `stage6-painted-v2-borders.png`.
- Left as seen in the close renders: stubs of the painted cuff outline beside the drawn lines; a second painted arc
  inside the toe cap.
- 1.0.0.2 built and installed (pak matches; one entry; the mod list now holds 19 others, the user's own change).
- 2026-12-02, 1.0.0.2: the user saw "an unusual vertical ridge below the collar" (her right; the dragon hides her left).
  Measured on rays from the front: the cloth steps forward 9 mm in 2 cm beside the neck (y 41, 45, 50 mm at x -70, -60,
  -50, z 1.50), and **the untouched Larian doublet has the same step**; the bust's lift added a 3 mm crest below it.
  A source garment's own structure comes along with it: read the source's surface for steps before building on it.
  Relaxed in `create_dragon_officer_dress.py` (355 points, forward and back only, 40 passes, kept 3 mm off the skin):
  sharpest bend at z 1.50 from 4 to 2.1 mm a cm. Tunic stages rerun; 1.0.0.3 built and installed. After the relayout
  the tunic's layout has 1 overlapping cell and the relief map 2,408 height steps (the drawn borders' hard edges): open.

### 2026-12-02 · Texturing · Painted gold kept only where it is free-form; everything regular drawn (Dragon Officer 1.0.0.4)

- Status: folded into the skill's references/painted-textures.md (§5), references/modelling.md (bust clearance), references/skinning.md ("Short skinned skirts") and references/failure-modes.md (2026-12-02)
- The user on 1.0.0.3: the embroidery "looks good on casual inspection but when you look at the details it's kind of
  all over the place ... I am not sure what the solution is here if the AI image editing can't really detect edges?"
  (hem scroll fragments on the side, a gold line ending half way round a shoulder plate, a warped key band); a pink dot
  on her left breast; the legs through the skirt's bottom when running, front and rear.
- **It was the method, not the model's edges.** Two views of a round garment paint its sides at a slant from both, a
  texel behind another piece takes that piece's paint, and a border painted from two sides never meets itself. What
  `texture_dragon_officer.py` does now:
  - a view paints only what faces it within about 50 degrees (`FACING` 0.64);
  - painted gold is kept on the dress only in windows of free-form work on open cloth (chest scrollwork, the two
    dragons, the collar, the hem's corner scrolls), read without the facing limit there;
  - everything regular is drawn from the mesh: hem, collar, cuff and plate edges, the toe cap's edge, the sleeves' key
    band as a meander in (arc length, distance from the edge), and the princess seams' piping on the layout's own seam
    curve. Nothing painted is kept on the pauldrons or sleeves.
- Traps on the way: a piping fitted to the painted line's middle wandered 34 mm and doubled; a window read off a render
  cut the small dragon (measure a motif's place in the painting itself: x 46-113 mm, z 1.435-1.50); the dragon is
  several separate painted shapes, so "the largest patch" kept a horn or the piping (5,193 px against 3,473): the
  rule that worked is every patch that touches none of the window's sides.
- **Pink dot:** the skin's point through the cloth over the bust. A clearance pass over the front of the chest only
  (4.5 mm, points and face middles: 88 moves); run over the whole torso it pushed the side off the arm's skin and made
  1,949 crossings.
- **Run clipping** came from 1.0.0.2's weights (the skirt's middle shared between both legs out to 13 cm): a thigh then
  leaves the cloth that no longer follows it. Narrowed to 5 cm. A skinned skirt cannot both span the legs and follow
  each one; the game's cloth is the route that can (offered to the user, not started).
- 1.0.0.4 built and installed. Sheet `projects/dragon-officer/review/stage6-painted-v3.png`.

### 2026-12-02 · In game · Dragon Officer 1.0.0.4 "close to perfect"; 1.0.0.5 cleans the last gold faults

- Status: folded into the skill's references/painted-textures.md (§5), references/accessories.md (§10: rings, vials, rigid hanging things), references/cloth.md (§1), references/footwear.md (§1), references/uv-layout.md and references/texturing.md (badge), references/release.md (§1-§3), docs/modio-listing-template.md, shared/badge/README.md and references/failure-modes.md (2026-12-02); the release steps are this outfit's record
- The user on 1.0.0.4: "This looks close to perfect"; "The clipping issue is largely resolved and I'm satisfied with the
  results" (the skirt stays skinned, its middle shared between the legs out to 5 cm). Faults: the toe caps' gold uneven
  side to side; the front's seam piping stopping short of the slits; a gold dot by the collar; stray gold marks on the
  back by both shoulder plates.
- **Toe caps:** front and side paintings each drew their own cap and met unevenly. The cap now takes the front painting
  alone, whatever way a texel faces: one picture, one design.
- **Piping into the slit:** each slit's apex is read from the hem's own edge and the seam curve moved to pass through it
  (full shift at the apex, none 12 cm up).
- **Strays on the back:** the "collar" keep-zone was everything above z 1.49, which is also the shoulders behind the
  plates; it is now the collar's own band (|x| under 85 mm).
- **Specks:** a filter on the painted gold (density in 15- and 27-texel boxes, and a blob with an empty ring round it).
  **Run it before anything is drawn:** after, it ate the drawn lines' ends at the corners of texture islands, where a
  box is mostly empty space, and the piping stopped 8 mm short however far it was drawn.
- A stud sat in the middle of a hip ring: studs are skipped within 22 mm of a ring.
- 1.0.0.5 built and installed. Sheet `projects/dragon-officer/review/stage6-painted-v4-fixes.png`.
- 2026-12-02, 1.0.0.5 in game: "the only thing I see still incorrect is that stray gold dot at the collar"; seen "on
  humans, tieflings, and elves/drow and it looks good". The dot (a 9-cell patch at x -28 mm, z 1.523, 3.5 mm across)
  had passed the texel filters, and a grouping in front view missed it: there the collar stands in front of the cloth
  under it and the dot read as part of the collar's scroll. **Group painted patches in space, not in a view:** on a
  1.5 mm grid of touching cells, groups under 30 cells near the collar go. Found by rendering the user's own
  three-quarter view of the collar, then reading the dot's place off that render. 1.0.0.6 built and installed.
- 2026-12-02, 1.0.0.6 in game (the user): "two floating gold clips or rings near the belt". The hip rings lay flat on
  the strap 4 mm off its face [measured] with nothing holding them or hanging from them. **A ring needs something that
  holds it and something it carries:** each now hangs under the strap in a riveted leather keeper (top wire 0.3 mm off
  the leather) and carries a vial (the user: "two vials, a different color for each -- like red and blue").
- Vials (`tools/create_dragon_officer_leather.py`, DO_VialL/R): jump ring, two links, gold cap, teardrop bulb, gold
  tip, one solid of revolution with the bulb's faces tagged (DO_Region 5); wires rest on each other with 0.1 mm of
  slack so none counts as crossing. A bulb widest at its middle read as a bauble; widest low reads as a flask. It hangs
  leaned out of plumb (13.5 deg) until it rests 3 mm off the dress. Bulbs are opaque gloss (roughness 0.15) on dye
  channels Custom_1 (red, her left) and Custom_2 (blue) [mine]; not the glass material.
- **Repainting after a piece moves:** the paint-overs were made with the rings higher, and read back they left a gold
  ring and shadow on the strap beside each ring's new place. The strap takes no paint within 45 mm of a ring.
- **A rigid hanging thing that spans two differently weighted zones clips in bends, however it is weighted.** The strap
  at the ring follows Spine1 (0.62); the skirt under the bulb follows the pelvis. On the strap's weights the bulb enters
  the dress in 6 of 22 test poses (pelvis tilt/twist, spine back/twist, sit, kneel), clean in walk and stride. Half the
  dress's weights: the chain goes through the ring in 15 poses. A blend stepping down the chain: links through each
  other in the walk. Kept: rigid on the strap's weights.
- Swing (the user wants the vial to "freely move with gravity and motion if possible"): at rest the vials hang 2-18 mm
  outside the body's cloth colliders (z 1.03-1.13, front, x 0.09) [measured, scratch script], so game cloth could
  carry them there. Costs found: the builder refuses glass as cloth and refuses distance versions on an item with a
  cloth mesh (the tunic is 50,284 triangles), and a rigid shape moved by cloth particles may shear. Not built; put to
  the user.
- 1.0.0.7 built and installed (vials skinned). Sheet `projects/dragon-officer/review/stage6-vials.png`.
- 2026-12-02, the user: "Go ahead and build a swing test tunic". Two test tunics in the same mod
  (`projects/dragon-officer-swing-a`, `-b`, `tools/export_dragon_officer_swing.py`): the vials as one Cloth mesh (jump
  rings red 0) moved by a 16-particle proxy, per vial a strip 12 mm wide with rows at the jump ring (pinned), mid chain,
  the cap's top and the tip, so one 63 mm span carries the whole flask. A: `AnimDriveSpringForce` 5, `Damping` .02;
  B: 40, .05 [mine]. No distance versions. Built table: 3,308 rows. 1.0.0.8 installed; not seen in game yet.
  Remove both projects from `projects/dragon-officer/bundle.json` before any release.
- 2026-12-02, 1.0.0.8 in game (the user): "the test vials look like they warp around. I would say let's forget about
  this." **A rigid object on the game's cloth warps, even on a proxy with one span over the whole object** (A drive 5 and
  B drive 40 both). Dead end: hanging rigid things ship skinned. The swing projects are out of the bundle (folders and
  `tools/export_dragon_officer_swing.py` kept as the record).
- The user: "drop the blue vial, let's just go with a single one on her left". The right ring and keeper went with it
  [mine: a ring that carries nothing was the first complaint]; the stud under it is back. 1.0.0.9 built and installed.
- The user, of the inspection window: her right foot "lifted up like she's stepping on something". Cause: the boots are
  rigid on the shin (Knee_* only, as Queen's Garments' are), and the standing idle bends the right ankle 6-9 deg (human;
  elf 4-7, and the elf's left -10 to -12). A sole rigid with the shin then tips: points 17 cm either side of the ankle
  move 18-30 mm up and 16-24 down, against under 7 mm for a sole that follows the ankle [measured, HUM_F and ELF_F
  IDLE_Still_Peace_01]. Not a game fault; the cost of a boot with no ankle joint. Not changed (the user: "this isn't
  super important"). **Tell the user at the plan what a shin-rigid heeled boot costs in the idle.**
- 2026-12-02, maker's badge (the user: "Let's move on"): pressed into the belt's back at its middle (press 0.17,
  roughness +0.14, darker 0.30 [mine, brown leather]). Its patch moves to free room after the pack
  (`tools/uv_dragon_officer.py`, in the same run): 10 and 9 texels a mm found no free rectangle in a 50%-full atlas, 8
  did (`--badge-texels`). Beside the middle two belt studs sat on the lettering, so it is centred and the studs within
  34 mm are left out; the belt's UV cuts moved half a length so the middle lies inside one piece.
  **Taking a piece off uncovers what the paint-overs painted there:** the removed studs came back as flat gold discs on
  the badge; the belt takes no paint within 45 mm of its back's middle. 1.0.0.10 built and installed. Sheet
  `projects/dragon-officer/review/stage6-badge.png`. Not seen in game yet (check the reading direction).
- 2026-12-02, the user, of the badge with the studs left out: "I would put the studs on top of the badge. That's
  fine". **Don't break a row of hardware for the badge: the badge goes under it.** Studs restored (19 on the belt);
  1.0.0.11 built and installed.
- 2026-12-02, icons and bag (the user: "That is fine" to the names and the kit bag): three calls through the image API
  ($0.17; $1.58 of $10), Harlequin's shared prompt, references from `tools/render_dragon_officer_icon_refs.py`, fitted by
  `tools/fit_icons.py` (fill 0.92). Container "Dragon Officer Kit Bag" (a dispatch satchel with a gold dragon clasp),
  frame #CE84A2, in the tunic's `loot.json`; item and Mod Manager text written (249 characters; the first draft was 255
  and the build warned). 1.0.0.12 built and installed. Sheet `projects/dragon-officer/review/icons-v1.png`.
- 2026-12-02, the user: "Avoid calling out specific colors in the tooltip text since the player can change the
  coloring". **Tooltips name materials and shapes, never colours.** Tunic and boots rewritten; 1.0.0.13 installed.
- 2026-12-02, thumbnail (the user: "Look at the `TestTav` save game and use `Maddala Deadeye`"): Harlequin's recipe
  (save copy read by name, dressed-body render + saved portrait, one paint pass, `tools/compose_thumbnail.py`); first
  candidate used, $0.07. Two lessons: `render_hero.py` must give `_Skin` meshes the skin material (the thigh piece drew
  the tunic's atlas on her legs; Harlequin's copy lacked it), and a two-item outfit fills the composer's third panel
  with its bag (`container-icon/<Name>` as the icon name). `projects/dragon-officer/thumbnail-brief.md`.
- 2026-12-02, turnaround (the user: "I need a turn-around shot as well"): Harlequin's recipe, one call at 2560 x 1024,
  first candidate used ($0.07; $1.72 of $10). `projects/dragon-officer/art/promo/DragonOfficerOutfit-MaddalaDeadeye-360-Tpose*.png`
  and its `-prompt.txt`.
- 2026-12-02, listing drafted (the user: "go ahead with the mod.io listing draft"):
  `projects/dragon-officer/publishing/modio-listing.md` + `modio-description.html`. Not published. Open: whether
  Maddala Deadeye's head or hair come from an appearance mod (credits), half-elves not named among the races seen.
- 2026-12-02, Toolkit identity (the user: "toolkit project created", named `DragonOfficerOutfit` at my suggestion):
  adopted folder `DragonOfficerOutfit_f66eb233-846c-42a2-8ab9-a248e69161c5` and its UUID in `bundle.json`; 1.0.0.14
  built, synced (`outfit.py toolkit --apply`, logo and thumbnail in), deployed. The old test identity (df7468bf) was
  retired by hand as the Harlequin trap says: profile entry removed (21 -> 20 entries, others unchanged), its two paks
  moved to `projects/dragon-officer/dist/deployment-backups/20261202-154545-retire-test-identity/`. Half-elves seen in
  game (the user); Maddala Deadeye is all vanilla assets, so the listing has no credits.
- 2026-12-02, Dragon Officer Publish Local 1.0.0.15 audited (`tools/audit_publish_local.py dragon-officer`): only the
  three expected differences, logo identical, MD5 d0412c7f397deb5fbeb10ef58f2a6784; profile raised (backup with a copy
  of the pak in `projects/dragon-officer/dist/deployment-backups/20261202-154840-raise-1.0.0.15/`). Next build > 1.0.0.15.
- 2026-12-02, Outfit Pack (the user: "go ahead and integrate it into the outfit pack too"): `dragon-officer` added to
  `projects/outfit-pack/collection.json`, nine outfits and 30 items, summary 228 characters, listing updated. Pack
  1.0.0.14 built (its Dragon Officer meshes and textures byte-identical to the outfit's own build, 12 files), synced to
  the Toolkit and installed. The pack's workspace was still at 1.0.0.13: Harlequin's Publish Local of the pack had not
  been run. Awaiting Publish Local (-> 1.0.0.15).
- 2026-12-02, Outfit Pack Publish Local 1.0.0.15 audited: only the three expected differences (550 files), logo
  identical, MD5 6c9ee012a320f98db410a560ef0fa158; profile raised (backup
  `projects/outfit-pack/dist/deployment-backups/`). Next pack build > 1.0.0.15. Not live.

### 2026-12-03: the Outfit Pack carries released outfits only (Packaging)

- The user: the pack had "too many outfits ... that have not yet been released"; it should follow each release on a
  regular cadence, not ad hoc. Pack updates follow each outfit's release. Mulhorandi Priestess and Harlequin left the
  pack (1.0.0.19); Dragon Officer stays, as it ships on 2026-12-04.
- Trap: the pack built from each outfit's working source, so test builds and unreleased work went straight in
  (Sock Hop's held 1.0.0.38 would have, too). Fix: `collection.json` `released` holds each outfit's released build and
  a fingerprint of its item projects; the build refuses while an outfit differs, and `outfit.py pack-release` records a
  release (`bg3outfits/bundle.py`, tests `test_collection_takes_outfits_only_as_released`,
  `test_pack_release_adds_a_new_outfit_and_refuses_bad_input`; steps in `docs/windows-workflow.md`).
- The fingerprint leaves out the bundle's own `bundle.json` (version, text) and promo art: Mosh Pit's and Hello
  Owlie's versions were raised after their publishes, and a whole-bundle hash called them changed.
- Checked before recording (pack 1.0.0.18 against each outfit's live pak, meshes, textures, stats, bag tables, text
  and templates): Aerobics 1.0.0.29, Y2K 1.0.0.23, Sock Hop (1.0.0.38 installed, same items as live 1.0.0.36), Mosh
  Pit 1.0.0.18 and Hello Owlie 1.0.0.25 identical. Derethee: meshes identical to live 1.0.0.31, but the pack's items
  are Common with the pink frame and trimmed tooltips (later polish never sent to mod.io).
- Same day, the user: "I want the pack to contain the currently released version of Derethee". Building from
  source can't give that: Derethee's source is at 1.1.0.26 and the builder changed since 1.0.0.31 (Common default,
  distance versions, framed icons). So the collection now builds from each outfit's released pak, not its source:
  `released` records the pak (kept in `projects/outfit-pack/releases/`, git-ignored) and its sha256; the build
  converts each pak's LSF to LSX (`divine -a convert-resources -i lsf -o lsx`), renames `Public/<its folder>/`
  paths to the pack's and merges (`assemble_collection` in `bg3outfits/bundle.py`). The fingerprint check and the
  `bodies` map are gone: a release carries only its own bodies. Unreleased work can no longer block a pack build.
- Status: open

### 2026-12-03 · Plan · A tucked fan: only the back's centre clears the hands (Kunoichi, stage 1)

- A rigid fan of about 30 cm, tucked in the belt at the front of the hip as the source shows, is entered by the wrist in the
  HUM_F walk (−25 mm). Laid diagonally across the seat or along the back belt, it is grazed by the ELF_F walk's elbow
  (0 and 3 mm). Upright at the back's centre (|x| ≤ 0.04), it clears every loop by 98 mm or more. Boxes and numbers:
  `projects/kunoichi/reference/pack/objects.md`, "Fan placement".
- The user put it in its own Underwear item with the headband, so it needs its own holder when worn without the skirt.
- Status: open (the sit is not checked yet)

### 2026-12-03 · Reference pack · The body renders' centre row is 91.65 cm (Kunoichi, step 2)

- The 2048 × 2560 HUM_F body views (`tools/refpack_body_views.py`, copied between outfits) put z 91.65 cm at the centre
  row, 1.3 px/mm. I guessed 95.2 from the picture, so heights read and marks were drawn 3.55 cm high. The pictures and marks
  still agreed with each other, so nothing was repainted, but every number had to be corrected. Check before reading
  anything: `tools/refpack_drift.py` must print the body's bottom at 0.0 cm.
- A tracer for a red-and-white outfit: `tools/refpack_trace_red.py`. The existing `refpack_trace.py` and
  `refpack_side_heights.py` only know blue, dark and cream.
- Status: open

### 2026-12-03 · Modelling · A slit skirt as one tube with one hem; piping beside the edge, not on it (Kunoichi, stage 3)

- An apron, two side panels and a back panel with slits between them are one cloth: the plumb tube (hull of each
  section, run down from the belt) with one closed hem curve that rises to each slit's top and falls to each point.
  Rows are level, and each column ends exactly on its top edge and its hem, stitched to its neighbour by z (quads where
  rows pair, triangles where they don't), so both edges are clean lines and nothing is clipped
  (`tools/create_kunoichi_skirt.py`).
- The plumb hull copies the body's flat faces as vertical facets down the cloth. Keeping each row's lowest 20
  harmonics round the body and moving it out by its worst shortfall (2.2 mm at most, 1.1 median) took them out.
- Piping centred on the cloth's edge crossed it 3,413 times. Moved off the edge in the cloth's own surface by its
  radius, it crosses none. One tube per edge, stopped short of each corner. At a point, stop at r / tan(angle / 2).
  At a slit's top, both tubes are moved into the notch, towards each other, so stop at (2r + 1.5 mm) / sin(angle / 2).
- A cord on a seat that slopes out under it: take the largest radius over the cord's own height, or its lower side
  sits inside the skirt (79 vertices at the back).
- Status: folded into the skill's references/garment-details.md ("2. Seams, edges and hems", "6. Worked examples") (2026-12-06)

### 2026-12-03 · Modelling · A halter wrap top: taut only where the cloth is, snug at the neck, rows for steep edges (Kunoichi, stage 3)
- **Hull each column only between the cloth's own edges.** A column hull from the hem up to the neck put the upper chest
  17-34 mm off the body and lifted the hem band 14-22 mm off the ribs. Limited to the span from the hem band's top
  edge to the column's own top edge, the band sits on the ribs and the panel runs straight from the bust to its
  neckline (`tools/create_kunoichi_top.py`, `VH`).
- **Near the neck, leave the hull for the snug surface.** The section hull bridges the shoulder above the armpit, and
  the halter's neck loop rode out over it like a standing collar. Blended to the body/neck surface (no hull) from
  z 1.47 to 1.53, the loop sits on the neck (clay `projects/kunoichi/review/top-clay.png`).
- **When an edge runs almost parallel to the columns, use level rows.** Near the shoulder the armhole is almost a
  constant angle, so constant-angle columns jumped from a top at pack 155 to 145 between neighbours. Level rows,
  each ending exactly on the neckline, armhole or side plane, give a clean edge (`shell_left`, `angle_ladder`).
- **An end hidden under another band is cut square.** Cut along the band on top, the slanted end's cap fan folded
  back through its first rows (28 crossings). A square cut at the middle line's crossing cleared them, and the corners
  stay 7 mm inside the band above.
- Measure the side edge in the side views. Mine read y 0.5 cm; the painted red ends at y 5.3-5.8 cm in both views.
- Status: folded into the skill's references/garment-details.md ("2. Seams, edges and hems": an end hidden under a band is cut square; "6. Worked examples": halter wrap top) (2026-12-06)

### 2026-12-03 · Modelling · Side lacing and cords on a taut hull (Kunoichi top, stage 3)
- Cords laid on the taut shell, lifted over the bands' thickness, bridge the spine hollow as a tied cord does. Where
  one cord crosses another, it rides over it with a smooth lift of 2r + 0.6 mm near the crossing
  (`tools/create_kunoichi_top.py`, `lay`).
- **A cord that runs on past an eyelet is one tube.** The lace and the cord to the side bow were built as two pieces
  meeting at the eyelet, and they crossed each other there.
- **Tassels below the waist need their own direction.** A plumb tail's tassel ran 15 mm into the hip flare below
  the waist. Each tassel now aims at a point 4.5 cm lower that is pushed clear of the body (`clear_body`,
  `kunoichi_lib.bow(tassel_down=)`).
- The painted side views open the hem band at each side (front piece to the panel's edge, back band ending at
  y -2.5 cm), with the lacing across the 8.4 cm gap; made as two band pieces.
- Remaining cord crossings are all within 3 cm of a knot (the cords and loops meeting at the tie), by design.
- Status: folded into the skill's references/garment-details.md ("3. Gathers, ties and pulls", Cords) (2026-12-06)

### 2026-12-03 · Modelling · A fan at the back on a hip cord; a headband's tails (Kunoichi accessories, stage 3)
- **Fan:** a stadium loft (widths 3.2 to 6.0 cm, 2 cm thick) set on a tangent line behind the back's outermost
  profile, leaning 17.7° top-in. Because the lower back curves in, its top stands 3.5 cm off the back; the painting
  shows about 1.5. Shortened to pack 98-120 (painted 98.5-122.5) so the top's back tassels clear it
  (`tools/create_kunoichi_accessories.py`).
- **The hip cord holding it is the convex hull of everything under it, fan included** (`hull_radii`): it rides
  1.2 cm over the belt and 2.8 cm over the belt bow in front, and crosses nothing.
- **The headband reuses the Aerobics sweatband method** unchanged (inner face off the median of 31 heads, the
  largest head at least 1.2 mm under the outer face). `ml.gltf_mesh` moved to meshlib for it: the second copy.
- **A ribbon tail's slanted point: taper the width from the inner edge, don't cut the end.** A slanted end cap
  folded over itself; narrowing the ribbon over its last 3.5 cm gives the same point with no fold.
- **Tails leave the knot already apart** (1.35 cm either side of centre); closer, they crossed each other below the
  knot. All remaining crossings are inside the knot (z 1.707-1.731, knot 1.708-1.736).
- Status: folded into the skill's references/accessories.md ("1. Plan": rear centre; "4. Chains and ropes": a holding cord is the hull of what is under it) and references/garment-details.md ("3. Gathers, ties and pulls": tails apart, tapered point; "6. Worked examples") (2026-12-06)

### 2026-12-04 · Modelling · Stirrup leggings from the body's own faces; a thong sandal over them (Kunoichi footwear, stage 3)
- **A skin-tight legging is the body's own leg faces pushed out** (`tools/create_kunoichi_footwear.py`): `ml.skin_piece`
  on thighs, knees, shins and feet (Phong-tessellated once), welded by place, 2 mm out along smooth normals. It keeps the
  body's weights, so it can't part from the leg. 0 self-crossings, 1.1 mm least to the thigh it doesn't mask.
- **Openings are plane cuts that split triangles** (`split`: one edge-midpoint cache per plane, both sides kept, faces
  chosen afterwards by centroid). The heel opening is the region behind a slanted plane AND below the ankle strap's
  plane, so the strap hides the corner.
- **An open heel shows the ankle above the feet region.** The shins come into the lifted skin piece too, and the lift
  fades out by z .20 instead of .095. Masks: feet, shins, knees.
- **Lay a strap with rays from outside, never with nearest points.** Nearest-point projection gathered eight stations on
  the legging's cut edge behind the toes, and the strap folded (142 self-crossings). Rays from above that tilt out to the
  side as the strap runs down the foot give one point each. Smooth, re-lay by the same rays, resample to even 3 mm
  stations, smooth the normals, and then settle (lifts smoothed, so they make no kinks). Result: 0 self-crossings, lift
  0.9-1.5 mm.
- **A thong's knot sits level with the toes' tops**, not down in the web. From the web floor (z .034) the strap climbed
  11 mm in a few mm of run and folded.
- **Clay needs the item's masks** (`refpack_clay.py --clay-mask=150,36,15`): without them, the bare feet and ankles
  showed through as pale blotches that were not in the model.
- Status: folded into the skill's references/footwear.md ("1. Plan" table row, "3. Model": skin-tight legging, straps laid by rays) (2026-12-06)

### 2026-12-04, Kunoichi stage 4: skinning all three items (`tools/skin_kunoichi.py`, `tools/check_kunoichi_poses.py`)

- **Headband tails: Head_M for only a short drop below the knot.** Blended from Head_M at the knot to what lies under
  them at the point where they first touch (27 cm down), the tails followed the head when it bowed. In landings and falls
  they swept through the nape bow (510-550 pairs) and stood off the bowed head like boards. With Head_M over the first
  25 mm [mine] and the weights of whatever lies under them (neck, strap, back) below that, they lie along the back.
- **A thong or strap on a foot takes the weights of the surface under it, not a Gaussian.** A 10 mm Gaussian over
  the legging let the instep's bend through the thong in the jump (922 pairs). The sole keeps the Gaussian, read over
  the lifted foot as well as the legging, so it bends with the toes.
- **Measure skin through a top before reading it off a render.** On the halter's upper outer edge, in the game's
  fall, flowers, landing and jump, the posed renders showed a jagged patch of skin where the top should be. Three
  weight changes did nothing: the source's arm limit (0.65 to all), and weights read straight through the shell where
  it bridges a hollow. Measured, nothing was wrong: in those frames the top above z 1.42 stays 6-10 mm off the skin
  (p1 3-6 mm), at most 5 skin vertices come through it (4.5 mm, flowers only), no face flips, and Blender's posing
  matches numpy's to 0.0 mm. Seen from above, as the torso leans forward, the shoulder hides that part of the top.
  So measure the gap to the skin in that frame first, and change weights only once the skin is shown to come through
  (tools/check_kunoichi_poses.py, scratch measures 2026-12-04; the ray-cast weights were taken out of
  tools/skin_kunoichi.py).
- **Skinned panels in deep hip bends leave their piping and tassels in the air.** In the crouch and the fall the apron
  and side panels go into the thighs, and their piping and tassels stay outside, as a floating cord. The panels' weights
  turn with the thigh only at the hem: next try is the Pop Princess pleats' rule (fully with the thigh from the hip
  crease down).
- **Skinned headband tails lie flat along a back that is level.** In the sneak the torso is near horizontal, and tails
  on the back's weights stand out behind it like plates. Cloth tails (Dorothy since 1.0.0.8) would hang. The user
  chose cloth (2026-12-04): tools/preview_kunoichi_tails.py drops them.
- **A ribbon built as a closed tube can't self-collide in Blender's cloth.** The tails are a closed ribbon 1.2 mm thick;
  with self-collision at 1 mm their two faces threw each other apart into a crumpled heap (edges stretched 0.53 to
  4.5 times). Without it they hang (0.90-1.08). Turn self-collision off for a thin closed part.
- **Hanging tails need colliders wherever the body moves under them, and Blender can't preview them against capsules.**
  Dropped from the knot with the body's own set plus a neck capsule and a nape-bow sphere, the Kunoichi tails hang
  right at rest and in the idle (no free vertex inside the body; 14-20 pairs through the bow). In the sneak the torso
  pitches under them and they fell through the shoulder (1,281-1,658 vertices inside), since nothing covers the upper
  back above the body's chest sphere. With capsules there, Blender's cloth threw the ribbon into a tangle (edges 16-80
  times rest) whatever the move's speed (1 or 3 s), collision distance (1 or 2 mm), the colliders' inner thickness
  (10-50 mm, identical results), the bow sphere (none, 20, 30 mm) or the steps (12/4 to 30/10). The pinned part never
  enters a collider; the free part only grazes the shoulder capsule. Not settled: whether the game does the same
  (tools/preview_kunoichi_tails.py; the game also drives cloth toward its skinned shape, which Blender doesn't).
  The user chose an A/B in game (2026-12-04): at the build, the accessories ship twice in one bag, with and without
  the upper-back capsules, and the sneak decides.

2026-12-04, Kunoichi stage 5 (tools/uv_kunoichi.py, projects/kunoichi/review/stage5-uv-*.json):
- **Cut a legging into front and back down each leg's own sides.** A fixed y (the Harlequin stockings' -0.040) ran
  across the Achilles at a slant on a leg made of the body's faces and folded there (18 cells at 2048; the local
  re-solve made it 205). The centre of each leg's section at every 1 cm, y above or below it, gave 0.
- **A thigh-high legging needs 4096.** 5,334 cm2 of legging got 1,881 texels/m at 2048 and 4,251 at 4096.
- **Leave room for the badge in the full layout, not after.** At 64% fill the clothes atlas had no free room for the
  patch even at 8 texels a mm (593 x 337 px). Scaling the packed atlas to 0.9 left strips 410 px wide on two edges for
  10% less density (main 4,693 to 4,224 texels/m). A better way would reserve the block before the pack.
- **Split the arm out of "x body".** In the idle the hanging arm presses against the side lacing (82 pairs). Counted
  together with the torso, it hides whether any torso skin comes through.

### 2026-12-04 · Release · A Patreon for BG3 mods is a tip jar; the image API stops at 3:1 (Patreon page)

Larian's BG3 Fan Content Terms defer to Wizards' Fan Content Policy (fan content free to all, donations fine), and
Nexus's donation rules ban early access and paid content and links to pages that offer them. So the page offers
nothing paid: one $3 "Supporter" tier with Patreon's General Support benefit and a supporters-list shout-out (the user:
"Keep $3"). Graphics: four style tests at $0.044 each, the user picked pixel art; the cover had to be widened past
the API's 3:1 limit by outpainting each side on its own and blending the joins. Patreon's layout-editor Publish saved
the cover without launching the page. Evidence: docs/patreon-page.md, docs/patreon/.
- Status: folded into the bg3-mod-publish skill's references/patreon.md (new), SKILL.md (rules, route table,
  description), references/nexus.md (banner wider than 3:1) and docs/reference-pack-workflow.md (sizes tested on 2.6)
  (2026-12-04)

### 2026-12-04 · Texture · Kunoichi stage 6: a trial's previews, mirrored lettering, eyelets found from the cords
- A texture script's trial run (`--out`) must keep its previews beside its maps: `texture_kunoichi.py` first wrote them to
  the shared cache, and two gloss trials overwrote the built previews. Fixed (`PREV = OUT or CACHE`).
- The badge's reading direction is set reversed in the mirror-handed workbench (BX = +y here) so it reads in game; the
  renderer's flip shows it as the game will (`projects/kunoichi/review/stage6-textures.png`).
- Painted eyelets are placed where the lacing cords end on the panel. Measure that gap: the cords stopped 3.8 mm off, so a
  2.5 mm search found none; at 4.5 mm, six holes at the three planned heights a side.
- Leaves and ribs of a closed fan need a clear tone step: on the same dark red they read as one striped stick; leaves
  at the satin's red, ribs 30% of each pitch.
- Status: folded into the skill's references/pipeline-scripts.md (trial previews beside the maps), references/texturing.md ("Painted hardware found from the mesh", tone step between parts of one colour); mirrored lettering already in references/painted-textures.md §3 (2026-12-06)

### 2026-12-04 · Texture · Satin folds on Kunoichi: fan seams, crowding at the anchor, wrinkles that crumple
- The user found the plain satin "plain" and asked for folds from the source and the Sock Hop scarf. Folds fan from the
  belt knot, the hips, the back centre, the wrap's corner and the halter neck (`FANS` in `tools/texture_kunoichi.py`),
  0.078 deep for their spacing (the scarf's 0.7 mm over 9 mm). Sheet: `projects/kunoichi/review/stage6-satin-folds.png`.
- `tl.fan_folds` steps in two places (1157, then 2530 stepped texels): where its angle wraps (the ridge and its fade
  noise both jump), and near the anchor, where bend-0 folds crowd: slope ~ pi x depth/spacing x r0/r, over 45 degrees
  inside about 0.8 r0. Fix: a whole number of folds round the anchor, the start fade at 0.5-1.0 r0, and the points
  turned so the wrap points off the cloth (`turn_to`). 0 steps after.
- The scarf's wrinkles (0.5 mm, 9-15 mm across) scaled up to big panels crumple them like crinkled leather, and on
  narrow tails they read as wood grain. Large satin panels want broad folds and faint long wrinkles (0.25 mm, 35 mm
  across). Not yet seen in game.
- Badge (same day): the user wants it "discretely on the right hip like we've done for some others", so it moved
  from the side panel to the back of her right hip under the belt, darker tone on tone as on Pop Princess. A panel's
  seam carried up to the waist bounds the patch: find the UV seam's x at the label's height before choosing its place
  (here x -98 to -107, so the label went 7 mm in). `projects/kunoichi/review/stage6-badge-right-hip.png`.
- Status: folded into the skill's references/folds.md §5 step 3 (where a fan steps and the fix; satin fans) and references/painted-textures.md §3 (badge between seams) and §6 (wrinkle scale for big panels, not yet seen in game) (2026-12-06)

### 2026-12-04 · Export · Kunoichi 1.0.0.1: rest joints, a skin piece's toe UVs, an A/B by a second project
- `tools/export_kunoichi.py`. The export refused the clothes on 3732 crossing pairs at rest: the knots and tied cords
  (belt 1042, side lacing 2296, bow 364, brief 30), the same as stage 4's rest baseline (`projects/kunoichi/review/
  stage4-poses.json`). Pass that baseline as `joints`; read it off the stage 4 report, not the error.
- The clothes are 64,999 vertices in the GLB, 536 under the 16-bit limit. Any added piece goes in a second mesh.
- A skin piece cut from HUM_F's feet keeps the body's toe-tip faces, which collapse to one UV point in Larian's layout
  (the body has them at z 9 mm). `exportlib` now reports that as a warning on `_Skin` meshes only.
- Footwear with a skin piece takes `"keep": ["Skin"]` in `art/lods.json` (as `mulhorandi-sandals`), or the LODs
  simplify Larian's feet.
- A loot container with `icon_frame` refuses to build without `art/container-icon/`: dropped for the first test build,
  to restore with the icons.
- The A/B of the tails' colliders is a second project (`kunoichi-accessories-b`) with the same GLB under its module's
  names and A's colliders minus the upper-back capsules, as the Dragon Officer swing test. The built visuals hold
  6 and 3 spheres. Installed 2026-12-04; not seen in game yet.
- Status: folded into the skill's references/failure-modes.md (crossing gate from the joined mesh and the stage 4 rest baseline; 16-bit vertex limit; skin piece toe UVs and lods.json keep Skin; container icon_frame on a test build) and references/pipeline-scripts.md (A/B by a second project) (2026-12-06)

### 2026-12-04 · Modelling · A halter wrap top sewn and draped in Marvelous Designer (Kunoichi top after 1.0.0.1)
- The user, after the 1.0.0.1 neck: "I feel like you're trying to "paint" the outfit on the character rather than
  having it naturally drape over the body". The fitted shell had no hold of its own: its edge stuck out at the neck and
  every fix was another patch. Redone as cut and sewn pieces (`tools/kunoichi_md_top.py`, review sheet
  `projects/kunoichi/review/md-top-drape-f.png`). Not judged by the user yet.
- **The approved shell is a good pattern source.** Cut it where the real garment is cut (the wrap line, the nape),
  grow the edges by what is cut in one with it (half the collar band), flatten (Blender's minimum-stretch unwrap:
  edges 0.90-1.10 of their length; conformal gave 0.56-3.2 on the strap's long arm) and import it with
  `ImportObjectType = 2`, `bTrace2DPatternsUVMap`: MD places the piece where the mesh is.
- **MD 2025.2 sews whole lines only** (no `AddSeamlinePairGroupPartial`), and an imported outline splits into lines only
  at corners. A side edge that runs smoothly into the armhole is one line: a 6 mm square step where it stops made it
  its own.
- **Find the lines by where they are, not by number.** `GetPatternInputInformation` gives each line's ends in 2D;
  matched to the piece's UVs they give 3D ends. MD keeps the UVs' orientation: never try mirrors. The back piece and
  hem bands are near symmetric, a mirror matched as well, and each panel was sewn to the far end of the back piece
  (the panels stretched 30-40% and slumped).
- **What is held must be held.** Panels hung from the neck alone slid off the bust; a ring of two overlapping panel
  hems has no tension across the front. Freezing the laced parts (the hem bands at their 1.0.0.1 place, the back band
  and the lacing stand-ins) and sewing the panels to them made it hang from the bust with folds of its own.
- **The avatar needs what stops a strap.** HUM_F's mesh ends at the neck's base; the neck field above it was wound
  inward (MD pushed the strap into the neck), and an open neck let the strap ride off its top. Outward faces and an
  ellipsoid head fixed both.
- Cost: the two panels are about 9,900 triangles at 6 mm particles, as the 1.0.0.1 shell (9,820 faces). A run of
  600 frames takes about 6 s on the CPU solver.
- Status: folded into the skill's references/marvelous-designer.md (§8: lines by position, what is held, tension in the pattern, the avatar's neck; §8 'Bring it in': welded sheet, corner crumples, frozen pieces, UVs; given= kept for a single sheet), references/skinning.md ('Layered cloth from a drape'), references/modelling.md ('Cords and bows on a garment') and docs/drape-tools.md (2026-12-04)
- 2026-12-04, same top: the user: "it's not "pulled down" tight, so it looks all bunched up". The panels cut from the
  shell had spare length between the strap and the band, and it bunched above the band. Cutting them shorter in MD
  (`SetHeightShrinkagePercentage` and width, `panel_h=` in `tools/kunoichi_md_top.py`) pulls them taut: 4% left
  some folds, 8% none above the band, 12% stretched the armholes (`projects/kunoichi/review/md-top-taut.png`). A shell
  flattened from a fitted surface is not a tight cut: give it negative ease where the garment is meant to be pulled.
- 2026-12-04, same top, the 8% drape (h92) brought into the workbench (`tools/import_kunoichi_md_top.py`). What a drape
  needs before it is a game piece:
  - **Keep what MD can't hold.** The frozen back piece came in crumpled (its middle 2-4 mm tall from the first frame);
    1.0.0.1's back band, passed in game, took its place. Take from the drape only the pieces it simulated.
  - **Sewn pieces meet at a slant and cross along the seam** (hem band to panel: 23 pairs at rest, all 8-16 mm off the
    skin). Lap one over the other: the band's vertices near the panel lifted 0.8 mm, fading out by 6 mm: 0.
  - **Overlapping layers need one set of weights.** Each panel read the skin under itself and the wrap's two layers
    crossed in 939 of 1405 poses (3580 pairs). Within 10 mm of the other layer, each vertex moved halfway to the other
    layer's weights there: 912 pairs, one a pose at an eyelet (`tools/skin_kunoichi.py`).
  - **A band sewn to a panel takes the panel's weights**, not the skin's: the hem bands crossed the hems 15,165 times
    in 780 poses on the skin's; on the panel's at its nearest point, none.
  - **UVs: use MD's own flat pattern.** Blender's unwrap of the drape folded (145 overlapping cells, a panel
    re-unwrapped angle-based and split into 59 islands). The OBJ's texture coordinates are each piece's pattern:
    stored per corner as a 3D attribute (`KN_MDUV`, so the exporter never takes it for a UV map) and laid out with
    `uvlib.lay_out(..., given={name: attribute})`: 2 islands, density 0.98-1.02, no flips.
  - **Paint a region cut in one with a panel in pattern space, per texel.** The white facing tagged by whole faces
    drew a sawtooth edge on the drape's irregular triangles; the same rule (within the collar width of the inner
    edge, in the pattern) per texel drew a clean one (`tools/texture_kunoichi.py`, "the collar facing").
  - **MD crumples a corner where two seams meet** (side edge and hem band): 8 faces folded back. A few rounds of
    smoothing within 8 mm of each fold left 1.
  - **A drape is not symmetric.** Cords mirrored from her left ended 2.7-4.8 mm off her right panel; each side laid
    on its own panel's edge ends on it. Eyelets picked as "most forward on a ring round the edge point" slid 1.1 cm
    down on one side: hold them level with their height. The cords are held 2 mm off the drape (`--cords-only` in
    `tools/create_kunoichi_top.py`) and record their eyelets for the texture (`KN_Eyelets`).
  - The arm still meets the side of the bust in the praying loop, as in 1.0.0.1 (worst 202 pairs, 20 mm, same pose),
    in more frames (245 against 120): the drape stands further out at the side. Left for the game to judge.

### 2026-12-04 · Modelling · Thickness, and how five well-made dresses build the bust and neck (Kunoichi top restart)
- The user: "a common problem with your work is that you don't give things thickness. they are almost always
  paper-thin." The Kunoichi 1.0.0.2 top read in game as "thin plastic, not satin or cloth".
- Studied in Skirbie's Queen's Garments (`EQLngerie`, extract `reference/game/mods/eqlngerie`, glTF/DAE in
  `reference/game/mods-gltf/eqlngerie`, `mods-dae/eqlngerie`; review sheets in `reference/game/mods-gltf/eqlngerie/
  review/`): Crimson Wings (`HUM_F_Crimson_Wings_Body_Queen_02`), Crimson Monarch (`HUM_F_Modokawa_Dress_v6_Princess`),
  Eternal (`HUM_F_Queen_Dress_BaseBody`), Secret Therapy (`HUM_F_Secret_Therapy_Body_Base`), Tactical
  (`HUM_F_Queen_Lingerie_Femme_22`, ships its own body).
- **Thickness** [measured from the bust to the neck (z 1.30-1.60), each vertex's nearest back-facing vertex]: Eternal
  96% (its `Inner` mesh under 1 mm behind `Outer`), Crimson Monarch 69% (50% under 1 mm), Tactical 58% (1-4 mm),
  Crimson Wings 35% (the lined cups, median 3.0 mm; the straps are one sheet whose edges turn over about 1 mm),
  Secret Therapy 13% (732 vertices: the shader's two sides and the texture carry it); Kunoichi's top 0%. A first count
  over the whole meshes (74%, 86%, 44%) was wrong: it took in skirts and edges. Crimson Wings' colour map draws a
  light rim along every edge: a bound edge, read as a rounded lip.
- **Bust** [slice at x 75 mm]: on the base-body dresses the cloth lies close on the upper slope (Eternal, Secret
  Therapy, Tactical 3-7 mm in the slice), passes over the apex and drops straight from it to the band under the bust;
  nothing tucks back under the breast. Kunoichi's stood about 14 mm off the upper chest and curled under at the hem.
  Crimson Wings and Crimson Monarch are cut for a larger bust (30-35 mm off the vanilla apex): read for structure only.
- **Neck**: none takes a wide panel round the back of the neck. The panels narrow to a thin strap or cord (Eternal,
  Crimson Wings) or end in a separate collar that covers the join (Tactical's crossing straps into a high collar,
  Crimson Monarch's choker with rings, Secret Therapy's collar with a ribbon tie at the back).
- **The rebuilt top** (`tools/create_kunoichi_top_v3.py`, clay `projects/kunoichi/review/top-v3-clay.png`, slice
  `top-v3-slice.png`): panels are sheets on one surface S given 1.5 mm and a rounded lip by the new
  `meshlib.thick_sheet`; 97% of the top's vertices then have a layer behind them (was 0%). S down each front column is
  taut only from the hem band up to the bust's apex height (+8 mm), the body's own shape above: the inner face sits a
  median 4.3-4.9 mm off the upper slope and chest, and the x 75 mm slice runs as Secret Therapy's and Eternal's.
  Uncapped, the columns at the side of the bust found their highest point under the arm and stayed taut to it.
- **Bands that lie on what they bind**: each band station ray-casts the pieces under it across its width, dilates and
  smooths that floor (it may only rise), lays the inner face on it and the outer face straight from edge to edge. The
  panel edges sit under the band's middle, so a wrap needs no stacked panels: her right panel ends PANEL_SEAM past her
  left band's middle, under it. Crossings 0 at the first try once the floor was dilated (3 mm across, 2 stations along);
  before that, 51 at the hem band's end and 112 where her left band rides over her right band's end.
- A light line down the side of the bust in clay renders was the highlight's edge where the cloth leaves the breast to
  run flat to the side seam: the section's turning angle per step is smooth there. Smoothing S both ways to remove it let
  the surface sink onto the nipples. Don't chase it in clay; judge it in game with the satin.
- The red strap now narrows into the band over its last 35 mm (the source shows the red's outer edge running into the
  band at the side of the neck); behind the neck only the white band.
- The user then gave a back picture (`projects/kunoichi/reference/source/back-collar*.png`): a white stand-up collar
  split at the back, the red strap running round under its lower edge to a red bow with metal-tipped tails. Built on
  the body (`top-v3-collar.png`), it matched except that the collar flared like a funnel: laid on the neck surface (the
  largest of the 31 heads' necks) it took that surface's flare. A cone rule laid on the same field crumpled it (191
  crossings). The user: "you are building or drawing the pieces of the outfit on the model only, instead of looking at
  that piece of garment in isolation". Lesson: a stiff piece (a collar, a band) is an object with its own shape; build
  it off the body, then place it, rather than deriving it from a field round the body.
- Status: folded into the skill's references/modelling.md ('Cloth has two faces'), references/mod-patterns.md and docs/third-party-mod-study.md ('Thickness, bust and neck: five Queen's Garments dresses'); the collar as its own object superseded by references/pattern-drafting.md §4 (a collar drafted from measurements) (2026-12-04)

### 2026-12-04 · Modelling · Garments made to measure: measure, draft, sew, then put on (Kunoichi top, fourth start)

- The user, after the collar funnel: "Imagine in real life, when jeans or shirts are created. No one is sewing the jeans
  or shirt on a person. They are created from measurements, etc and then the person puts them on and adjustments are
  made. This is how we should craft our outfits." The order: measure the body, draft flat pieces from the numbers, sew
  them, look at the garment on its own, put it on, adjust, and report how far the adjusting moved it from the pattern.
- Asked whether MD fits that order: it is the tool built for it. 1.0.0.2's MD panels failed because they were flattened
  from the 1.0.0.1 shell (a surface traced to the picture), not drafted from measurements; the "thin plastic" was the
  single sheet MD exports (add thickness after, as v3 does) and the red-into-white nape was the design.
- The user picked the whole top in MD, collar included: "the collar is part of the top and not some separate thing".
  A collar sewn to a neckline is a piece of the garment, drafted and sewn with it; it is not a separate object made
  apart and laid on, as a belt or a buckle is. And the user looks at the garment alone in MD before it goes on the body.
- **Moulage, measured** (`tools/kunoichi_md_pattern.py`, run through `create_kunoichi_top_v3.py md=`; sheet
  `projects/kunoichi/review/made-pattern-sheet.png`): each piece's seam lines drawn on the dress form (the body's
  sections with the cleavage bridged, + 2-4 mm ease), the piece taken off flat. Body Type 1: bust 91.3 cm (form 93.2),
  under-bust at the hem's top 70.2 (73.0), apexes 13.0 cm apart at 137.6 above the sole. The panel flat with no dart is
  -9.6 to +9.8% off the form (p5-p95): that excess is the bust's bunching. One side dart (side seam to 1.5 cm short of
  the apex) brings it to -1.7 to +1.8% (-2.9 to +2.7% after the outline is trued); an under-bust dart added nothing.
- **Blender's minimum-stretch unwrap stops at 10 iterations by default**; for a pattern pass `iterations=400`. At 10 the
  same panel read +/-6.5% with blobs that looked like a fault of the dart.
- **The collar from measurements leans in, not out**: half collar, nape to the neckline, lower edge 14.4 cm, upper 13.0
  at 2.7 cm high. The largest of the 31 heads' necks and the median are within 1 cm up to 157.7 cm. (The funnel came
  from laying the collar on a field, not from the necks.)
- **Into MD, build from points, don't trace UVs** (MD 2025.2): the OBJ import "trace 2D patterns from UV map" split
  edges at points of its own, and differently on a piece and its mirror (a 507 mm edge as 488 + 18.5 on one side);
  some pieces it refused with a modal "Could not recognize UV borderline" that held the bridge for its 600 s timeout.
  `pattern_api.DeletePoint` to merge two lines redrew the merged line 11 and 57 mm short. The runtime has no
  `AddSeamlinePairGroupPartial` (the docs list it): whole lines only. `CreatePatternWithPoints` with type 0 at the
  corners and type 2 (spline) every 4 mm between gives exactly one line per edge, numbered from the first point, so
  seams can be named by their corners (`tools/kunoichi_md_made.py build`). Created pieces have no 3D place until an
  avatar's arrangement points or a simulation give them one.
- **Putting it on: import for the place, sew by position** (`kunoichi_md_made.py place`, `measure`). MD 2025.2 has no
  call that sets a piece's 3D place, and an avatar cut above the hips gets no arrangement points (a modal "must be in a
  T-pose or A-pose"; the full HUM_F with its head gets 78). So each piece is imported where it was drafted
  (`ImportObjectType = 2`, trace UVs): MD keeps the draft's own 2D frame (mm, same origin) but makes the piece 0.7%
  smaller, and splits edges at points of its own. Each drafted seam is then sewn as the runs of traced lines along it,
  paired by where they lie (0..1 along the seam); the 2-5 mm bits left at corners stay unsewn. Where the tracer split
  one side badly (the right panel's inner edge 18.5 mm above the hem; the left band's seam 7 mm short), that piece is
  `SymmetryPatternPiece` of the other: the mirror lands in the mirrored 3D place, with the same splits.
- **Drape a (satin, 5 mm mesh, hem and back bands frozen as laced, her left over her right):** settled by frame 100.
  Panels moved p50 4 mm, max 12-14 mm from where drafted; stretch against the pattern -2.3 to +2.7% (p5-p95, as
  placed -3 to +2.4); nothing inside the skin; collar 4.5 mm off the neck behind (8.5 max), top at 160.4 cm (drafted
  160.1). The most movement: the under band at the cleavage, 28 mm, pushed in under the left panel. Sheet
  `projects/kunoichi/review/made-on-body-a.png`. MD's render styles 0-2 colour each piece its own way and ignore the
  fabric's colour; style 3 is see-through.
- **Thickness on a drape** (`tools/import_kunoichi_made_top.py`, sheet `projects/kunoichi/review/made-thick-a.png`;
  the user on drape a: "that actually looks pretty good. applying proper thickness will probably help a lot"). Weld
  the whole drape into one sheet where MD sewed it and give it thickness per vertex (`meshlib.thick_sheet` now takes
  one per vertex): panels 1.5 mm, bands 3 mm, so a lip only on the true open edges. Each piece with its own lip
  crossed its neighbour's along every seam (1,738 crossings). Push the thickness out along normals averaged over
  4 rounds of neighbours: raw normals swing where MD's cloth crumples a little against a frozen band, and the step
  from 1.5 to 3 mm showed as a ridge of spikes; smoothing the seam line itself (3.4 mm moves) made it worse. The wrap:
  her left side's pieces lifted off the right side's outer face (thickness + 0.5 mm, fading over 6 rings), but not off
  a piece beside it across a shared seam (the nearest point there is sideways, not under). Left: about 9 faces cross
  at each inner hem corner where panel, band and hem band meet, not visible at 6 cm across.
- **The user on texture (2026-12-04):** the satin look reads as leather; no texturing until it has been discussed.
- **Cords and bows on the draped top** (`tools/create_kunoichi_top_cords.py`, sheet
  `projects/kunoichi/review/made-cords-a.png`). Three things learned:
  - Find the surface from inside out: from the section's centre, find where the ray leaves the torso skin, then take
    the farthest garment hit within 3 cm beyond it. A ray cast from outside inward hit the A-posed arm on her right,
    and the lacing shot sideways (cords at −10.2 mm in the skin, then −0.2).
  - Lay a bow's loops over what lies under the whole loop: the outermost surface within −1.6/+0.6 cm of each point's
    height, pushed out along the horizontal ray. Pushing each point out along its own face normal zigzagged the loops
    over the back band's lip. Contacts between the cords and the bands fell from 178 to 53.
  - Tails hang: going down, each point stays at least as far out as the one above it. A tail laid on the surface ran
    into the band's lower lip where it dropped off the band.
  - The eyelets moved to the new panel's side edge: pack 137.3 / 133.8 / 130.3, against the pack's 137.3 / 133.3 /
    129.3, because this panel ends at 129.6-130 at the side [mine].
- **Skinning the made-to-measure top** (`tools/skin_kunoichi.py`, `projects/kunoichi/review/stage4-poses.json`, sheet
  `projects/kunoichi/review/made-skin-poses-a.png`). The 1.0.0.2 recipe carried over (fitted_top_weights, the panels'
  overlap moved halfway to each other's weights, the hem within 24 mm on the panel's weights). Two changes:
  - The nape bow's tails take the weights of the back they lie on from 5 mm below the knot, fully by 25 mm [mine].
    With the hand-over over the belt bow's 15-60 mm, the back came 16 mm through them with the head bowed (sneak_end,
    corpse, 82 pairs). After the change: none.
  - The wrap bands overlap at the front as the panels do, so they got the same halfway blend. Crossings fell only from
    686 to 593 (inspect) and the render from below shows nothing: they sit between the hidden layers. Render a
    crossing count before chasing it.
  - Against 1.0.0.2: top x bands 113-336 pairs (was 422), the arm into the top 15.5 mm (was 20.4), the cords against
    the body 8.9 mm (was 9.4).
- **UVs of a thick drape** (`tools/uv_kunoichi.py`, `projects/kunoichi/review/stage5-uv-clothes.json`, sheet
  `projects/kunoichi/review/made-uv-a.png`):
  - `meshlib.thick_sheet` now records each face's sheet face (`part.src`). The import writes KN_Piece (the pattern
    piece) and KN_Side (0 outer, 1 inner, 2 lip) per face, `--tag-only` onto the workbench, weights kept.
  - The layout cuts between pieces and between the outer and inner faces. A lip stays on its outer face as a fringe;
    cut off into cells it made 98 islands. The drape stretches its pattern under 3%, so an unwrap of each piece is
    the pattern; the checker shows even squares.
  - The thickness costs texels: the clothes atlas covers 15% more weighted area (the panels' inner faces at 0.5, the
    collar's inside at trim). Main cloth 3,627 texels/m at 4096 (1.0.0.2: 4,199).
  - The side lacing's cords turn tighter than their radius where they run into an eyelet and under the back knot. The
    tube folds there, and the layout re-unwrapped 6,205 of 8,544 faces. Rounding the joins didn't help: the tightest
    bends are at the cords' ends, and the denser path added 4,200 triangles. Cut into 4 cm cells, 2,296 were
    re-unwrapped. About 295 overlap cells are left, all in the cords (knots, loop ends, eyelets), on plain dyed cord.
  - The `--badge` step rebuilt the face groups from KN_Region alone and reported the inner faces as main
    (main 3,400). `groups_now` now applies the side rule as well.
- **Build 1.0.0.3: placeholder maps and two export faults** (installed 2026-12-04, not yet seen in game):
  - Placeholder maps (the user: "Go with option 1"). `tools/texture_kunoichi.py --flat` gives each material one tone,
    matte cloth (roughness 0.80 [mine]) and a flat normal map, with no AO, scans or folds. The dye channels and
    colours are kept. The 1.0.0.2 maps are kept in `reference/game/workbench/kunoichi-clothes-maps-1.0.0.2/`.
  - Divine refused the GLB: "Invalid TangentModel", 8 vertices with tangent (0, 0, 0). They were where a bow loop
    turns into its knot: the turn is tighter than the cord, the tube's inside collapses to a point, and MikkTSpace
    gives that point no tangent. `kunoichi_lib.inside_dropped` (`bow(open_in_knot=True)`) drops the loop faces
    wholly inside the knot ball. The fix was found by reading the GLB's TANGENT accessor for zero vectors and
    matching their positions.
  - The export refuses UV triangles folded within their island. Two survived `unflip`, on cords turning into an
    eyelet. `uvlib.detach_folds` gives such a face its own small regular polygon at the same spot (convex, so either
    diagonal agrees). Its own 3D shape still folded one bent quad. Plain parts only. Blender's pack isn't
    repeatable: reruns gave 0 to 7 such faces.
  - Triangles: close-up 98,914 (1.0.0.2: 111,316); 25,453 / 15,030 / 11,080 from 6 / 12 / 25 m (18,842 / 9,738 /
    7,010). About 200 triangles of the thick cloth's inside come through the outside from 6 m, in the same colour.
- Status: folded into the skill's SKILL.md (stage 2b, lesson 'A real garment first'), references/pattern-drafting.md (status, §4 moulage and the unwrap's iterations, the collar, §7 measuring the drape, §8), references/marvelous-designer.md (§5, §8: build from points, import for the place, sew by position, bring it in), references/modelling.md ('Cloth has two faces', 'Cords and bows on a garment'), references/skinning.md ('Layered cloth from a drape'), references/uv-layout.md ('A thick drape', cords, detach_folds), references/failure-modes.md (Invalid TangentModel, folded UV triangles), references/texturing.md (placeholder build) and docs/drape-tools.md; the code moved the same day: moulage into scripts/patternlib.py, the MD steps into scripts/mdsew.py (2026-12-04)


### 2026-12-04 · Method · No drafting layer: why garments with no example struggle (review of a pipeline proposal)
- The user: our outfits go well when built from a known example and struggle without one. Read against a shared
  ChatGPT pipeline (image, then garment spec, then parametric pattern blocks, then MD via its API, then a critic that
  changes pattern parameters). [My analysis, not yet confirmed by the user.]
- The gap: the skill has no step where a cloth garment is drafted. Pieces are built as surfaces on the body
  (`create_<outfit>_<piece>.py`), and the MD guide covers only bunched tubes. "Find an example first" works because a
  Larian mesh carries someone's pattern decisions; with no example we fall back to a surface on the body, which is what
  failed on the Kunoichi top (four starts, entries above), the Hello Owlie jacket and the collar funnel.
- Also: fixes go into vertices, not into a pattern's numbers ("every fix was another patch"). And the skill's MD route
  steers fitted garments away after Hello Owlie. The user, 2026-12-04: that decision "was due to not understanding
  how to use it properly": the jacket's panels were traced, not drafted, and draped arms-out but skinned arms-down.
- Proposed: a drafting stage between plan and model for cloth garments: measurements, a parametric block (bodice,
  skirt, sleeve, collar...), a flat-pattern and sewing-map sheet the user reviews, sewn in MD in the game's rest pose,
  the garment alone, then on the body; adjustments go to the block's numbers. GarmentCode (open-source parametric
  patterns) is a candidate source for blocks: licence and fit to BG3 bodies unchecked.
- Status: folded into the skill (SKILL.md lessons and stage 2b, `references/pattern-drafting.md`, `references/marvelous-designer.md` §1 and §8, `scripts/patternlib.py`) and `docs/drape-tools.md` (2026-12-04, user: "Apply it"). GarmentCode is MIT; the rest of it is still unchecked.
- 2026-12-04, scope narrowed by the user: "MD isn't required, I think it should only be used when we have no real
  reference clothing." Real reference clothing (Larian's or a well-made mod's garment of a similar shape) is cut as
  before; drafting and MD are only for a garment nothing existing resembles, and for tubes whose folds are the look.
  Folded the same day into SKILL.md (lesson, stage 1 route, stage 2b), `pattern-drafting.md` §1,
  `marvelous-designer.md` §1, `modelling.md` and `docs/drape-tools.md`.

### 2026-12-04 · Tooling · Moulage and the MD steps moved into libraries, checked byte for byte (Kunoichi top)
- `tools/kunoichi_md_pattern.py`'s flattening, darts, outline truing, MD outline and strain map are now
  `patternlib.flatten`, `Dart`, `true_outline`, `dart_slits`, `md_outline`, `mirror_outline`, `strain_table`;
  `tools/kunoichi_md_made.py`'s build, place, sew-by-position, simulate and measure are the new `scripts/mdsew.py`.
- **`mdlib` can't be imported outside Blender** (it imports `mathutils` and `meshlib` at the top), and the MD steps run
  under plain Python against the md-mcp socket, so they went into a module of their own rather than into `mdlib`.
- Proof: the pattern run (`create_kunoichi_top_v3.py md=`) wrote all 14 files byte for byte as before, its numbers and
  strain map the same; a second run of the old code first showed the run is repeatable. MD wasn't running, so the MD
  side was compared offline: the seam pairs, the sew-by-position report on stand-in traced pieces and the drape
  measurements matched exactly, and the MD code blocks differ only where they now take parameters.
- Dart detection is now by the outline's topology (the slit's points occur twice, the tip once between them) rather
  than by x and z, so a dart in another direction, or several, are found too; untested beyond the side dart.
- Status: folded into the skill's SKILL.md (2b library row), references/pattern-drafting.md §4/§7,
  references/marvelous-designer.md §8 and docs/drape-tools.md (2026-12-04)

### 2026-12-04 · Texture · Satin wrinkles painted by the image model, read back as relief (Kunoichi top, trial)
- The user asked to paint the satin's folds and wrinkles with the image model, as Mosh Pit's wear was painted. New use:
  Mosh Pit read the painting back as colour; wrinkles are shape. Paint over a lit render of the drape (shot
  `paint_top_front` in `tools/render_kunoichi_textured.py`, 2.4 px/mm), not a flat one, so the model sees the drape's own
  folds; the source's crop as image 2; prompt `reference/game/kunoichi/refpack/prompts/paint-top-front.txt` ($0.07).
- Read back (`tools/texture_kunoichi.py --paint=front`): log(painting / render) per kind of cloth (red, white), the broad
  part (about 25 mm) dropped, since the game's light makes the sheen from the drape's real shape; the rest is height
  (luminance as height) and a little crease darkening. The map of what it keeps shows long tension streaks from the bust
  to the lacing and creases above the hem band, as painted (`reference/game/kunoichi/refpack/trial/diag-band.png`).
- Trial a read as glossy vinyl or crinkled leather (`projects/kunoichi/review/paint-trial-a.png`): the model's faint grain
  over the bust became pebbles, and roughness 0.40 gave a wet highlight. Smoothing the read-back over about 1.5 mm (box
  4 px twice) and fading it at the cloth's edge fixed the pebbles and cut height steps from 2,598 to 243 at a deeper
  0.5 mm; roughness 0.55 softens the highlight (`paint-trial-b.png`). Not yet seen in game; only the front view painted.
- Trial b, the user: "the wrinkles look great. but the material itself looks, again, like leather." It was the flat build
  (no weave) at roughness 0.40-0.55: a smooth surface with a mid gloss is the leather look, whatever the folds.
- Status: folded into the skill's references/painted-textures.md §6 ("Painted wrinkles") (2026-12-06)

### 2026-12-04 · Texture · A satin mod's look is in its maps: a 1 mm twill and roughness 0.89, on the plain shader
SLGerie's camisole (`CMS_Cami_v2`, `CHAR_BASE_AlphaTest`, nothing special in its material) measured over HUM_F's upper
abdomen at 2.66 texels/mm [measured]: a diagonal twill of 0.82 mm (2.2 texels) in both the BM (fine luminance spread 53 %
of the mean) and the NM (24 deg median tilt); PM roughness 0.89 (p5-p95 0.83-0.95), metal 0; no shine in the maps. It is
matte cloth with a weave, like the Sock Hop scarf that passed at 0.85. A weave at 2-3 texels is gone by the first mips,
so at play distance only the roughness is left. Kunoichi trial c (`projects/kunoichi/review/paint-trial-c.png`): the
painted wrinkles with roughness 0.85, with and without a 1 mm twill (`--weave` in `tools/texture_kunoichi.py`), and with
the twill at 0.70. In Blender the leather gloss is gone at 0.85 but so is the source's sheen; 0.70 keeps a soft
highlight on the wrinkles. The twill shows only in the close-up.
- Evidence: this session's measurement of `CMS_Cami_v2_{BMA,NM,PM_02}.dds` with `nm_region.py`'s upper-abdomen mask;
  `reference/game/workbench/build-wrinkle-study/cami_*.json`; material `893bece7-...lsf` in `[PAK]_SLGmaterial`
- In game (Kunoichi 1.0.0.4, three tests in one bag) the user picked roughness 0.85 with no weave: "D looks the best.
  closest to what I imagine the source picture looks like". The twill at 0.85 (E) and at 0.70 (F) were not better.
  So for satin: painted soft folds over a smooth surface at roughness 0.85, as the Sock Hop scarf; no drawn weave.
- The user, the same day: "the way you're doing the painting looks fantastic. I really would like to use this technique
  going forward". To fold into references/painted-textures.md as a section on wrinkles, beside wear.
- Status: folded into the skill's references/painted-textures.md §6 (gloss decides the material; satin roughness 0.85 no weave, picked in game on Kunoichi 1.0.0.4) (2026-12-06)

### 2026-12-04 · Tooling · A maps-only test item: copy the GLB with its mesh names changed, no Blender export
For Kunoichi 1.0.0.4's satin tests (D, E, F) each test project (`outfit.py new`) took the clothes GLB with the module
part of its node and mesh names replaced (`KunoichiClothes_` to `KunoichiClothesD_`) in the GLB's JSON chunk, padded to
4 bytes, the binary chunk untouched; plus the item's `lods.json` and the trial's maps and `material.json`. The build
accepted them as they were (one GR2 and four DDS per item). Faster than re-running the outfit's export for each test.
A test item goes in two lists: the bundle's `projects` and the bag owner's `loot.json` `items` (with its bag
description). Kunoichi 1.0.0.19 had only the first: the item was in the pak but not in the bag (2026-12-06; fixed in 1.0.0.20).
- Evidence: `projects/kunoichi-clothes-{d,e,f}`; `docs/validation.md`, "Kunoichi" 1.0.0.4
- Status: folded into the skill's references/pipeline-scripts.md ("Test items without a re-export", including the two lists a test item goes in; 1.0.0.19 fixed in 1.0.0.20) (2026-12-06)

### 2026-12-04 · Design · A piece that nothing holds reads as nonsense in game (Kunoichi back band)
The Kunoichi top had a white band across the bare back between the side lacings, sewn in Marvelous Designer to its hem
bands. In game the user: "that white strip piece in the back doesn't make sense. it's not really attached to anything."
Seen from behind, its ends stopped at the sides with the lacing in front of them, so nothing showed what held it. Removed in
1.0.0.6. Same lesson as the straps that grow from piping: every visible piece needs a visible means of being held (sewn to,
tied to, growing from). Ask of each piece in the review renders, from every side: what holds this?
- Evidence: `docs/validation.md`, Kunoichi 1.0.0.5 and 1.0.0.6; `tools/kunoichi_drop_back_band.py`
- Status: folded into docs/garment-review.md ("3. Construction": Held by; Evidence) (2026-12-06); back band removed in 1.0.0.6

### 2026-12-04 · Modelling · A wrap's outer edge ends at the far side: the pack's painted end point was a guess (Kunoichi drape b)
The Kunoichi top's outer band reached the hem 9 cm right of centre, 7 cm round the body short of her right side, where the
pack's painted front put it; the source shows the band going down to the edge of what it shows. In game the user: the front
"should come down and attach to the end of the side", and "the source side is not visible is the problem so we invented
that attachment site". A wrap's outer panel crosses to the far side and ends there (kimono, ballet wrap). Moved in
`tools/create_kunoichi_top_v3.py` (WRAP: the band's outer edge on the side edge at the hem, the middle line at an even
slope round the surface, set by arc length measured on the old drape, the V above 138.15 kept), redrafted and redraped
(tag b): stretch against the pattern -2.1 to +2.3% (bands to +5.5%), nothing inside the skin, the wrap lifted up to
5.5 mm. The chain re-run cleanly from the pattern: about 3 minutes of MD and 2 of import. Rate where a garment ends
against its evidence before building: an end the source cannot show is a guess, and an end with nothing to hold it is
suspect (the back band entry above).
- Evidence: `projects/kunoichi/review/wrap-b-clay.png`; `reference/game/kunoichi/md-made/drape-b-600.obj`; backups
  `reference/game/kunoichi/md-made-pre-wrap/`, `reference/game/workbench/kunoichi-pre-wrap.blend`
- Status: folded into docs/garment-review.md ("1. Design": where each piece ends; Evidence) and the audit form's Design list (2026-12-06)

### 2026-12-04 · Modelling · A wrap's overlap laps over the hem and is caught in it (Kunoichi drapes c and d)
On drape b the outer band stopped on the hem band's top edge with the hem band running on past it. The user: "the top half
needs to completely overlap the bottom ... the top pieces is wrapping down and overlapping the bottom half". Redrafted so
the band runs down over the other side's hem band to the garment's bottom edge (drape c). Left free there, its end curled
out at her side in the clay; drape d sews its bottom edge along that hem band's bottom edge, as a wrap's overlap is
caught in the hem binding. Drafting traps on the way, each found by the flat piece's length: a band trimmed along the hem's
own bottom edge (which falls toward the back) ran on round the side, 67.9 cm and +25 % off the form; a pchip curve held
constant below its last key, so the band went vertical (+12.5 %); a line taken past the form's side edge where the body
narrows jumped round the side (64.7 cm). Cut a band's end level, and clamp a drawn line inside the form's side edge.
Marvelous Designer 2025.2 sews whole lines only (`AddSeamlinePairGroupPartial` is documented but absent at runtime) and
has no call to split a line; its tracer does split a traced line at a notch, so mark a seam that sews part of an edge
with a notch in the draft (`patternlib` notches, named "notch" in the outline).
In the import, a lap sewn edge to edge welds the two pieces into one edge, and both thickened outward from it
crossed at 160 places; unwelded and lifted apart, the band's end stood 13 mm off and hung below the hem. What worked: keep
the outer piece and cut the faces of the one beneath that lie straight under it (`cut_laps`, 6 mm reach): the visible lap
went to 4 crossings, as game meshes drop hidden faces.
- Evidence: `tools/kunoichi_md_pattern.py` (band_on_form, lap_on_hem), `tools/kunoichi_md_made.py` (seam_spec),
  `tools/import_kunoichi_made_top.py` (cut_laps); `projects/kunoichi/review/wrap-d-clay.png`;
  `reference/game/kunoichi/wrap-c/clay/side_right.png` (the curl); `reference/game/kunoichi/md-place-d.log`
- Status: folded into the skill's references/marvelous-designer.md §8 ("A wrap's overlap runs over the hem and is caught in it"; the import half in "Bring it in", "Laps") (2026-12-06)

### 2026-12-04 · Modelling · Laps in a thick drape: cut what lies beneath, and split single-point contacts (Kunoichi 1.0.0.7)
Two side effects of sewing a lap in Marvelous Designer showed only after the import. The two hem bands, sewn nowhere to
each other, came to share one vertex at the band's corner where the lap seam starts; the weld by position kept it, and
the UV stage took both hem bands as one island that was not a disc (65 islands where 10 were, 3 flipped faces). Split a
point two pieces share without a seam between them. And a bow laid point by point onto the surface dipped where its
drooping loops passed the strap's lower edge (bow x top 98 -> 273): lay a loop over the outermost surface across a
height window, as the back bow does, but only downward: a window reaching up caught the stand collar and the loops
stood off at its radius.
- Evidence: `tools/import_kunoichi_made_top.py` (cut_laps), `tools/uv_kunoichi.py` (the not-a-disc report),
  `tools/create_kunoichi_top_cords.py` (NAPE_WIN); `docs/validation.md`, Kunoichi 1.0.0.7
- Status: folded into the skill's references/marvelous-designer.md §8 ("Bring it in": "Laps", "Split a point two pieces share without a seam") (2026-12-06)

### 2026-12-04 · Modelling · A hidden layer is cut from under everything that covers it, and what covers it lies where it was (Kunoichi lap fix)
In game on 1.0.0.7 the band's lapped end looked "detached" from the side and "crumpled up" at its seam corner (the
user). Three causes, each found by colouring the built top by pattern piece and hiding one piece at a time: (1) the
hem band beneath was cut from under the band only, so the panel's corner and the other hem band, lying on it in the
drape (0.2-0.6 mm), were lifted 3.5-6.5 mm over it, and the corner stood out through the band as a fin; (2) the band's
end stood where MD left it, 3 mm over the hem band, so with the hem band cut it bridged the waist 7-9 mm off the skin
with nothing under it; (3) the tidy step that keeps a cut piece's largest part dropped the hem band's tail beyond the
band (8 faces), leaving skin between the panel and the band's tip. Fix: cut the hidden layer from under every piece
that covers it, lay the covering piece on the hidden layer's surface (fading out over 8 rings), keep any real part
of the cut piece, and smooth every piece within 12 mm of a three-piece seam corner together. Bands' self-crossings
83 -> 23, top x bands 108 -> 96. Clay: `projects/kunoichi/review/lap-fix-clay.png`.
- Evidence: `tools/import_kunoichi_made_top.py` (lay_lap, cut_laps)
- Status: folded into the skill's references/marvelous-designer.md §8 ("Bring it in", "Laps: cut what lies beneath, and lay what covers it where it was"); the 1.0.0.7 fix was not yet seen in game when written (2026-12-06)

### 2026-12-04 · Working with the user · Skin-tight pieces come out right; pieces that hang off the body read as "off"
The user's reading of the outfits so far: "clothing that hugs the skin, like the shorts and boots, etc all turn out
great. but anything that needs to hang off the body always looks 'off'". The exceptions were draped in Marvelous
Designer: the Pop Princess leg warmers (first drape passed) and the Kunoichi top (1.0.0.5 passed). The Kunoichi faults
after that were in the import, where the thin drape gets its thickness and overlapping layers are lifted and cut
apart, not in MD's drape. Proposal [mine, untried]: give each MD fabric its real collision thickness (about 1.5 mm
panels, 3 mm bands) so layers come out stacked, and the import needs less lifting and cutting.
- Evidence: this conversation; `docs/validation.md`, Kunoichi 1.0.0.8
- Status: folded into the skill's references/marvelous-designer.md §8 ("Give each fabric its real collision thickness", still [mine, untried]) (2026-12-06)

### 2026-12-04 · Modelling · Give the upper binding its own edge at a wrap overlap (Kunoichi)

The 1.0.0.8 in-game screenshot showed the white diagonal trim blending into the white hem. A clay render with each
pattern piece coloured separately identifies the visible junction as the left neckline binding against the left hem
band. The position weld and shared thickness leave no turned edge there, so lowering the flap and trimming the hidden
right hem alone did not resolve the visible join.
- Evidence: `docs/validation.md`, Kunoichi 1.0.0.8; the user's right three-quarter screenshot and the colour-coded
  close-up in `reference/game/kunoichi/overlap-baseline/`.
- Status: folded into the skill's references/marvelous-designer.md §8 ("Bring it in", "The upper binding at an overlap gets its own turned edge"; fixed in 1.0.0.9 by turn_lap_edge) (2026-12-06)

### 2026-12-04 · Fit · Trace the closures and what they hold before approving a draped top (Kunoichi)

The Kunoichi panels have bust darts and reach the nape, where the straps are sewn together under the bow. The collar
slit resembles the reference, but there is no working opening in the draft. At the ribs both long cord runs reach the
centre bow, but each short upper run stops with a 5 mm centreline gap at the side junction and no loop. Right eyelets
all land on the under-panel; the lowest is 11 mm from the outer binding. The outer corner is held by the drafted seam
into the opposite hem, not by the lacing. The MD simulation froze the hems and used the since-removed back band, so it
does not verify support from the current ties. A garment check should trace the fastening points and look with the body
hidden, then simulate the same closures that will actually ship.
- Evidence: [sew plan](../tools/kunoichi_md_made.py#L167), [cord routing](../tools/create_kunoichi_top_cords.py#L258),
  the installed-version views in `reference/game/kunoichi/construction-audit/`, and the local
  `reference/game/kunoichi/cord-construction-probe.py`.
- Status: folded into docs/garment-review.md ("3. Construction", how it opens and closes: trace with the body hidden, simulate with the closure) (2026-12-06)

### 2026-12-04 · Fit · The Kunoichi hem moves when released without its lacing

Opened a copy of drape d through md-mcp, removed the back band and released all freezes. In 360 CPU simulation frames,
the left and right hem bands moved a median 29.7 and 20.6 mm, and the outer binding moved up to 54.1 mm. The original
nape seam stood in for a closed clasp. The test had no lacing tension, so it establishes that the hem needs the ties.
The live scene was saved to a recovery copy before the test and reloaded afterward.
- Evidence: `reference/game/kunoichi/closure-drape-check/released-measurements.txt`.
- Status: folded into docs/garment-review.md ("3. Construction", how it opens and closes; Evidence: 21-30 mm [measured]) (2026-12-06)

### 2026-12-04 · Skinning · A small cord junction must not inherit weights from a distant tassel (Kunoichi)

The new side-lace knot has 86 vertices, a count the bow skinner also sees on tassel parts. The first posed export
moved the knot on the distant bow tail's weights. A component must be near a tail tip before it borrows its weights.
- Evidence: [bow skinning](../tools/skin_kunoichi.py#L286), `reference/game/kunoichi/poses-closures.log`.
- Status: folded into the skill's references/skinning.md ("A standing bow moves as one": find a bow's parts by where they are, never by a shape statistic) (2026-12-06)

### 2026-12-04 · Modelling · Check what holds each piece before refining its drape or texture (Kunoichi 1.0.0.9)
A Codex session, asked by the user to look at the 1.0.0.8 top, found the faults were construction, not drape: the lap's
binding and hem band shared a welded edge and read as one strip; a short lace ended short of the long run it should
tie into; the collar slit at the nape had no fastening. It fixed each by giving it what holds it (a turned edge over
a tucked hem, a knot, a hook-and-eye), and checked the ties matter: hems released in MD without lacing tension moved
2-3 cm. Before refining a drape or a texture, name for every piece what holds it there and make that visible. The
user: "good enough".
- Evidence: `docs/validation.md`, Kunoichi 1.0.0.9; `projects/kunoichi/review/top-closures.png`
- Status: folded into docs/garment-review.md ("3. Construction": Held by, answer before refining a drape or a texture) (2026-12-06)

### 2026-12-04 · Working with the user · Audit every change for whether it could exist, before showing it
The user, after 1.0.0.9: "you absolutely need to audit what you've changed to confirm that it structurally makes
sense. What you had created previously could not exist in reality." They have raised this before. 1.0.0.8 passed my
checks (clay renders, crossing counts, skin gaps) and still welded a binding to the hem band it lapped over, left a
lace ending in the air, and gave the collar no opening. Proposed gate [mine]: with every clay or build, a table of
each piece: held by (seam, knot, fastener), over or under what, edge finish, how the garment opens; a row with no
real answer is fixed before anything is shown.
- Evidence: `docs/validation.md`, Kunoichi 1.0.0.8 and 1.0.0.9; memory `structural-audit`
- Status: folded into the skill's SKILL.md ("First, every time: the construction audit", at the top) and AGENTS.md (2026-12-04); moved to docs/garment-review.md §3 (2026-12-05)

### 2026-12-04 · Modelling · Every cord end goes somewhere: an eyelet, a knot, a bead (Kunoichi top, 1.0.0.10 clay)
The construction audit of the 1.0.0.9 top found every cord end unfinished: laces stopped on the cloth as pegs with cut
tips, the bows' loops were closed rings cut open by the knot ball with their cut ends standing out of it, tails began
just outside the ball, and each tassel's ring, bead and skirt were three solids with 1-2 mm gaps. Built as the cord
each is: a lace turns about the hole's rim and goes in square, its end under the panel (the painted hole must be wider
than the cord: 2.4 mm against a 2.2 mm cord, not 1.6); a bow's loop is cord folded back with both ends inside the
knot; tails start inside it; a tassel's head is threaded on the tail's end and its skirt grows out of the head; the
knot sits on top of the runs it ties and its loops are lifted over them (laid on the skin they passed through the
runs). Open edges on the top's cords went from 136 to 48, all of them hidden inside tassel heads.
- Evidence: `tools/create_kunoichi_top_cords.py` (into_eyelet, into_knot, over_runs), `tools/kunoichi_lib.py`
  (bow ends_in_knot, tassel threaded); `projects/kunoichi/review/top-1010-clay.png`
- Status: folded into the skill's references/garment-details.md ("3. Gathers, ties and pulls", Cords) (2026-12-06)

### 2026-12-04 · Modelling · A cord laid along facet normals reads as lumpy; smooth the normals along it (Kunoichi)
Offset point by point along each body facet's own normal, a cord stepped from facet to facet. Offsetting along normals
smoothed along the cord's length (10 rounds), then pushing out only where it came nearer the surface than its
clearance (nearest distance to the top and the skin), gives a cord that runs smooth over the facets as one under
tension does. A bow's loops placed the same way kinked; smoothing them along their length and pushing out again fixed
them too.
- Evidence: `tools/create_kunoichi_top_cords.py` relax(); `tools/kunoichi_lib.py` bow()
- Status: folded into the skill's references/garment-details.md ("3. Gathers, ties and pulls", Cords) (2026-12-06)

### 2026-12-04 · Tooling · A section centre taken from a vertex band jumps at the underbust; smooth it in height
`cy(z)`, the body's section centre from the vertices within 6 mm of z, jumped by centimetres where the breasts'
vertices entered and left the band, and every point placed by angle about it jumped too: a back run went 7 mm
backwards in x and kinked, the kink seen in every earlier render of the back. Smoothed along z (a Gaussian of 1 cm on a
2 mm grid) the run is monotonic and the eyelets did not move. Any per-height measurement that places geometry should
be smooth in height before it is used.
- Evidence: `tools/create_kunoichi_top_cords.py` _cy_raw / cy
- Status: folded into the skill's references/modelling.md ("Building blocks": "Smooth any per-height measurement in height") (2026-12-06)

### 2026-12-04 · Modelling · A wrap's lapped end is held by the side closure: run it to the edge and lace through it (Kunoichi)
In game (1.0.0.10) the user circled the wrap band's end at the laced side: "what is holding these together here?
Velcro?" The drape cut it on a slant to a point touching the side edge only at the hem, so the lowest eyelet sat above
it in the panel and nothing joined the two layers. The user's own instinct: "one of the eye hooks/strings should be
attached here". Squared along the laced edge (rising 8 mm over the hem band beneath, which it now covers), with the
lowest eyelet through it, the lacing holds the overlap closed. When an overlapping layer ends at an opening, its end
belongs to that opening's closure. The user then made it an audit question: "If a garment has overlapping pieces,
always consider what is holding them in place". My audit had passed the corner on layer order alone, so the question
is now its own rule in the construction audit (AGENTS.md; the skill's SKILL.md, "First, every time").
Same day, the next build: a side bow placed at a height read off the pack (127 cm) sat 3 cm under the top's hem, on
bare skin; the audit row said "sewn on at its knot" without naming what it touched. The user: "stray string tie
stuck to the side". "Held by" must name a piece the part actually meets on the built mesh: measure the nearest
garment surface from its knot or end before writing the row (1.0.0.12, `docs/validation.md`).
- Evidence: `tools/import_kunoichi_made_top.py` square_lap_end, `tools/create_kunoichi_top_cords.py` lap_end;
  `projects/kunoichi/review/lap-end-laced.png`
- Status: folded into docs/garment-review.md ("3. Construction": Overlaps, a layer ending at an opening is held by its closure; Held by, measure to the piece it meets) (2026-12-06); fixed in 1.0.0.11 and 1.0.0.12

### 2026-12-05 · Design · Many pointed tips, each with a tassel, read in game as a jester's costume (Kunoichi)
The first Kunoichi skirt (four hanging panels, each cut to a point with white binding and a tassel at the tip) matched
its picture, but in game the user: "it looks like a jester's costume ... in-game it looks silly". The picture showed
the points half hidden by the pose and the drape; worn and moving, the repeated white-bound zigzag with a bobble on
every point is the jester's motley. Before building, count the hanging tips and the danglers on them, and ask how
the piece reads from a game camera, not only whether it matches the picture.
- Evidence: `docs/validation.md`, Kunoichi 1.0.0.12 in-game note; `tools/create_kunoichi_skirt.py`
- Status: folded into docs/garment-review.md ("1. Design": reads as the garment, judged from a game camera, count the tips and danglers; Evidence) (2026-12-06)

### 2026-12-05 · Marvelous Designer · A gathered seam: place the piece at its cut size; place it clear of the body (Kunoichi skirt)
Two things the drafted skirt (front panel and back half-skirt on drawstring channels) taught:
- MD's traced import (`ImportObjectType = 2`) scales a piece to the size it is placed at in 3D. Each panel was cut 15%
  wider at its top than its channel, to gather [mine], but placed with its top on the channel: MD made the front -5.4% and
  the back -9.9%, the gather was gone, and `mdsew.sew_by_position` found no run of the right length, so nothing was sewn
  and the panels fell to the floor (drape b). Placed at full size, the top edge standing out from the channel about the
  hips' axis, the import is within 0.6% and the seam pulls the edge in and gathers it (drape c).
- A piece placed through the body comes out drawn into its hollows. The half-skirt ruled straight from channel to hem
  started 25% inside the seat; MD pushed it out and left it pinched into the cleft (drape a). Placed with every point at
  least 12 mm off the body under and above it [mine], it hangs from the seat across the hollow, as cloth does.
- Evidence: `tools/kunoichi_md_skirt.py` (wide, the back's placement), `projects/kunoichi/review/skirt-md-c.png`
- Status: folded into the skill's references/marvelous-designer.md §8 ("Place each piece at its cut size, clear of the body") (2026-12-06)

### 2026-12-05 · Audit · Loose cloth lies on the tape-measure line, not in the hollows (Kunoichi skirt)
The drawstring channel of the new skirt was built 4 mm off the skin at each angle round the hips. It dipped 26 mm into
the hollow above the cleft, and the gathered half-skirt under it followed the crease down. The user, looking in MD:
"Why would the rear panel follow the buttocks crease exactly?" A cord pulled round the hips is taut and lies on the
section's convex hull; the Eternal dress's back dips 11-14 mm there and is flat 5 cm lower. Built on the hull (+4 mm),
the channel runs straight across (drape d). The user then asked for it as an audit rule: it is in the construction
audit (SKILL.md, AGENTS.md), and `mdsew.hull_depth` reports each drape's depth inside the hull (drape c: channel 17.6
mm, half-skirt 24.7; drape d: 0 and 10.4, the 10.4 a gather fold at the centre just under the channel).
- Evidence: `tools/kunoichi_md_skirt.py` (hull_r), `.claude/skills/bg3-outfit-blender/scripts/mdsew.py` (hull_depth)
- Status: folded into the outfit skill's SKILL.md ("First, every time") and references/marvelous-designer.md §6, and AGENTS.md (2026-12-05); the rule moved to docs/garment-review.md §2 (2026-12-05)

### 2026-12-05 · Marvelous Designer · A half-skirt off the seat: flare it, don't gather it, and give it a deep channel (Kunoichi skirt)
After the channel went onto the hull, the half-skirt still dipped inside the tape line just under the channel at the
centre back (drape d, gathered 15%, flare 1.15: 10.4 mm, 0.81% of its points over 5 mm). Gathering puts its folds
exactly there. Ungathered, an annular sector needs a flare of about 1.32 or more for its hem to clear the hips (1.15
gave a 576 mm hem against about 660 needed); at 1.35 the dip fell to 8.7 mm, 0.29% (drape e). A 30 mm channel instead
of 20 [mine] holds the top edge flat over a deeper band and leaves 6.0 mm over 4 points (drape f). Also: MD's importer
rescaled the ungathered piece by +6.15% and the sew failed; `mdsew.shrinkage` now reads each piece's scale and the
drape sets it back, and `sew_by_position` matches the traced lengths at that scale.
- Evidence: `tools/kunoichi_md_skirt.py` (back_gather, back_flare, channel_mm), `projects/kunoichi/review/skirt-md-back-de.png`, `projects/kunoichi/review/skirt-md-f.png`
- Status: folded into the skill's references/marvelous-designer.md §8 ("A skirt hung from a channel"; the shrinkage fix in "Place each piece at its cut size") (2026-12-06)

### 2026-12-05 · Release · Refits for a modded body: how Dulcet installs, and how refits for it ship
A player asked for Dulcet A refits (Nexus message, 2026-12-05). Dulcet Bodies (Nixmori, Nexus 6368) is a softer
Body Type 1 ("Shape1": humans, half-elves, elves, drow, githyanki, tieflings) in two shapes, A (pear) and B
(hourglass), one at a time. It installs in one of two ways. The **standalone pak** replaces the body for every Body Type 1
character, companions included; it conflicts with other body-shape mods because they edit the same files. The
**Unique Tavs** version changes only the player's own Tav. Refits ship in two ways on Nexus:
- **New items in a container** in the Tutorial Chest and at traders (Alvenia's Wardrobe 18915, Edgy Dulcet refits 6920,
  Dulcet's own clothes). These work with both installs, and companions keep the normal items. Nixmori avoids
  replacers for exactly this reason: a companion's body may not be Dulcet.
- **An override patch** loaded after the original outfit (the Dark Consort patch). It's simplest, but under Unique
  Tavs a companion wearing the outfit gets a Dulcet-shaped mesh on a vanilla body.
Alvenia's Wardrobe ships two versions, one for Unique Tav body textures and one for vanilla. Visible skin in a refit
should match the player's body textures.
- Decided (the user, 2026-12-05): if a Dulcet refit is ever made, it ships as new items, the form players usually
  prefer, and on Nexus only.
- Evidence: the Nexus descriptions of 6368, 18915 and 6920, read 2026-12-05
- Status: folded into the skill's references/other-bodies.md ("Modded bodies", before the contents) (2026-12-06); decided: new items, Nexus only

### 2026-12-05 · Cloth · Set a skirt's hold height by how deep its held edge sits in the colliders (Kunoichi skirt)
Held to z 1.045 (2 cm under the channels' seam), the rows within two rings of the free cloth stood 33-48 mm inside the
body's colliders at z 1.00-1.06: a shelf in the making (references/cloth.md §3). Lowered to 0.97 (Mulhorandi's hold, passed
in game with up to 53 mm), the deepest is 23.3 mm. Measure the depth of the last held rows before choosing the height.
- Evidence: `tools/skin_kunoichi.py` HOLD comment; `docs/validation.md`, Kunoichi "1.0.0.13"
- Status: folded into the skill's references/cloth.md ("3. The held part", hold height by the held rows' depth in the colliders) (2026-12-06)

### 2026-12-05 · Skinning · A cloth skirt's held part keeps the thighs' share where the seat moves under it (Kunoichi skirt)
Mulhorandi's hang moves the thighs' share of the skin's weights to the pelvis down to the hang's top. On a half-skirt
held over the seat, the seat came through the held part already in idle (200 pairs, her right side behind, z 0.99) and
in the run (341). Keeping the thighs' share and starting the hang at the hold (0.90-0.97) gave 88 and 47; the sprint,
where the thigh lifts into the front panel, went 280 -> 368. Pop Princess found the same (held part on the body's own
weights). Counted with only the held faces in the game's loops (`pinned_only.py` with `check_kunoichi_poses.py`): the
free cloth is the solver's, so count what skinning alone moves.
- Evidence: `docs/validation.md`, Kunoichi "1.0.0.13" (Weights); `tools/skin_kunoichi.py` options skirt-thighs, hang-top
- Status: folded into the skill's references/cloth.md ("3. The held part", which contradicted it before and now splits by clear of or close over the seat) and references/skinning.md (the kinds table) (2026-12-06)

### 2026-12-05 · Skinning · A bow over the hip crease: the skin's weights under it made it worse (Kunoichi sash)
The sash bow at the front of her left hip is on the channel's weights, and the thigh comes through it as the hip flexes
(run 168 pairs, sprint 403). On the skin's weights at the knot (rigid) it was worse in every loop (run 314, sprint 618):
one point's skin doesn't follow the crease round it. Untested: the knot further back toward the side seam.
- Evidence: `tools/skin_kunoichi.py` option bow-on; `docs/validation.md`, Kunoichi "1.0.0.13"
- Status: folded into the skill's references/skinning.md ("A standing bow moves as one": over a crease, keep the bow on its garment; the knot moved back toward the side seam is still untested) (2026-12-06)

### 2026-12-05 · UV · A thin cord unwraps to a point; cut it into short cells first (Kunoichi sash)
One sash tail came out of the unwrap as 600 zero-area faces. Cut into 4 cm cells (`CORD_CELL`, as the other cords) it
unwrapped cleanly.
- Evidence: `tools/uv_kunoichi.py` STRIPS, KN_Sash
- Status: folded into the skill's references/uv-layout.md (Pitfalls) (2026-12-06)

### 2026-12-05 · Export · The joined mesh counts fewer self-crossings than its pieces summed (Kunoichi)
The clothes' export gate counted 5,376 self-crossings on the joined Body against 5,428 summed per piece: 52 pairs
touch at the top's seams and join into one. Same 52 in 1.0.0.12. Set the gate from the joined count.
- Evidence: `tools/export_kunoichi.py` JOINTS_BODY
- Status: folded into the skill's references/failure-modes.md (Divine and the builder: crossing gate after joining) (2026-12-06)

### 2026-12-05 · Accessories · A hip accessory reads the garment under it: refit it when that garment changes (Kunoichi fan)
The new skirt's channels stand higher and further out than the old skirt's band, and the fan and its hip cord crossed
it at rest (523 and 114 pairs). The cord now rides on the channel's top (+1.5 mm) and the fan leans to it. List what
reads a piece before rebuilding it (SKILL.md, "Finished items that read this one").
- Evidence: `tools/create_kunoichi_accessories.py` docstring; `docs/validation.md`, Kunoichi "1.0.0.13"
- Status: folded into the skill's references/accessories.md ("1. Plan") (2026-12-06)

### 2026-12-05 · Working with the user · The garment review lives in one file, and the build checks for it
The user asked for an audit of the instructions so the garment rules "don't get forgotten about" in session work:
"does this garment make sense in the real-world. Could it actually exist, would a garment designer actually do
this?", "Does the garment fit the body naturally for how it's designed?" Found: the construction audit had three
copies that had drifted (AGENTS.md, SKILL.md, a memory note); the design question, the fit of skin-tight pieces and
thickness were not in it; nothing checked that it was done; and SKILL.md (80 KB) is summarised away in a long session
while AGENTS.md is not. Now: the rules are in `docs/garment-review.md` only (design, fit, construction rows with a
thickness column, fresh eyes), the four questions are in AGENTS.md, the record is `projects/<item>/review/audit.md`
(`outfit.py audit <item> --new | --stamp`, stamped with the meshes' hashes), `build` warns and `deploy` refuses while
it is missing or older than the mesh, and a `garment-reviewer` agent judges the renders without seeing the table.
Not done, offered: the measurable rows in `check_garment.py` (hull depth for any hanging piece, back-layer share,
open edges, cord ends), slimming SKILL.md, a hook that re-injects the file after a summary.
- Evidence: `docs/garment-review.md`; `bg3outfits/audit.py`; `tests/test_outfits.py`, test_garment_review_is_due...; `.claude/agents/garment-reviewer.md`
- Status: folded into docs/garment-review.md, AGENTS.md and the outfit skill's SKILL.md ("First, every time: the garment review") (2026-12-05)

### 2026-12-05 · Marvelous Designer · A corner in a channel's edge splits MD's traced line, and MD 2025.2 can't sew one line to three (Kunoichi skirt)
MD's OBJ importer splits a piece's outline into lines at every corner of the UV outline. A channel built on the body's
convex hull got corners where the hull leaves the seat's lobes to bridge the cleft; its seam traced as three lines, and
the half-skirt's single top line could not be sewn to them (MD 2025.2 has no `AddSeamlinePairGroupPartial`, so no M:N
sewing). Smooth the hull's radius along the angle (a running maximum over half the width first, so it stays outside
the hull, then a Gaussian of 6 degrees [mine]) and give any rise a smooth profile (`RISE*max(0,-sin a)**2`; a plain
`max(0,-sin a)` kinks at the side lines). Then unroll a leaning channel triangle by triangle, so its cut is its placed
size (area 0.996-0.998; a straight strip was 0.92-1.22).
- Evidence: `tools/kunoichi_md_skirt.py` smooth_deg, lift, the channels' unroll; drapes g12 and h sewn 99%/100%
- Status: folded into the skill's references/marvelous-designer.md §8 ("Sewing joins whole lines only") (2026-12-06)

### 2026-12-05 · Modelling · A hull taken from a thin band of body vertices dips under the skin; ray-cast the section (Kunoichi skirt)
The channel's top edge on the hull of the body's vertices in a 4 mm band went wavy (the front channel's cut 33 -> 51 mm
tall) and dipped 5 mm under the skin: a band that thin holds too few vertices. Ray-cast the outer surface every half
degree at a few heights and take the hull of those points.
- Evidence: `tools/kunoichi_md_skirt.py` hull_of
- Status: folded into the skill's references/modelling.md ("Building blocks": "Take a hull from rays, not from a thin band of vertices") (2026-12-06)

### 2026-12-05 · Design · When a waistline rises at the back, lengthen the back so the hem stays level (Kunoichi skirt)
Raising the back channel 30 mm (the user: "it should just barely cover the buttocks crack") lifted the half-skirt's
hem with it, and the reviewer saw a valley at the centre back and a peak in the hem between the thighs. A maker cuts
the back longer by the rise: the sector's radius grows by the lift at each angle, the hem stays level (76.9-78.1 cm
round the back).
- Evidence: `tools/kunoichi_md_skirt.py` b_flat, b_bot; `projects/kunoichi-clothes/review/audit.md`
- Status: folded into docs/garment-review.md ("2. Fit": ease and proportion; Evidence) (2026-12-06)

### 2026-12-05 · Modelling · A channel's top edge on the hull of a band below it stands off the hip like a cuff (Kunoichi skirt)
With the top edge on the hull of the band from 10 mm under it, plus 4 mm, the back channel's side ends stood 13-15 mm
off the hip at the top and 8 at the seam: an outward curl the reviewer read as "a stiff cuff". On the hull at its own
height (4 mm under to 3 over) plus 2 mm [mine], the top is 10-12 mm off and the seam 11-13: the band leans in, as a
contoured waistband does.
- Evidence: `tools/kunoichi_md_skirt.py` OFF_TOP, TOP_BAND
- Status: folded into the skill's references/modelling.md ("Building blocks": "Take an edge's hull at its own height") (2026-12-06)

### 2026-12-05 · Tooling · Blender resolves a relative output path against its own folder, not the repo
`out=projects/...` passed to a background Blender script wrote the renders to `C:\projects\...`. Resolve relative
paths against the repo in the script (`Path(__file__).resolve().parents[1] / out`).
2026-12-06: `tools/render_kunoichi_poses.py` had the same trap (wrote to `C:\reference\...`); fixed the same way. `C:\reference\`
also holds older stray renders from other outfits (dragon-officer, kunoichi, mulhorandi-priestess), left for the user.
- Evidence: `tools/render_kunoichi_review.py` render()
- Status: folded into the skill's references/failure-modes.md (Blender: relative paths) and references/pipeline-scripts.md (conventions) (2026-12-06). Stray older renders in the reference folder on C: left for the user

### 2026-12-05 · Tools · The review's measurable rows are a check; SKILL.md is a 20 KB map; a hook restores the review after a summary
Follow-up to the entry above, at the user's word. (1) `check_garment.py --construction --pieces ... --hanging ...`
measures, per workbench piece, the share with a back layer and its thickness, raw open edges (an edge lying on
another piece is reported as a seam with it), a hanging piece's depth inside the body's hull without the arms (as
`mdsew.hull_depth`), and cord ends that reach nothing. All warnings; limits [mine]. On the Kunoichi workbench: the
skirt 2.0 mm and the sash 0.3 mm inside the hull (pass), the top 16.9 mm at the front between the breasts (3% of it
past 5 mm: for its review to answer), `KN_Brief` one raw 961 mm edge and 61% backed, ten cord ends in `KN_TopCords`
that meet nothing within 4 mm (some are finished ends in one piece with the cord, which the check cannot tell
apart). (2) SKILL.md went from 78 KB to 20 KB: the lessons, the working rules, the stages and the script
conventions moved word for word to `references/lessons.md`, `working-with-the-user.md`, `stages.md` and
`pipeline-scripts.md`; SKILL.md keeps one line per rule and per stage and says to read the stage's section before
starting it. Older pointers of the form "SKILL.md, stage 1" or "SKILL.md, Lessons" now lead through that line to the
reference. (3) `.claude/settings.json` runs `.claude/hooks/garment_review.py` on SessionStart after a compaction and
puts sections 1-4 of `docs/garment-review.md` back in context. Pipe-tested; not yet seen firing in a real summary.
- Evidence: `scripts/check_garment.py` (`check_construction`); `references/stages.md`; `.claude/settings.json`
- Status: folded into docs/garment-review.md §3, the outfit skill's SKILL.md ("Checks", "How this skill is laid out") and handbook-fold's destination table (2026-12-05)

### 2026-12-05 · Modelling · Orient a cord's faces from its own axis, not the body's (Kunoichi hip cord)
`kunoichi_lib.ring_cord` oriented each face of the tube away from the body's axis, so the half of the tube facing the
body was wound inward (720 edges between faces facing opposite ways). It showed only as "no back layer" in the
construction check. A tube's faces point away from the tube's own centre line. Count `not e.is_contiguous` edges on
every piece: the sandals' ankle straps (516), the sash's channel ends (32), the top's lacing (46) and the nape knot (16)
have the same fault, left for now as they passed in game.
- Evidence: `tools/kunoichi_lib.py` ring_cord; `projects/kunoichi-accessories/review/audit.md`, "Construction check"
- Status: folded into the skill's references/garment-details.md ("3. Gathers, ties and pulls", Cords); the ankle straps (516), sash channel ends (32), top lacing (46) and nape knot (16) keep the fault, left as they passed in game (2026-12-06)

### 2026-12-05 · Tooling · What the construction check flags that isn't a fault
`check_garment.py --construction` on Kunoichi: a solid thicker than its reach (the fan, 19 mm) reads as "no back
layer"; a closed ring reads as a cord with two ends at its long axis; a lace that ends through its eyelet stops 4.4 mm
from the panel, past the 4 mm reach; a tassel's thread skirt is a free end; cut cord ends inside a knot are open loops.
Each still gets its answer in the audit; the check finds candidates.
- Evidence: `projects/kunoichi-*/review/audit.md`, "Construction check"
- Status: folded into docs/garment-review.md ("3. Construction", the construction check's known false alarms) (2026-12-06)

### 2026-12-05 · Skinning · Pose checks run the elf's and the human's loops both, by default
The user: "elf and human idle poses and run animations are slightly different and can cause clipping. so we need to
automatically check both elf and human and not just human". Until now the elf's loops were an option (`rig=ELF_F`)
and a missing animation file was printed and skipped, so the gate could pass on the human's loops alone.
`tools/anim_poses.py` now has `MOTION_SETS` (HUM_F: HUM_F and ELF_F, the only body recorded), `motion_sets` and
`loop_files`, which returns each set's idle, walk, run and sprint labelled `run` / `ELF_F:run` and raises when a
file is missing. `tools/check_kunoichi_poses.py` uses it by default: idle and run at 0.2 s, both sets, 24 s. On
Kunoichi 1.0.0.15 the elf's idle crossed the sash with the body in 365 triangle pairs where the human's idle
crossed none; the worst skirt, sash and brief frames against the body were the elf's run. The other outfits' check
scripts (17 `check_*_poses.py` and the render scripts) still choose one rig: change each when its outfit is next
worked on. Which sets move the other bodies is not recorded.
- Evidence: `tools/anim_poses.py` (`loop_files`); `tests/test_outfits.py`; the run above
- Status: folded into AGENTS.md ("Repository rules"), docs/garment-review.md §1, the outfit skill's SKILL.md (stage 4 gate, Lessons) and references/skinning.md ("Test in poses"), references/stages.md stage 4 (2026-12-05)

### 2026-12-05 · Testing · Test each race's own loops: an elf's idle found what the human idle missed (Kunoichi skirt)
The skirt passed the human idle (0 crossings) and the thigh came through it in game on an elf only. Body Type 1 elves
have their own idle, walk, run and sprint; their idle turns the thigh out into the held part's lowest rows, where the
weights blended into the hang. Run every loop a race has of its own (`rig=ELF_F`), and keep a held part on the skin's
weights all the way to its foot.
- Evidence: `docs/validation.md`, Kunoichi "1.0.0.16"; `tools/skin_kunoichi.py` HANG_TOP
- Status: folded into AGENTS.md (pose checks) and the skill's references/skinning.md ("Test in poses", every animation set by default via anim_poses.loop_files, already in place); the held part on the skin's weights to its foot into references/cloth.md ("3. The held part") (2026-12-06)

### 2026-12-05 · Modelling · Vanilla examples for a toeless stirrup stocking and a slingback sandal (Kunoichi footwear)
A sock or legging that leaves the toes out is not new: the game has two. `HUM_F_CLT_Mizora_Footwear_A` is a stocking
cut away at the heel, the sole and the toes, a stirrup band under the arch, its edge folded back so the rim shows a
lip; `HUM_F_ARM_Robe_Umberlee_A_Footwear_A` is the same stirrup, its front edge running diagonally across the ball.
Both are worn over the body's own bare foot, so the toes are the body, not a skin piece. For a sandal with a strap up
the back of the heel, `HUM_F_CLT_Camp_Deva_A_Footwear`: one strap from the sole's back up to a separate ankle-strap
mesh (`_Body_straps`, a closed band with no buckle), side straps running into the sole, and the body's feet lifted as
in the camp sandals. `HUM_F_ARM_Camp_Footwear_Sandals_C_1` has a modelled buckle and a cord round the heel. A survey of
43 HUM_F footwear meshes, three views each, with the scripts: `reference/game/vanilla/footwear-survey/` (git-ignored).
- Evidence: `reference/game/vanilla/footwear-survey/renders/` (`fw2/` views on the body)
- Status: folded into the skill's references/footwear.md ("1. Plan" table row, "3. Model": look up the game's own version first) (2026-12-06)

### 2026-12-05 · Modelling · Two-faced knit with rolled edges, and a band folded over its top (Kunoichi footwear rebuild)
A skin-tight knit given an inner face (0.8 mm off the skin), an outer face (1.8 mm) and a rolled edge of 4 rows came
out clean only after four things. 1. Rolled-edge faces at the sharp corners of a cut fold their UVs (55 triangles);
smoothing the edge's out direction did not clear them, `ul.detach_folds` on the piece did. 2. A band folded over the
edge (a U section) must take stations at the edge loop's own corners plus every 4 mm, with slivers under 1.2 mm
dropped; at even spacing alone it cut its corners through the knit (1389 crossing pairs, then 4). 3. Lay the band on
smooth normals interpolated over the surface, not the face normals: the game body has a couple of dozen facets round
a thigh, and a band on face normals spiked out at one station group. 4. Lift the knit under the band 0.6 mm, faded
over 25-35 mm, not 5: the facets are that coarse. A strap that runs into a sole wants a straight start down behind the
curve it climbs, and its lowest stations free to lift off the skin: held fixed, they cut the heel. Where a strap turns down
into a slot, set its thickness direction level and square to the drop: the surface normal at the bottom of the foot's
side runs along the path there and pinched the band flat (the reviewer: "pinched ... a raw cut"). And an opening's
edge on a skin-tight piece bridges narrow hollows only, as an elastic edge does. Lifting along the normals to the
neighbours' mean (120 rounds) changed nothing visible; moving the loop out to its whole section's convex hull
straightened it, but stood the heel edge 4.2 mm off behind the ankle bone as a fin (the third look) and lifted the toe
edge's ends off the toes' sides; a hull taken point by point over a 25 mm window went jagged between the small toes.
What held: the toe edge to the whole hull, upward only; the heel edge to the hull within 12 mm of each point, smoothed
along the loop; both capped. Smoothing the toe loop's lift folded the rolled corners' UVs (12,606 overlapping
cells); a face detached for a fold sits on the neighbour it folded over until the atlas is packed again. A buckle with a strap threaded
through its bars cannot be rigid: one averaged weight set let the strap bend past bars 0.2 mm off it in every idle
(112 and 215 pairs); each buckle point on the nearest strap point's weights, 48 and 70 (a lapped strap's layers alone).
- Evidence: `tools/create_kunoichi_footwear.py` (legging, top band, heel strap), `tools/uv_kunoichi.py` (legging
  branch); `projects/kunoichi-footwear/review/audit.md` (1.0.0.17)
- Status: folded into the skill's references/footwear.md ("3. Model": two faces and a rolled edge, straps into a sole) and references/garment-details.md ("2. Seams, edges and hems": a band folded over an edge; "4. Hardware and closures": a threaded buckle takes the strap's weights, the method left to skinning.md) (2026-12-06)

### 2026-12-05 · Design · An outfit is one costume: top half, bottom half, optional extras
A Nexus commenter asked for the outfits to be broken into modular parts that mix with other mods. The user's answer,
now a rule: an outfit is "a full costume piece" split across the camp slots to fill them, "not intended to be modular
with other outfits". Camp clothes are the top half, camp shoes the bottom half with whatever is fitted over the shoes
(the Y2K jeans' hems bunch over the sneakers, so the two are one item), and Underwear items are optional extras made
only "when the body costume doesn't depend on it to make sense". Checked against the shipped outfits: the shoes are
their own item wherever they stand alone, and legwear goes with the shoes it is fitted over.
- Evidence: the outfits' `outfit.json` slots; the Sock Hop scarf moved into the dress (2026-11-27)
- Status: folded into `docs/garment-review.md` §1 (with the audit form's Design line), `AGENTS.md` question 1,
  `references/stages.md` stage 1 (Slot) and `references/accessories.md`


### 2026-12-05 · Publishing · The Nexus search request's shape
`POST /v3/mods/search` takes `{"query": "dye", "filters": {"games": ["baldursgate3"]}, "pagination": {"type":
"cursor", "page_size": 50, "cursor": <meta.next_cursor>}}` (leave `cursor` out on the first page; null is refused).
Results come sorted by endorsements, with `meta.total_count`. An unknown field is refused with a 422 that names it,
which is how the shape was found. Tested on a dye search: 154 BG3 results over four pages [measured].
- Evidence: this session's search for make-your-own-dye mods (EasyDye, Nexus 12007)
- Status: folded into the bg3-mod-publish skill's references/nexus.md ("What helps a page be found") (2026-12-06)

### 2026-12-06 · Export and release · A skin piece needs skin_suffix, or it is drawn in the item's dye (Kunoichi footwear)
The lifted feet of a sandal (a `..._Skin` mesh) showed red in game, toes and all: the item's `art/material.json` had no
`"skin_suffix": "_Skin"`, so the builder put the skin mesh on the item's own dyed material. Nothing failed: the build,
the export and the review renders (which draw the skin piece in a skin colour) all passed. Whenever an item exports a
`_Skin` mesh, set skin_suffix, and read the built Visuals.lsx: its `..._Skin` ObjectID takes the body's skin
MaterialID (bg3outfits/material.py SKIN_MATERIALS). Since 2026-12-06 the builder refuses a mesh whose name (LOD suffix
dropped) ends in `_Skin` when skin_suffix is unset (`skin_objects` in bg3outfits/assets.py; the test
`test_a_skin_mesh_without_skin_suffix_is_refused`); every other item with `_Skin` meshes already set it. Packs are not
byte-identical from build to build (three Kunoichi builds of the same inputs, three hashes), so compare a pak's
inputs, not its hash.
- Evidence: `docs/validation.md`, Kunoichi "1.0.0.17" (in game) and 1.0.0.18; `projects/kunoichi-footwear/art/material.json`
- Status: folded into docs/windows-workflow.md (the `skin_suffix` paragraph) and the builder check (2026-12-06); the pak-hash note stays open


### 2026-12-06 · Textures · Knit creases from the bend field: ankle poses, a window, and the curve-to-texel steps in foldlib (Kunoichi leggings)
Creases on a skin-tight stocking, placed where the body bends, as Derethee's knee creases were. Three things learned:
`foldlib.body_field`'s default pose set has no foot bends, so the front of the ankle read 0.017 at most; with
`skinlib.foot_poses` weighted in (body_field now accepts their names: ankle-up-20 2.0, toe-off 1.0, ankle-down-30 0.5
[mine]) it reads 0.039-0.046, and above the ankle strap still 0. So a stocking's bunching just above the ankle (the
Kunoichi source shows it) is slack, not bending, and the field will not draw it. Behind the knee the field is strong
(p90 0.138, max 0.179) with ridges across the leg; the knee's front and sides (0.03-0.08) have ridges running up the
leg, which would draw vertical lines over the kneecap: trace only the faces facing back. A z window per crease group,
each with thresholds from its own distribution (folds.md section 1). The steps from curves to texels (curve samples,
the two nearest curves' distances, compression and taper) now live in `foldlib.piece_curves` / `texel_folds`;
`tools/texture_dorothy_outfit.py` keeps its own copy (moving it is separate work: its output must stay identical).
Painted creases do not move with the leg, so they start shallow. In game the user picked the shallower of two (A: 0.9 mm
behind the knee, 0.6 at the ankle, p95 about 0.13 mm; B was 1.8 times deeper), 2026-12-06.
- Evidence: `tools/texture_kunoichi.py` ("knit creases"); `docs/validation.md`, Kunoichi 1.0.0.19-1.0.0.21; `projects/kunoichi/review/leg-creases-ab.png`
- Status: folded into the skill's references/folds.md §1 (foot poses, a window per crease group, slack isn't compression, start shallow) and §5 (curves to texels in foldlib.piece_curves / texel_folds; Dorothy's copy still to move) (2026-12-06)

### 2026-12-06 · Tooling · An outfit's texture script rewrites material.json: it must write every setting the build needs
`tools/texture_kunoichi.py` writes `art/material.json` from scratch (shader, masks, colours) and had no `skin_suffix`,
so the 1.0.0.18 hand fix would have gone at the next texture run. It now writes it for the footwear; the builder check
of the same day would have refused the build anyway. Any outfit script that writes material.json must carry every key
the item needs (skin_suffix, glass/two-sided/layer suffixes, vertex_color_mask).
- Evidence: `tools/texture_kunoichi.py` (SKIN, before MATJSON.write_text)
- Status: folded into the skill's references/pipeline-scripts.md (conventions) and references/failure-modes.md (Divine and the builder) (2026-12-06)

### 2026-12-06 · Cloth · A short back panel needs a short grade too: the seat passes it in the sneak (Kunoichi skirt)
cloth.md §4 says to keep the proxy's grade short where the body passes the skirt's skinned shape (in front, over the
thighs) and long behind, where nothing does. That held for Sock Hop's full skirt, whose back hangs clear of the seat. The
Kunoichi back half-skirt hangs close over the seat, and with a 25 cm grade (Mulhorandi's) it was still held 52-88 % there;
in the sneak walk the seat and thigh came through it (up to 30 mm through the skinned shape at z .875), seen in game.
12 cm and 4 cm both fixed it; the user took 12 for its movement. Rule: ask per column whether the body passes the skinned
shape in a crouch (the pose check's crossings on the held rows say so), not whether it is front or back. Measure with
`check_kunoichi_poses.py` and the `seat-above` view of `render_kunoichi_poses.py`.
- Evidence: `docs/validation.md`, "Kunoichi skirt: the thigh through the back in the sneak walk"; `tools/skin_kunoichi.py` SKIRT_EASE
- Status: folded into the skill's references/cloth.md ("4. Paint", the grade decided per column by whether the body passes in a crouch; Kunoichi rear grade 12 cm, 1.0.0.23) (2026-12-06)

### 2026-12-06 · Design · Judge each garment without the extras: a gap an Underwear item fills is still a gap (Kunoichi skirt)
The user, seeing the skirt's back stand out: was it shaped for the fan? It was not: no skirt script reads the fan, and the
fan was fitted over the channel afterwards (1.0.0.13). But the back channel stands about 2.5-3.5 cm off the small of the
back (outer face 23-25 mm past the tape line at z 1.10-1.12, with a 6 mm channel), because its seam was put on the hull
of a band reaching 15 mm under it, and the 30 mm back rise lifted it from the seat onto the hollow above. The fan sat in
that gap and hid it, so reviews with the fan on missed it. Rule: render and audit each item alone too (the
`hide=` option of `render_kunoichi_poses.py`); a raised back edge goes on the tape line at its own height.
- Evidence: `projects/kunoichi/review/skirt-back-standoff.png`; `tools/kunoichi_md_skirt.py` (H_SEAM, BACK_RISE)
- Status: folded into docs/garment-review.md ("1. Design": optional piece, render and review each item alone; Evidence) (2026-12-06)

### 2026-12-06 · Tooling · A tiefling can wear her own mesh of an item (TIF_F.glb), to leave out what her tail passes through
The user made the Kunoichi fan part of the Top, Skirt and Fan and asked to keep it off tieflings, whose tail comes out
where it hangs. BG3 maps an item's visual per equipment race, and Tiefling Female (cf421f4e) is her own race though she
wears Body Type 1's meshes; the builder already gave her a copy of the human visual for her skin (skin twins). Now
`art/mesh/TIF_F.glb` is accepted as her own fit: the item's meshes minus the fan, same maps (shared DDS), the base body's
colliders, her race's own entry with "no parent". The same works for any race-specific piece (TIF_FS for Body Type 3).
Also learned: joining two items' meshes into one GLB makes the export's crossing gate count pairs it never saw (the
fan's hip cord over the brief's hip string, 152 pairs, 0.9 mm), so count the new pairs before trusting the old gate.
- Evidence: `bg3outfits/assets.py` (meshes, layer_objects, build_assets colliders); `tests/test_outfits.py`
  test_a_skin_twin_may_have_its_own_mesh; `tools/export_kunoichi.py` (JOINTS_FAN_WITH); docs/windows-workflow.md
- Status: folded into docs/windows-workflow.md (already there: "A twin can also have a mesh of its own") and the skill's references/failure-modes.md (crossing gate counts new pairs after joining items' meshes) (2026-12-06)

### 2026-12-06 · Skinning · Tails that lie on a garment take that garment's weights below the knot (Kunoichi hip cord)
The Kunoichi hip cord's new knot sits at her back left with two short tails (4.0 and 5.5 cm) lying on the skirt's
back. Rigid on the knot's weights (the cord's where it is tied), the skirt came through them in every loop, the idle
included (35-50 pairs, sprint 576), because the skirt there follows the thighs and the knot follows the hips. Handed
over from the knot's set to the skirt's under them from 5 to 25 mm below the knot, each stopper knot rigid at its
centre, they cross nothing in the idle, walk and run, human and elf. Same rule as the sash's tails (TAIL_IN/TAIL_OUT)
and the headband tails' HANG: what hangs takes its support's weights only until it reaches what it lies on.
- Evidence: `tools/skin_kunoichi.py` (HIP_TAIL); pose check before/after in `projects/kunoichi-clothes/review/audit.md`
  (1.0.0.25 note and the "Measured on the workbench 2026-12-06" paragraph)
- Status: folded into the skill's references/skinning.md ("Hanging spans": what hangs takes its support's weights until it reaches what it lies on) (2026-12-06)

### 2026-12-06 · Modelling · A straight part needs only the rows its shape needs: count triangles per part before export
The opened Kunoichi fan's twelve sticks were built as stadium-section strips with a row every 6 mm, the habit for
curved bands. A stick is straight and tapers evenly, so a row every 30 mm gives the same shape: 9472 triangles became
about 4000, the fan 11720 -> 6280, nothing visible changed. Rule: before the export, list triangles per part (by
KN_Region tag) and ask of each big one whether its rows follow a curve; straight runs, flat panels and plain tapers
need only their ends.
- Evidence: `tools/create_kunoichi_accessories.py` (STICK_ROW); audit.md triangle line (fan 6280, Fan mesh 13040)
- Status: folded into the skill's references/modelling.md ("Checks after every rebuild", "Triangles") (2026-12-06)

### 2026-12-06 · Modelling · A pleated sheet with thickness: offset each face along the mitre, not sideways (Kunoichi fan leaf)
The fan's leaf zig-zags between the inner sticks (23 folds, 0.7 mm thick). Thickening it by shifting the second face
sideways along the arc crossed the sheet with itself at every fold (4125 crossing pairs). Offsetting the middle line
by half the thickness square to each panel, with the folds mitred (the offset divided by the cosine of half the fold
angle), keeps both faces apart; the mitre reaches 1.1-2.1 mm, so the middle line's folds sit that far in from the
stack's faces. Close a strip made with `strip_part(caps=False)` with ladders of quads across each end, wound outward
(wound inward they gave 96 flipped edges).
- Evidence: `tools/create_kunoichi_accessories.py` fan() (row, the leaf's caps); create log "the folds' mitre reaches
  1.1-2.1 mm into the stack"
- Status: folded into the skill's references/garment-details.md ("2. Seams, edges and hems") (2026-12-06)

### 2026-12-06 · Tooling · The clothes export is not byte-repeatable: tangents wobble by 1e-4 (Kunoichi)
Two exports of `tools/export_kunoichi.py --item clothes` from the same workbench differ in the TANGENT accessor of 3
vertices (Body and Skirt, 0.0001 at most); everything else is identical. So the audit's mesh hash changes on a
maps-only re-export. Compare the GLBs' buffers by accessor before calling it a mesh change, note it in audit.md and
stamp again. A fix would round or recompute tangents deterministically in exportlib.
- Evidence: `docs/validation.md`, "Kunoichi 1.0.0.26"; `projects/kunoichi-clothes/review/audit.md` (1.0.0.26 note)
- Status: folded into the skill's references/failure-modes.md (Divine and the builder: mesh hash after a maps-only re-export) (2026-12-06). A deterministic tangent fix in exportlib is still open as code work

### 2026-12-06 · Review · An after-the-fact garment review of a finished outfit finds what the old checks never asked (Mulhorandi)
The Mulhorandi Priestess Outfit (finished 2026-12-01) run through `docs/garment-review.md` at the user's request turned
up three kinds of fault its builds had passed with: no thickness or finished edges on pieces built as one surface (the
simulated skirt, the collar, the girdle's open-backed discs, the brief's flat-cut top); no opening on rigid closed
rings (girdle smaller than the seat, bandeau on a continuous chain, wrist cuffs and ankle bands smaller than hand and
heel); and pieces that touch with nothing joining them (girdle discs, crown plumes' open feet). Every rigid closed
ring needs a row saying what it passes over (hand, heel, hips, head) or where it opens. Its own pose checks had
hard-coded the human loops: run with `anim_poses.loop_files`, the elf idle puts the left arm rings 4.3 mm under the
skin through the whole loop (human idle 0); that turned out to be the chest's skin, which the elf's own arm enters,
not a fault (see the 1.0.0.25 entry below). Mirror-handed workbench renders mislead the fresh-eyes reviewer (it
called the skirt's opening the wrong side): say in the brief which way the renders are mirrored.
- Evidence: `projects/mulhorandi-regalia/review/audit.md`, `-jewels`, `-crown`, `-sandals` (unstamped, faults open);
  `review/construction-check.json` in each (stamped at 1.0.0.25)
- Status: folded into docs/garment-review.md ("3. Construction": rigid closed rings in how it opens; "4. Fresh eyes": say which way renders are mirrored; Evidence) and the audit form's Opening line (2026-12-06)

### 2026-12-06 · Cloth · A collider inside the skin lets the cloth rest inside the body (Kunoichi headband tails)
In game both Kunoichi headbands' cloth tails clipped into her back, standing and moving. The skinned shape they are
driven toward (AnimDriveSpringForce, already Robe_D's 50) crossed nothing in the idle, walk and run, human and elf, so
the drive was not the cause; the colliders were: A's three upper-back spheres had their backs 2 mm inside the skin, so
the cloth settled onto a surface under it, and B had no back spheres. Fix: a chain of small spheres (45 mm) down each
tail's line, each centred along the inward normal so it touches 3 mm outside the skin straight behind it, linked into
capsules, on the bone that carries that skin (Chest_M) [mine]. Rule: measure each collider's outer surface against the
skin under it (it must be outside, by a few mm) and the shape the cloth is driven toward, before blaming the drive.
In Blender's cloth with the chain, the long tails rest 17-20 mm off the back.
- Evidence: `tools/preview_kunoichi_tails.py` (fit=1, BACK_OUT, BACK_R); `projects/kunoichi-accessories/review/audit.md`
  (1.0.0.27 note); in game pending (1.0.0.27)
- Status: folded into the skill's references/cloth.md ("7. Colliders", outer surface outside the skin; in game less clipping but not gone, the short tails at spring 200 passed in 1.0.0.28) (2026-12-06)

### 2026-12-06 · Modelling · A shorter variant is the same piece cut shorter: shape it by height, not by fraction of its length (Kunoichi headband tails B)
For the Kunoichi tails A/B the short tails reused the long ones' builder with a shorter end, and its spread and widening
ran over t = 0..1 of each tail's own length. On the short tails A's whole spread (55 mm off the centre at the end) and
flare were crowded into the last few cm: the fresh-eyes reviewer saw a sharp crease three-quarters down and the ends
forking apart in mid-air. Taken from A's curve by height, B is A's ribbon cut shorter and runs straight to the cut.
Rule: a length test should change only the length; anything parameterised along the piece reads its position in
absolute terms (height, arc length from the support), not as a fraction of the variant's length.
- Evidence: `tools/create_kunoichi_accessories.py` (`TAIL_END_A`); `projects/kunoichi-accessories-b/review/audit.md`
  (1.0.0.27 review)
- Status: folded into the skill's references/modelling.md ("A shorter or longer variant changes only the length") (2026-12-06)

### 2026-12-06 · Cloth · Fixing an after-the-fact audit: what each fix needed (Mulhorandi 1.0.0.25)
- A clip measured against "the body" can be the body's own: the elf idle's left arm rings measured 4.3 mm under the skin,
  but the skin was the chest's, where the elf's own arm goes 24 mm into her side. More room round the ring made it 7.3.
  Before fixing a clip, ask which bone's skin it is in, and whether the limb itself is inside that skin.
- A cloth's top held under a band moves with the band: give the cloth and the cords under the band the band's weights
  (blended over 12 mm from the band's lower edge). On the thighs' weights the skirt's top came 0.8-1.1 mm through a band
  0.7 mm over it in the idle, walk and run; with the band's, 0 in every human and elf loop.
- A rolled hem on a simulated sheet is a tube joined to the visible mesh only; the proxy stays the plain sheet (the
  exporter takes different vertex counts, as Kunoichi's thick skirt did). Leave the tube's faces out of the pose check's
  "held part": they face every way and the outward test counts the body through them, even at rest.
- A turned edge made by extruding a cut edge inward and down shades the outer face's top edge into scallops: flat-shade
  the turn's faces so the outer face keeps its own normals.
- A smooth backing needs few rows: the collar's underside copied the 21 relief rows (+10k triangles); five rows give
  the same shape for +1.7k.
- Evidence: `projects/mulhorandi-regalia/review/audit.md`, `projects/mulhorandi-jewels/review/audit.md` (1.0.0.25);
  `tools/mulhorandi_lib.py` hang() and brief(), `tools/create_mulhorandi_cloth.py` hem()
- Status: folded into the skill's references/cloth.md ("5. Proxies and linings": rolled hem on a simulated sheet), references/skinning.md ("Layered cloth from a drape": cloth under a band takes the band's weights; "What the counts don't tell": the body's own clip) and references/modelling.md ("Turned edges": flat-shade an extruded turn; a smooth backing needs few rows) (2026-12-06)

### 2026-12-06 · Cloth · Long hair is not cloth: a bone chain on springs, held by joint limits (game data)
The user asked why ponytails don't clip into the back when the Kunoichi headband's cloth tails do. In the game's hair
bank (`Shared.pak`, `Public/Shared/Content/Assets/Characters/[PAK]_Hair/_merged.lsf`) the long styles have no cloth:
each visual has its own skeleton (`SkeletonResource`) with a few hair bones (`Hair_FemStraight_Long_B_0..2`), and that
skeleton's `SpringResourceID` points to a `_Spring.bin` (SEBD binary: rigid bodies per bone, a constraint between each
pair, some with Head_M / Socket_Hair_Neck1_M as anchors). The hair is skinned to those bones, so it swings as a few stiff
segments within each joint's limits; nothing bends it into the back. Larian uses the same thing on clothing:
`HUM_F_ARM_Headwear_Cloth_Magic_A` has its own skeleton `HUM_F_Headwear_Cloth_Magic_A_Base` (SkeletonSlot "headwear",
bones Headwear1_M..6_M from Head_M over the crown and down the back, about 19 cm behind the spine line, z 1.80 to 1.31)
with `HUM_F_Headwear_Cloth_Magic_A_Spring.bin`; also Githyanki half plate, the Bard hat, Mizora's cloak, HUM_F_CLT_Skirt_A.
The SEBD format isn't decoded here, so a mod can only reference Larian's chains or copy one; our builder has never
written an attached skeleton. Larian's cloth AnimDriveSpringForce, all banks: 25 (3223 entries), 50 (1963), 75 (1224),
100 (913), 200-250 (304).
- Evidence: `reference/game/hair/` (bank, spring .bins, the headwear skeleton as glTF; ignored)
- Status: folded into the skill's references/cloth.md ("12. Tails and ribbons", spring chains as the alternative, Larian's AnimDriveSpringForce range) (2026-12-06)


### 2026-12-06 · Export · A flat-shaded n-gon split into triangles makes near-equal vertices that LSLib merges (Mulhorandi test B)
- The hinge barrels' 8-sided pin heads, flat-shaded and triangulated on export, gave each triangle its own face normal,
  equal to the last bits; Blender's glTF exporter wrote up to four copies of a vertex, LSLib packed them equal and merged
  them (46,902 → 46,889), and the cloth item's GR2 read-back failed (`Accessor[6] ... Value[164003] is out of bounds
  46889`). Smooth-shading the barrels (the heads on their own ring of vertices, so the edge stays sharp) fixed it.
- A check before the build: group the GLB's vertices by position + half-float UV, and count pairs whose normals and
  tangents agree to 0.999: the test went 860 → 2,004 with the flat heads and back to 860 smooth (the Regalia's own 860
  pass). An exact packed-key count found nothing: LSLib's tangent packing is coarser than int16 per component.
- Evidence: `tools/create_mulhorandi_cloth.py` (bandeau, use_smooth), `projects/mulhorandi-regalia-b/review/audit.md`
- Status: folded into the skill's references/failure-modes.md (row beside the MD-seam LSLib merge row) (2026-12-06)

### 2026-12-06 · Accessories · What makes a modelled hinge read as one (Mulhorandi test B)
- The fresh-eyes reviewer took four rounds to pass the bandeau's link hinges: a rod standing in the gap is a loose pin;
  six-sided knuckles at 2.2 mm read as square tongues; heads with nothing between the knuckles hold nothing. What passed:
  three knuckles alternating between the two links (each set toward its own link, lapping its end, touching the other's),
  0.3 mm apart, and one pin through all three that shows in those gaps, its ends past the outer knuckles. 112 triangles a
  hinge (eight-sided). Its last point, the pin's width against the knuckle (1.3 in 2.2 mm), went to the user.
- The views that settled each round: a level close-up straight onto one joint's outer face, and one from above;
  the general clay views never could.
- Evidence: `projects/mulhorandi-regalia-b/review/audit.md`, `tools/create_mulhorandi_cloth.py` barrel()
- The user's decision (2026-12-06): "these details are so tiny they aren't worth the triangles. I would paint them
  on instead". Painted at each link's end in 1.0.0.27 (`tools/texture_mulhorandi.py` hinges()): the hinge is small
  hardware, like rivets and eyelets; the reviewer rounds above say what the painting has to show.
- Status: folded into the skill's references/accessories.md ("10. Rigid plates, bands and joins") and references/garment-details.md ("4. Hardware and closures": small hardware is painted); painted in 1.0.0.27 on the user's word (2026-12-06)

### 2026-12-06 · Modelling · A tied knot is a wrap of the band round its gathered ends, not a ball (Kunoichi headband)
The Kunoichi headband's knot was a flattened ball on a closed ring; the fresh-eyes reviewer read it as a bead every time.
Ridges carved into the ball (four creases, 2-3 mm deep) read as a ribbed bead. What reads as cloth is how a knot or a
bow's centre is made: a core (the band's two ends gathered) with a loop of the band itself (its own stadium section and
width) wrapped round it, narrower where it turns over the top and bottom and fuller across the face; the band narrowing
and standing out a little as it gathers in (here to 55% over 24 degrees); and the tails leaving it gathered (45% of
their width, open 35 mm below). Keep the old knot's outer size so the pins and weights under it don't move. The core
needs no exact fit: just inside the wrap, it shows only at the sides. Skinning that found the knot by its vertex count
broke: find it by shape (every island but the band) instead.
- Evidence: `tools/create_kunoichi_accessories.py` (GATHER_*, KNOT_WRAP_W, TAIL_GATHER); renders
  `projects/kunoichi-accessories/review/renders-1030/`; audit 1.0.0.30
- Status: folded into the skill's references/garment-details.md ("3. Gathers, ties and pulls") (2026-12-06)

### 2026-12-06 · Export · Maps copied from another item's atlas go stale when that atlas is redone (Kunoichi fan)

The Top, Skirt and Fan ships the fan, which is painted on the Headband's atlas: its export copies that atlas's maps and
takes the fan's UVs from it. The Headband's atlas was reflowed in 1.0.0.29 and only the Headband was re-exported, so
the clothes kept the old UVs with the old maps for two builds. It looked right only because the pair was stale
together. Had a later texture run refreshed the copied maps alone, the fan would have worn the Headband's satin. When
one item reads another's atlas, re-export both whenever that atlas changes, and check the shipped pair by sampling the
maps at the shipped UVs (dye channel per triangle), not by looking at the source. Halving a shared atlas for the item
that needs less (here the fan, 2048 -> 1024, pak 38.2 -> 33.1 MB) is a 2x2 mean at export; Blender's Python has no
Pillow, so it reads and writes the PNG through bpy with the colour space Non-Color and straight alpha.
- Evidence: `tools/export_kunoichi.py` (`half_png`); `docs/validation.md`, "Kunoichi 1.0.0.31 and 1.0.0.32"
- Status: folded into the skill's references/pipeline-scripts.md ("Items that read one atlas are exported together") and references/failure-modes.md (2026-12-06)

### 2026-12-06 · Review · An outfit that passed in game still fails the garment review up close (Harlequin, after the fact)

The Harlequin Outfit passed in game on all five races and was reviewed afterwards. The review found 15 faults across
its three items that no in-game look, crossing count or export gate had caught, all of one kind: things that connect
only in projection. A crotch 1 mm wide hidden between the thighs; a garter strap 4-5 mm short of its ring, hidden by
the ring from the front; a clip that stops at the stocking's edge; a pendant floating off its link; a stocking welt
standing 1.6-6.5 mm off the thigh; a strap that is an endless ring under a buckle frame. What found them: the
construction check's "cord ends reach nothing" and open loops, a cross-section cut at each open edge (plane across the
edge, heights off the skin: it tells a turned hem from a raw sheet in one line), side-on and from-above close-ups of
every join, and the fresh-eyes reviewer. The check's open-loop warning alone misleads: 3 of the bodysuit's loops were
the hidden ends of turned hems. Render the close-ups with back-face culling on, as the game draws: an open underside
then shows as a hole. Old per-outfit pose checks ran the human loops only; give them a `rig=` option and run the elf's.
- Evidence: `projects/harlequin-*/review/audit.md`, `renders-1015/`; `tools/render_harlequin_garment_review.py`;
  `tools/check_harlequin_boots_poses.py` (`rig=`)
- Status: folded into docs/garment-review.md ("3. Construction": Joins, side-on and from above, sections at open edges; "4. Fresh eyes": back-face culling; Evidence) (2026-12-06)

### 2026-12-06 · Release · In-game outfit photos from a script: Photo Mode, a placed camera and a DPI-aware capture (Derethee)

First test of real in-game promo shots, Derethee on Shadowheart in camp, eight views round her at 2.4 m, 3840x2160.
What worked: Script Extender's client Lua opens Photo Mode through the HUD's view model (`HotBar` DataContext
`TogglePhotoModeOnCommand`), which hides the HUD and pauses the world; the P key hides the Photo Mode panel. The camera
is placed by writing `PhotoModeCameraTransformRequests.SetTransform[camera] = {Translate, RotationQuat, Scale}`; the
Photo Mode camera looks along its local +Z, a character faces along her local -Z. The `GameCameraBehavior` fields
(Zoom, PitchDegrees) are reset by the game every frame: don't drive the normal camera. A Tick handler reads commands
from a file in the Script Extender IO folder and acks each placement, so a PowerShell capture loop drives it shot by
shot without the MCP: only one process can attach to the game's SE console, so a second Python process can't run Lua
while the MCP holds it. `bg3_screenshot` is not DPI-aware: on the user's scaled 4K screen it captured only the top-left
quarter; set per-monitor DPI awareness before `CopyFromScreen`. Traps: a capture while the user is typing grabs the
Claude window (the game can't come to the front), so the user keeps hands off during a run; place the character in an
open spot first (bushes and the camp chest blocked views); the controller left installed after a run made the game look
frozen to the user, so stop it and leave Photo Mode when done (`PHOTO.stop()`, then Esc if the panel is still up).
Second run (Aerobics, same day): Photo Mode pauses the world, so equipment changed while it is open doesn't show
until you leave it: equip first, then open Photo Mode. The preview setting (P, `PhotoPreviewOn` on the PhotoMode
widget's DataContext) carries over between sessions, so pressing P blindly can show the panel and burn "Take Photo"
into the shots: read `PhotoPreviewOn` and want it true. Neither the HUD's `TogglePhotoModeCommand` nor Esc leaves
Photo Mode (Esc opens the game menu); show the panel (preview off) and click its close button: `bg3_click` x 1890,
y 28, `shot=False`, then check the HotBar widget is Visible. `tools/ingame_photo/crop.py` makes the 1920x1080 views
and the four-panel turnaround.
Simulated cloth (Sock Hop skirt) starts collapsed when equipped and only springs out once she moves; Photo Mode then
freezes it with her hand sunk in the skirt. Walk her 1.5 m back and return (`Osi.CharacterMoveToPosition`, "Walk",
about 4 s each way) so she ends on her spot facing the same way, check a capture, then open Photo Mode. Crops are
lifted (gamma 0.85) by default since the user found the camp shots dark.
If the game has switched to its controller layout (LT/RB prompts), the HotBar widget is gone: open Photo Mode through
any widget whose DataContext has `TogglePhotoModeOnCommand` (HudIndicator works), and the Photo Mode widget is
`PhotoMode_c`. The first key press only switches the UI back to keyboard (`PhotoMode`), so re-read `PhotoPreviewOn`
after every P.
A second model on the same spot (Mosh Pit, Echo Karlach for Body Type 3): a companion who isn't the controlled
character walks off to her own camp place, even after a teleport. Take control of her (click her portrait), teleport
her to the spot in `spots.json`, then face her the same way with `Osi.SteerTo(her, other, 1)` against a character
teleported 4 m in front of the spot, and send that one 14 m away. A taller model needs the camera farther back: at
2.4 m Karlach's horns touched the frame top; `-Dist 2.7 -CamH 1.05 -TgtH 0.95` fits the same crop band. Equipping
moved items off Shadowheart with `Osi.Unequip`, `Osi.ToInventory`, then `Osi.Equip` on the new model.
Facing (Dragon Officer, same day): steering at a companion fails as soon as she wanders, and writing
`Steering.TargetRotation` on the server turns only the server's copy (the client and the orbit still saw the old
facing). What works: drop a temporary item 4 m in front of the spot (`Osi.CreateAt(Osi.GetTemplate(<any outfit
item>), x, y, z, 1, 0, "")`), `Osi.SteerTo(model, item, 1)`, check the client Transform reads yaw 69.2, then
`Osi.RequestDelete(item)`. Only one model needs control at a time: click her portrait before teleporting her.
- Evidence: `tools/ingame_photo/controller.lua`, `tools/ingame_photo/orbit.ps1`,
  `projects/dorothy/publishing/ingame-test-2026-12-06/` (the eight views), `tools/ingame_photo/crop.py`,
  `projects/aerobics/publishing/ingame-2026-12-06/`
- Status: folded into the new bg3-ingame-photos skill (SKILL.md), tools/ingame_photo/spots.json, the skill's references/release.md §1 ("Gallery pictures and the turnaround are in-game shots"), the bg3-character-render SKILL.md and the bg3-mod-publish references patreon.md, kofi.md, browser-fallback.md (2026-12-06); a bg3_photo MCP tool is not built

### 2026-12-06 · Review · After-the-fact review of Hello Owlie: what the review renders and the hull check miss
The Hello Owlie Outfit (live 1.0.0.25) run through `docs/garment-review.md` found the Harlequin pattern again (garter
parts that meet only in projection, closed bands with a decorative slider) plus raw single-sheet clothing (crop top,
belt, straps) and a fur cuff never joined to its boot. Three lessons for the method:
- Cull back faces in review renders only when the item draws one-sided. A `_2S` item (the top, the boots) shows its
  inner faces in game; culled, a strap whose outer face points at the body vanishes and the reviewer calls it missing,
  and a two-sided boot shaft reads as a void. Read the shader from `art/material.json` first.
- `mdsew.hull_depth` with only the arms cut away still counts the A-pose hands at hip height (z 1.08-1.16): every
  point there reads 30-56 mm inside. Cut the hands too, or ignore those slabs.
- The per-slab hull passes an open jacket front that tucks back under the bust (43 mm, bust to hem) because the front
  lies on the rib section's hull. "Falls plumb from what holds it" needs its own measure: the edge's y against the
  bust point's.
- Evidence: `projects/hello-owlie-{top,jacket,boots}/review/audit.md`, `renders-1025/`;
  `tools/render_hello_owlie_garment_review.py`, `tools/check_hello_owlie_poses.py`
- Status: open (fold into garment-review.md §4 and the check_garment hull notes)

### 2026-12-06 · Review · Fixing Harlequin's after-the-fact faults: three were mismeasured, and how the rest were built
Before fixing a review fault, measure it again a second way: three of Harlequin's 15 were partly or wholly the measure.
- The "1 mm crotch" was the facing ends measured instead of the outer edge. The real fault was a neck to 8 mm at y -0.06
  standing 6 mm off the skin (fixed by a ridge minimum, `RIDGE_MIN` 8.5 mm in `create_harlequin_motley.py`).
- The back straps "standing off" came from a horizontal-slab hull. A diagonal strap crosses many slabs, and each one
  reads its edge as far off. Measure a strap square to its own path.
- The "floating" pendant: the body mesh has no neck above z 1.515, so every offset above it reads as air. The real
  faults were a missing bail and a gap in the link.
How the rest were built (techniques worth reusing):
- A strap end is looped round its bar and stitched back on itself, and each piece of hardware is a wire loop
  (`loop_end`, `Hoop` in `create_harlequin_straps.py`). Two 8 mm straps looped on an 11 mm ring need about 55 degrees
  between them; at 31 their loops overlapped (the hip strap rerouted, psi 112).
- Laying a strap along radial rays from an axis errs where the surface is oblique. Use the face's own normal
  (`surf()` in `create_harlequin_boots.py`).
- Cutting a triangulated surface with a plane field leaves slivers (323 edges under 0.4 mm on the glove), and they show
  as puckers. Weld them before building the edge (`ml.tidy(part, weld=0.35 mm)`). Then take each cut face's normal by
  Newell's sum: its first three points can lie in a line.
- An even hem is a profile (lip, inner face) at each edge point, plus a flap that follows the cloth's own surface back
  under it, thinned only where the skin leaves no room (`create_harlequin_glove.py`).
- Cloth round an opening is taut round the hoop. Lifting each point to its neighbours' average does nothing in hollows
  that also curve down along the limb. Lift it out to one smooth line round the section: its convex hull as a radius
  round the hull's centre, smoothed to about 10 waves. Do it radially from that centre, capped at 3 mm and eased in
  over 10 mm. Taking the hull slab by slab gave a "lettuce edge"; a 6 mm cap crossed the cloth 49 times.
- A smoothed line undershoots the bumps (the knuckles' tops), and there the edge kept the skin's wobble. Use the
  smoothed envelope instead: lift the line to the raw one wherever it dips under, smooth again, and repeat about 60
  times (`envelope()` in `create_harlequin_boots.py`, the same loop in the glove's `taut`).
- A plane cut averages each edge point between a vertex on the line and one behind it, so the edge still wavers. After
  the cut, move the edge's points onto the line in the cut's plane, at most 1 mm (more crossed the cloth behind it in
  the palm's deep hollows, 120 crossings).
- A band round a faceted limb (a stocking welt, an ankle strap on a coarse boot upper) copies the facets and reads as
  a polygon from above. Give it the envelope of its section: at 16 waves the welt touches the thigh's corners and
  bridges its flats (median 1.4 mm off, 3.5 where the thigh itself dips in). At 8 waves it bridged too much (4.2).
- Something leaning is shorter along its own axis than the line between its ends. A diamond 30 mm along its axis,
  centred on the midpoint of a 28-degree line, stopped 2.1 mm short of its bail. Hang it from its tip.
- A mirrored piece (`ml.pair`) must clear both sides of the body: the body is not symmetric. The stocking welt lifted
  against her left thigh still crossed her right 30 times. Test the mirrored copy against the drawn body too.
- When the badge finds no free room, reserve it with a placeholder quad in the pack, as on Hello Owlie below. Make it
  square: the packer may turn it, and the patch never turns.
- Cost: undersides and looped ends nearly doubled the motley (38.6k to 71.7k triangles). Five lanes across a strap
  instead of nine, six-sided wire and 3 mm stations brought it back. Bend stations of 1 mm only where a strap bends
  over hardware.
- Before choosing a cut, check that the section there is one clean loop: the thumb's plane took in the web at 5 and
  8 mm past the joint, and gave a clean 62 mm ring from 11.
- Evidence: `projects/harlequin-*/review/audit.md` (rewritten after the fixes), the scripts named above
- Status: open

### 2026-12-06 · Review · Fixing Hello Owlie's after-the-fact faults: hardware chains, folded layers and the badge
What the crop top, garter, button and boot-cuff fixes needed (Hello Owlie 1.0.0.26), as techniques worth reusing:
- A part placed with `placed(part, o, r, u, n)` in a mirrored frame (r × u pointing against n) comes out inside out.
  Run `orient_closed` on every closed part after building, and don't fix the normals one part at a time.
- A chain of eye pins alternates planes: each eye stands square to the loop it hangs from. Place each eye from the
  lowest point of the ring above it, measured along the chain's own line. Don't use the ring's nominal foot: a D-ring
  leaning 4.5 degrees put its curve 12 crossings into the first eye (`create_hello_owlie_garters.py`, `d_pts`).
- A band wrapped round a ring is built in the ring's own frame. Its folded-back layer is an offset of the main layer
  along the main layer's normal, eased out to the ring's radius only at the wrap. A copy shifted in z crossed the main
  layer 96 times. Put rivets on the flat, not on the curve of the fold.
- A tab pushed out along a leaning normal also drops. Put its height back after the push (it hung 1.4 mm below the
  belt loop, joined to nothing: the reviewer saw it).
- Thickness that steps between a binding (8 mm) and the body shades as a sawtooth when the step is one face wide. Ramp
  it over 3 mm on three cut lines (at 1.5 and 3 mm). Four lines opened a hole.
- Low-density UV groups (the inside layer at 0.2) turn tiny faces into zero UV area, and the export gate fails them.
  Collapse faces under 0.05 mm² by their shortest edge before UV, but skip any edge that touches the rim.
- Give each lip of a bound edge its own region tag, so UV cuts the outer face, the lip and the inside apart. Without
  that the lip folds over the shoulder and overlaps itself.
- When the badge finds no free room in a full atlas, reserve it: add a placeholder quad the badge's size to the pack,
  then delete it and put the badge there. Here that cost about 8% of the main density (3936 to 3608 texels/m).
- A cut-away render shows a join that no outside view can: set the orthographic camera's near clip at the target and
  turn off back-face culling (`render_hello_owlie_garment_review.py`, `cut=True`). Hiding pieces lets a view show what
  sits behind them (`hide=[...]`), for example the rivet on the back of the strap behind the heart.
- Colour section renders by region (layer), not by piece. In one-colour sections the reviewer read the boot's cuff as
  loose with a slot into it, because the backing lies 0.6 mm off the shaft and merges with it. With each layer
  coloured, it withdrew the fault (`tags=True` in the render script).
- A strap tab lapped over a belt loop: lap it about 8 mm, past the loop's cut end, and rivet it through. At 3 mm the
  reviewer saw "a sliver under a raw end", and with no fastening modelled it could not judge. A tab bent to follow the
  loop's curved foot crossed itself at the fold. A straight tab that touches over its top 3 mm, riveted there, is
  clean.
- Cost: the top item went from 47,408 to 86,372 triangles. Most of that is the crop top's inside, binding and band,
  and the garter hardware. The fur cuff went from 7,220 to 10,804. Far distance version of the top: 7,554 to 12,095.
- Evidence: `projects/hello-owlie-{top,boots,jacket}/review/audit.md`, `renders-1026/`, `tools/create_hello_owlie_*.py`,
  `tools/export_hello_owlie.py` (JOINTS)
- Status: open

### 2026-12-06 · Review · Creases at the joints are a garment-review question
The user, while adding knee creases to the Harlequin stockings: "Should a particular piece of clothing show creases
around knees, ankles, elbows, hands, etc." Added to `docs/garment-review.md` §2, the audit form
(`bg3outfits/audit.py`, Fit) and AGENTS.md's question 2: name each joint a piece crosses and whether it creases there.
Close and skin-tight pieces do (stockings behind the knee, a long glove in the elbow's crook and at the wrist);
hanging pieces fold by their drape, rigid ones not at all. Methods: the bend-traced knit creases
(`texture_kunoichi.py`, "knit creases") and painted wrinkles (`references/painted-textures.md` §6).
- Evidence: Kunoichi leggings 1.0.0.19-1.0.0.21 (user picked 1x over 1.8x); Harlequin 1.0.0.17
- Status: open

### 2026-12-06 · Texturing · Painted wrinkles on a slanted limb: a camera across it, kept with the picture
The Kunoichi top's paint read-back turns round the vertical axis, which suits a torso. The Harlequin glove runs down
and out along the arm (axis -0.82, 0.23, -0.52; 496 mm), so each view's camera looks across the arm: the arm's
principal axis runs left to right at 2.4 px/mm, in four views (front, back, upper, lower). Each camera's centre, right,
up and toward are saved beside the renders (`cameras.json`), and the read-back uses that frame, so any limb or prop
works the same way. A mask render (glove white, the rest black) picks the cloth's pixels, so no colour threshold is
needed and the mannequin can be any colour. Render the cloth mid grey (0.22), not pale: at 0.55 the satin read near
white and left the model no room for highlights. Leave the body out of views where it fills the background (the arm
seen from above has the legs behind it).
The read-back drew 429 height steps, all at the rolled top hem: the cloth turns 180° within a millimetre, and
neighbouring texels there take opposite views. Fading the painting out over 20 mm under the band left 9 (the knuckle
hem's lip). Fade a painting out before any rolled or turned edge.
- Evidence: `tools/render_harlequin_glove_paint.py`, `tools/texture_harlequin_glove.py --paint`,
  `projects/harlequin/review/glove-wrinkles-ab.png`; four 1536 x 1024 high calls, $0.06 each
- Status: open

### 2026-12-06 · Texturing · Knee creases carry from one outfit to the next unchanged
The Kunoichi leggings' knee creases (bend field, back-facing faces, z 0.48-0.64, 8 mm spacing, 0.9 mm depth) ported to
the Harlequin stockings with only the piece and the face filter changed (`HQ_Region` 106 for the knit, instead of
`KN_Side` 0). They came out at the same depth (±0.14 mm against ±0.13-0.14) and texel density (26 a spacing), with
6 longer creases per leg against 12 on the leggings, because the stocking is a smoother tube. Same body, same field:
the settings belong in the library as the knee's default.
- Evidence: `tools/texture_harlequin_boots.py` "knit creases"; `stage6-texture-boots.json` and Kunoichi's
  `stage6-texture-footwear.json`
- Status: open

### 2026-12-06 · Tooling · Dropping a test item leaves its files in the Toolkit folder
`outfit.py toolkit --apply` copies new files and never removes any. After the Harlequin glove's test item B was dropped
(1.0.0.18), its 16 files stayed in the Toolkit workspace, listed as EXTRA, and Publish Local would have packed them.
After dropping a test item, run `outfit.py toolkit <outfit>` and move every EXTRA file out (they went to
`projects/harlequin/toolkit-backup/20261206-glove-b-removed/`) until it reports 0.
- Evidence: the dry run after 1.0.0.18's sync
- Status: open

### 2026-12-06 · Modelling · A stiff shell over the leg's hollows: lift-only smoothing on its own mesh
The Harlequin boot's upper followed the Achilles dip and the ankle bones "like a sock" (garment review fault 4). Round
each slice the hollows were under 1 mm; the sock look was up the leg. A straight line from heel to collar (the tape line
up the leg) would have lifted the back 11-20 mm and the instep 30-60: a stovepipe, where a real ankle boot narrows from
the heel cup. What worked: smooth the shell on its own mesh, lift only. Each vertex may move out along its normal
toward its neighbours' average, never in (the welt envelope's rule on a surface), for a fixed number of passes (which
sets the widest hollow bridged), with a cap, a start height and the instep left out. 60 passes, 4 mm cap: back 3.9 mm,
below the outer ankle bone 4.0, inner 2.1, 0.5 at most above the ankle. Dead end first: smoothing the radius round the
shoe's spine in polar coordinates. The spine sits near the front, so every oval section read as hollow at its sides
(4 mm lifted on both sides at every height, none at the back). Smooth the surface itself, not a radius about a point.
Second step: 60 passes from z 0.115 started above the ankle bone, so its bump stayed (the reviewer). Measure where the
hollows are before choosing the start height: uncapped (200 passes, 10 mm, from z 0.04) the outer side wanted 4-10 mm
at z 0.09-0.18, on a platform-heeled foot higher than the bare ankle. 150 passes, 7 mm cap, from z 0.09: outer 4-7 mm,
back 4.6, no crossings. Starting at z 0.04 crossed the sole (39 pairs).
- Evidence: `tools/create_harlequin_boots.py`, "The shaft as stiff patent" (`--shaft-passes/-cap/-z` to compare);
  `projects/harlequin-boots/review/audit.md`
- Status: open

### 2026-12-06 · Texturing · A flush zip is paint on the upper, not a thin tape
The Harlequin boot's zip as a tape 0.35 mm proud, with the slit drawn on its maps, still read as laid on to fresh eyes
(teeth proud, a fin edge-on, no stop). What worked: no chain mesh at all. The create script saves the zip's centre line
(rays to the upper at 0.5 mm steps, with the across direction, tilted into the item's frame) to a workbench JSON, and
the texture script paints the upper's texels by their distance across that line: gold teeth, a dark groove, the leather
rounding down into it, a stop at the low end, every change eased over 0.45 mm (0 height steps). Only the pull is
modelled. It saved 1,072 triangles. The same applies to any small hardware set into a surface (the user's rule,
2026-12-03: paint small hardware, model what is large and detachable).
- Evidence: `tools/create_harlequin_boots.py` ZIP_FILE; `tools/texture_harlequin_boots.py`, "The zip set into its slit";
  `projects/harlequin-boots/review/renders-1019/textured-zip-inner-side.png`
- Status: open

### 2026-12-06 · Tooling · Export rewrites every item's GLB; the LODs are not byte-repeatable
`export_harlequin.py` rewrites all three items' GLBs without their distance versions, so `make_lods.py` must run for
every item after any export, not only the one changed. Run twice on the same mesh, `make_lods.py` gives the same file
for the glove but not for the Motley or the boots (the base mesh is identical; the LOD bytes differ). So their audit
stamp goes stale with no mesh change. Before re-reviewing, check the pieces themselves: hash each piece's positions and
weights in the workbench before and after (the Motley's five were identical in 1.0.0.19), and restamp with that noted.
- Evidence: 1.0.0.19 run, `projects/harlequin-motley/review/audit.md` fault 8
- Status: open

### 2026-12-07 · Items · Moving a piece between items: what was never compared now is
The Harlequin garter (drop strap, connector, clip, button) moved from the Motley to the Heels and Stockings, so the
Motley works alone (the user: "make some minimal effort to help our outfits be possibly compatible"). Two things the
per-item checks had never compared showed up once the garter shared a mesh with the stocking: the clip's button crossed
the welt at rest (45 pairs; the export refused) and the clip met the welt in the human idle (4-6 pairs). Fixes: lift the
button until it clears; hardware that grips cloth takes that cloth's weights (the clip and its button share the welt's
skin weights at their joint centre; at their own centres they drifted apart and crossed each other). Also: a body
reshaped for one item (the heels' calf) can't be shared by another item, since items mask body parts, not each other's
meshes; that is what decides which item a piece belongs to.
Follow-up (1.0.0.22): once every piece over the lower leg was in the shoes item and the Motley ended at its own thigh
band, the reshaped calf came back (the user: "they effectively become detached items"). A reshaped region is fine as
long as one item owns everything that lies on it.
- Evidence: `tools/create_harlequin_straps.py` (HQ_Garter), `tools/skin_harlequin_motley.py` (CLIP_BELOW),
  `projects/harlequin-boots/review/audit.md` (1.0.0.20)
- Status: open

### 2026-12-07 · Modelling · A strap looped round a tilted hoop: find the bar along the strap's normal
The Harlequin thigh band (1.0.0.21) loops both ends round the garter ring. Its inner loop went through the ring's wire
(74-82 pairs) while its outer loop, built the same way, was clear. Cause: `bar_on` found where a lane meets the bar by
projecting the skin point straight onto the ring's plane. The ring sits 3.7 mm up and tilts away from the inner thigh,
so that projection put the bar mm off where the strap meets it. Going up the path's normal to the ring's plane fixed it
(now per path, `path.lifted_bars`, so the straps already passed in game kept their geometry). Also: where a hoop
crosses a strap's edge lanes at an angle (30 degrees on an 8 mm band at a 22 mm ring) its wire is wider along the lane;
0.3 mm more clearance cleared the last pairs. And a strap riding "over every strap built so far" rode over the other
leg's band, 30 mm off the skin: keep a strap's own family out of what it rides over.
- Evidence: `tools/create_harlequin_straps.py` (`bar_on`, `band_trees`, `extra_clr`, BAND_DROP)
- Status: open

### 2026-12-07 · Drafting · A Larian garment's UV islands are its pattern; flattened seams need relaxing to match
- Larian's HUM_F_CLT_Jacket_C has its UV islands cut as a tailor cuts pieces: two fronts, a back in two halves, a
  one-piece sleeve in an upper and a lower island, the collar in two halves, facings and linings apart. So an example
  garment gives its seam lines for free: weld the islands by position, cut at our own lines, take each piece off flat.
- Flattened alone, the two sides of one seam came out up to 13% apart (a sleeve's cap 30 mm short of its armhole, the
  underarm seam 32-38 mm apart): the coat's surface is not developable at the bust, the shoulder and the elbow. Pulling
  the outline's edges to their 3D lengths with springs (the inside at a quarter of the stiffness) brought the seams
  within about 2%, the bodies' cloth within +/-4%; the difference stays inside the piece, where cloth takes it up.
- Marvelous Designer's UV tracer refuses a piece with even one folded-over triangle ("Could not recognize UV
  borderline", a modal that holds the bridge until someone clicks OK). The springs folded slivers along Larian's coarse
  hems; subdividing each piece once before the unwrap and refusing any step that folds a triangle left one or two,
  from the unwrap itself. A second truing of the outline after the relax undid the seams (up to 32 mm off): don't.
- Larian's collar is a fold (stand and fall in one island, both layers), and flattens badly (area -28% to +11%, a
  ragged outline). A folded piece wants drafting, not flattening.
- Evidence: `tools/hello_owlie_md_jacket_prep.py` (`relax`, `subdivide`, the underarm `slit`),
  `tools/hello_owlie_md_jacket_strain.py`, `projects/hello-owlie-jacket-md/pattern/sheet.png`
- Status: open

### 2026-12-07 · Tooling · Marvelous Designer's pop-ups closed by a watcher, not by the user
- MD's UV tracer refuses a piece with a modal "Could not recognize UV borderline correctly" that holds the md-mcp bridge
  until someone clicks OK (twice on the Hello Owlie MD jacket, the second time on a cuff that imported cleanly alone). The
  user: "I might be away and fear you'll be stuck".
- The box is a Qt window owned by MD's main window and titled like it, so look for ownership, not a title; close it with
  WM_CLOSE; take its picture with PrintWindow (PW_RENDERFULLCONTENT), since a screen grab of a Qt window is black; call
  SetProcessDPIAware first or the picture is cropped at 125% scaling.
- Evidence: `.claude/skills/bg3-outfit-blender/scripts/md_dialog_watch.py`, `mdsew.md` (reply["dialogs"]),
  `docs/drape-tools.md`
- Status: open
- 2026-12-07 · Marvelous Designer · MD's tracer starts a new pattern line wherever a UV outline turns sharply, and MD
  2025.2 has no partial sewing (`AddSeamlinePairGroupPartial` is missing at runtime), so a seam edge must come in as one
  line on each side. Flattened pieces had zigzag outlines (edges 0.2 mm beside 21 mm, turns up to 117 deg) and traced
  as 19-76 lines; half the jacket's seams could not be sewn one to one. Fix: re-cut each flat piece (each run between
  corners resampled, Gaussian-smoothed with its ends held, a fresh constrained-Delaunay mesh inside, 3D read back from
  the old flat mesh), and notch every corner 1.5 mm so the tracer splits there. Then all 23 seams sewed at 95-100%.
  Match MD's lines to the draft by distance round the outline (`mdsew.sew_by_position(..., by="arc")`), not a 2D box
  fit: the box fit put the fronts' corners 200 mm off. A flattened sleeve's cap came out 38 mm shorter than its
  armhole: draft the sleeve (cap = armhole + ease, `draft_sleeve` in tools/hello_owlie_md_jacket_prep.py) and place it
  by a thin-plate map onto the old sleeve. Rib bands (collar, hem) drafted as rectangles on their seam line import
  every time; a flattened curved hem strip never did.
- 2026-12-07 · Drafting · A Larian lapel jacket's fronts don't make a stand-collar jacket: HUM_F_CLT_Jacket_C's front is
  cut in a deep V (collar seam 208 mm, down to the bust) and stops 43-51 mm short of the centre front, so a rib collar
  sewn to it fell open like a lapel. Build the missing cloth in 3D on the body before flattening (crew neckline from the
  shoulder's neck point, 75 mm drop; centre front at x = 0 on the bust's tape line; the hem carried across), lofted from
  the old edge; extrapolating the flat piece's 3D past its edge flew 60-110 mm off. Place the two zip edges 12 mm apart
  (placement only): placed meeting, the collar's two ends coincided and MD welded them into a ring. MD's Strengthen
  (`pattern_api.SetPatternStrengthen`) stands a one-layer rib collar the way a folded-double one does; without it the
  back slumped. Evidence: tools/hello_owlie_md_jacket_prep.py `extend_front`, drapes c-e in
  reference/game/hello-owlie/md-jacket/.
- 2026-12-07 · Marvelous Designer · `mdsew.measure_lines`' stretch column compares each piece with itself as placed, not
  with the draft: to check shrinkage, compare each draped piece's 3D area with its drafted outline's. The Hello Owlie
  jacket came out at the draft's size (+0-1%) with `mdsew.shrinkage` and 5-17% big without it. MD's progress bars are
  owned windows titled "Dialog": md_dialog_watch now leaves them alone.
- 2026-12-07 · Marvelous Designer · Rib cuffs: cut them to the wrist, not to the sleeve. Cut at 175 mm round on a
  117-140 mm wrist, the Hello Owlie cuffs stood off it and slid onto the hand. Width shrinkage to 145 mm (they are
  placed at 175: MD's tracer refuses a piece placed far bigger round than its pattern) plus Strengthen gives a cuff
  that grips at the wrist edge (118-134 mm) and opens to the sleeve's end, which blouses over it as the source's does.
  Measure a draped band by its area against the draft's, not by slicing it: oblique slices read 170 mm on a cuff whose
  area says 156 mean. Dead ends: MD elastic on the sleeve's cuff line (`SetPatternPieceElastic`, total length 145,
  strength 100) gathered nothing and let the cuff slide onto the hand; a sleeve end drafted at 165 mm made a plain
  tapered tube with no blouse. Evidence: drapes k, n, p-t in reference/game/hello-owlie/md-jacket/.
- 2026-12-07 · Drafting · A front with no bust dart can't take a high crew neck: at a 30 mm front drop the cloth above
  the bust crumpled at the neck and its flat neckline came out an S-bend that MD traced as five lines (53-58% sewn).
  42 mm hangs clean. Redraw a flattened neckline as one cubic, square to the shoulder and the centre front, at its
  length on the body (`neck_curve`), and snap a lofted strip's corners by spreading the columns between them, not by
  moving the nearest one (two columns met and folded). A band that looks twice as tall at the front is often the same
  band seen face-on down a sloping neckline: measure it before cutting it shorter.
- 2026-12-07 · Marvelous Designer · MD writes each pattern piece with either winding: in the Hello Owlie jacket's OBJ
  the fronts, collar and cuffs came opposite to the back, band and sleeves. Turning the welded sheet by its majority left
  them inside out, so the thickness went outward and the lining was painted on the outside (dark patches, a chest
  band). `mdlib.garment` now turns each piece on its own and drops faces whose corners all weld onto another face (one
  did, and Blender's validator refused the export). Check: per piece, the outer layer's mean normal against the outward
  direction (+0.8 front and back alike).
- 2026-12-07 · Marvelous Designer · The particle distance is the game mesh's triangle budget when the drape is the mesh:
  at 6 mm everywhere the jacket came to 122k triangles; `SetParticleDistanceOfPattern` per piece, 18 mm for the body and
  8 for the narrow rib pieces, gave 13k (22.7k thickened). A coarse drape needs two things after it: paint by pattern
  piece, not by place (the HO_MDPiece attribute), and anything read as an angle round a limb read on the cloth
  smoothed first (40 passes): at the texel's own place it jumps at every fold and the stripe's edge came out jagged.
- 2026-12-07 · Skinning · A jacket draped in the A-pose takes the weights of a coat made for the game, not the bare
  body's: the Hello Owlie MD jacket weighted from the live jacket's surface (Larian's coat, nearest point, evened over
  30 mm) halved its crossings with the crop top in the elf's and human's idle and walk (HUM idle 1,513 to 808, ELF 2,787
  to 1,161). The synthetic poses showed no difference (0-30 either way): only the game's loops told them apart.
- 2026-12-07 · Tooling · A test item made in another tool, run through the outfit's own stages: a copy of the workbench
  in which the new garment takes the old one's object names (the old kept hidden as live_*), and an env var
  (HO_JACKET_PROJECT) that sends the stages' maps, records and GLB to the test project. Nothing in the outfit's stages
  forks. Evidence: tools/make_hello_owlie_mdtest_workbench.py.
- 2026-12-07 · Marvelous Designer · A stand collar on a jacket worn open lies flat at the front unless its ends are drafted
  to rise: the open fronts carry the band's ends about 50 mm forward of the neck and it leans out with them. On the Hello
  Owlie MD jacket a 20 mm rise changed nothing, 20 mm plus a neoprene (scuba) fabric barely; a 40 mm rise (quadratic
  toward the ends), the top edge 0.75 of the neckline's length and the front neckline dropped 35 mm instead of 42 stood
  it round the neck (drape x; `tools/hello_owlie_md_jacket_prep.py` collar-rise, collar-top, front-drop). The user had
  seen the flat one in game as "no actual collar ... no physical collar flap": a band that lies flat reads as paint.
- 2026-12-07 · Texturing · Paint a zip from the mesh's real edge, not from the nearest point of a line guessed from the
  pattern: on the MD jacket the guessed line left the edge over the bust and the zip vanished there in game ("The zip
  disappears around the bust area and then resume"). Found as the shortest path along the boundary edges between the
  outside and the rim, from the hem band's foot to the collar's top, and measured along it in 3D
  (`tools/texture_hello_owlie.py`). Evidence: projects/hello-owlie-jacket-md/review/textured-5/collar.png.
- 2026-12-07 · Hardware · A maker's badge on a studded belt goes under the hardware: the user wanted the eyelets "punching
  through the badge" rather than the badge leaving a gap in the row (Hello Owlie 1.0.0.28).
- 2026-12-07 · Working with the user · Splitting one costume into items that work apart cost more than it gave: on
  Harlequin, moving the garter to the shoes (1.0.0.20) left the harness slack without the stockings, which needed a
  thigh band (1.0.0.21), which left the shoes' strap looped round nothing (1.0.0.22). The user: "I prefer our original
  version ... instead of having to create all this extra hardware"; 1.0.0.23 put the garter back in the Motley, as in
  the source, and accepted that the items go together. When a split needs new parts to stand alone, name that cost
  before building it. Evidence: projects/harlequin-motley/review/audit.md (1.0.0.23); `create_harlequin_straps.py
  --thigh-band=1` keeps the band.
- 2026-12-07 · Marvelous Designer · Without a bust dart, a jacket front can't take a high neckline under a stand collar
  either: on the Hello Owlie MD jacket a front drop of 20 or 28 mm folded the fronts over at the neck (drapes y, z); 35
  mm held. Bring the collar's seam up the neck with a dart or a shaped front, not with the drop alone.
- 2026-12-07 · Marvelous Designer · Look at where MD left a seam end unsewn before moving cloth near it: a collar end 3.7
  mm proud of the front was a one-vertex tab beside an unsewn 8 mm seam end; shifting the whole collar end opened that
  into a 21.5 mm slit in the edge (a painted zip lost its path there). Laying the one vertex back on the edge fixed it,
  1.5 mm off the line, as a vertex on the line makes a zero-area face that the export refuses
  (`create_hello_owlie_jacket_mdtest.py`, collar_ends).
- 2026-12-07 · Texturing · Rib on a curved band (a stand collar) painted from world space fans and crosses; paint it
  along the band instead: the angle round the neck's axis times the band's radius, the wales straight up from the seam,
  inside as well as out (rib is folded double), with a stitched seam where it is sewn on (`texture_hello_owlie.py`).
- 2026-12-07 · Review · Each fresh-eyes pass on the Hello Owlie MD jacket (four on 1.0.0.28) found the last round's
  faults fixed and a new, smaller set; after the user's four were fixed, the rest went to the user for the game
  (projects/hello-owlie-jacket-md/review/audit.md, Independent review).
- 2026-12-07 · Game data · Body Type 2 (HUM_M) is not Body Type 1's base mesh: 11,108 welded vertices and 27,934
  triangles against 9,562 and 24,100, and only 29% of HUM_F's UV positions recur, so body_map.py's vertex-for-vertex
  pairing can't carry a garment across; the same bone names, though. Elf/Drow, Half-Elf, Tiefling and Githyanki Male
  all fall back to Human Male, but the camp race maps give Githyanki Male its own vanilla visual. No HUM_M or ELF_M
  loops are extracted yet (projects/hello-owlie/review/body-type-m-plan.md §2, §3, §5).
- 2026-12-07 · Refit · A body that is not the source's base mesh (HUM_F -> HUM_M) maps by warp and settle: the
  skeleton warp with --bone-scale, then rounds of closest-point projection whose displacement is smoothed over the
  source mesh before each move (body_map.py --surface). Hold the projection to hide regions only where their borders
  agree: held to its own region, HUM_F's neckline band squeezed to 0.08 and the waist sheared under the waistband;
  joined (torso, neckline, legs), median 0.59 mm off the target, 3 turned triangles above the soles. The output feeds
  refit_to_body.py unchanged (projects/hello-owlie/review/body-type-m-plan.md §9).
- 2026-12-07 · Game data · Masculine loops bend the knee further: HUM_M run up to 120 deg, ELF_M sprint 128 (HUM_F run
  95-101, sprint 117). HUM_M is moved by HUM_M_Rig and ELF_M_Rig, as HUM_F by its pair (anim_poses.MOTION_SETS).
- 2026-12-07 · Refit · A stiff boot on a larger foot moves as one larger size: the foot's straight-line fit across
  (x, y) all the way up (--foot-blend above the boot), heights handing over from the foot's growth to the leg's own
  smoothed map (--foot-shaft=0.10,0.17 --shaft-heights=leg:0.05). Every piece is then a function of one transform, so
  nothing crosses (Hello Owlie boots on HUM_M: 0 pairs). Carrying fur and cord on the upper instead crossed (464 pairs),
  and letting the shaft out round the leg crossed the fur roll (65-86). Where the shin is the same length the shaft
  keeps its height on the leg (projects/hello-owlie-boots/review/audit.md, Body Type 2).
- 2026-12-07 · Tooling · refit_to_body.sole_rim read a slab sole with few rings as 33.2 and -6.8 mm in turn (slices
  holding only the underside), bending the upper 5 mm a slice; such dips now take their neighbours' height (RIM_DIP).
- 2026-12-07 · Refit · An elastic band carried onto a thicker limb grows in length, and its looped ends spread off
  the rigid ring they are sewn round (Hello Owlie's thigh band on HUM_M: 22 mm wider, ends 3 mm apart, 206 faces
  through the O-ring). Move the ring end as a hinge from its source places: ring, strap's turn and charm as one solid
  (Kabsch on the cloth round the ring), each loop and its rivet turned about its own wire's axis to meet the carried
  band, then blended back; keepers on the strap take the strap's best-fit motion; the whole end lifted along the ring's
  normal until nothing crosses the body (2 mm, the keeper's back wire). A rigid end with no hinge sank the band's
  corners 1 mm into the rounder thigh. Find the ring as its own island: region 42 also holds the rivets, and its PCA
  axes came out sideways (tools/fit_hello_owlie_garter_ends.py).
- 2026-12-07 · Refit · Hardware threaded on a strap (rings, hearts) rides the strap (--carriers=metal:strap with
  --rigid), not the body field: on the body field the hanger end's metal crossed the strap in 320 faces, carried 0.
- 2026-12-07 · Refit · A sewn-on patch over a bust held rigid cuts a flatter chest (385 faces); carried as cloth it
  grows with the knit (66.5 x 91 -> 72.9 x 104.5 mm). Carry it, scale it back in the chest's plane about its centre, then
  move it along the chest's normal by the knit's height change under it (a ray onto the outer layer). Putting each
  vertex back at its own nearest-point gap crossed the knit (332 faces): the nearest point jumps between the knit's two
  layers (tools/fit_hello_owlie_top_m.py).
- 2026-12-07 · Refit · A hem carried from a bust to a flat chest keeps the bust's lower curve (16 mm higher at the
  front). Level it by the hem's foot (each 5 degree column's lowest point), the shift smoothed round the body over 30
  degrees and faded out above the band; read from each column's median height the shift jumped 5 mm between neighbours
  and the fold went ragged. Correct the gap afterwards as a smoothed field, never point by point (neighbours under the
  ribs share a nearest point). The navel is the front centre profile's one local minimum (HUM_F 1.176 m, HUM_M 1.219).
- 2026-12-07 · Tooling · refit_to_body.face_regions read only DOR_Region, so --layers on another outfit (HO_Region) took
  the whole piece and failed; it now reads the face attribute named *_Region. skin_hello_owlie wrote stage4-weights.json
  for any body, so the HUM_M boots run overwrote Body Type 1's report; another body now writes stage4-weights-<body>.json.
- 2026-12-07 · Fit · Tight shorts followed the body's front notch at the crotch (a V up the centre, 10-35 mm deep)
  and the seat's foot dipped into the cleft. Read horizontal sections, not front-to-back ones (the gusset itself was
  right there). The fix spans each row to its convex hull across the centre line, front and back panels as height
  fields y = f(x, z), in passes, never past the hull. Leave the fork rows alone: where a ray down the centre line misses
  the body (it passes between the thighs) the front really turns into the gap; spanning those pulled the walls into a
  cupped dimple. A slice-by-slice 3D hull push left bumps; a one-sided Laplacian fill barely moved (2 mm). Hold the hems
  still (mesh rings from the boundary) or the fringe sewn on them comes through (tools/fit_hello_owlie_crotch.py).
- 2026-12-07 · Fit · Body Type 2 in tight shorts needs a modelled pouch: the base body has none (genitals are a separate
  mesh). Larian's HUM_M underwear stands only 5-10 mm proud of where the shorts lay; laid under the denim it read as a
  swollen lower belly, and following its facets made lumps. A smooth mound of its own reads right: 84 mm wide, 67 tall,
  16 mm proud at its fullest, its lower half rounding under, the gusset's floor held still [mine, the user's look pending].
- 2026-12-08 · Refit · An MD garment moves to another body by grading its pattern, not by refitting its mesh. Carry
  each placed piece through the body map; its grade is the area-weighted stretch of that carry along the pattern's
  width and length (the triangle Jacobian against the pattern's u, v); MD simulates the piece at that size (shrinkage x
  grade) and drapes it again on the new avatar. Rib pieces keep their depth, only their round grows. Hello Owlie's jacket
  on Body Type 2: back 1.28 x 1.18, fronts 1.12 x 1.09, ribs 1.16-1.20 round; it read as the same jacket at once
  (tools/hello_owlie_md_jacket_prep_m.py, projects/hello-owlie-jacket/review/audit.md "Body Type 2").
- 2026-12-08 · UVs · The graded drape keeps the original's maps when its UVs come through the pattern: each face's place
  on its own MD piece (MD's per-vertex pattern coordinates), scaled back to the original piece's size by a similarity,
  takes the UV of the original face at that place. Self-sewn seams (a sleeve's underarm) need the face centre as a ref
  or the nearest pattern point jumps sides (401 flipped triangles); rims take an affine along the edge; knife the new mesh
  along the original's texture slits or faces span two islands (white flecks). A patch painted over a silhouette must
  grow with the grade (113 -> 142.5 mm) or the silhouette shows round it (tools/hello_owlie_jacket_uv_transfer.py).
- 2026-12-08 · Weights · Carried weights fail where the new body differs most. Hello Owlie's jacket on Body Type 2,
  the live coat's weights carried by the body map: the cuffs crossed the wrist in every loop frame (fix: the cuffs take
  the bare body's), and fronts lying 4-10 mm over the crop top on a flat chest crossed it (fix: within 10-25 mm of the
  top, blend to the top's own weights). Jacket x top pairs 1,400-4,100 -> 11-660, body crossings 550-1,360 -> 94-813.
  A thigh share in the hem to follow the elf's sprint knee made every loop worse (skin_hello_owlie --jk-cuff, --jk-under,
  --jk-skin, --jk-thigh notes).
- 2026-12-08 · Fit · A drape on a muscled body sinks into hollows that run up and down it: the V between the trapezius
  ridges below the collar, the hollow before the armpit. A push to the horizontal convex hull (the tape-measure check)
  barely touched them (12.2 -> 2.6 mm hull depth, no change in the renders). An outward-only membrane does it: each
  vertex moves toward its neighbours' mean only where that is outward, 40 rounds, open edges and seams held, on the
  body pieces above the bust (create_hello_owlie_jacket_mdtest.py --span; review-D2 vs review-D3 close-collar-back).
- 2026-12-08 · Export · UVs carried onto a re-draped mesh pass the transfer's own checks and still fail the export's:
  folds at self-sewn seams and rims (corners already agree with their neighbours, so snapping does nothing; moving each
  corner to its island neighbours' mean opened 12 of 31), near-flat triangles whose sign the export reads (area 1e-11),
  n-gons concave in UV that the exporter's own split folds, and quads the knife left with three corners in a line (a
  zero-area triangle). Give the stubborn ones a 1-texel triangle of their own, split slivers on their other diagonal,
  drop loose vertices (tools/hello_owlie_jacket_uv_transfer.py, uv_unfold). The rest-crossing count the export expects
  is per body: the same by-design joints counted 320 pairs on HUM_F, 232 on HUM_M (export_hello_owlie.py TOP_J).
- 2026-12-08 · Fit · A jacket with long sleeves masks `Shoulders` (30) as well as `upperarm` and `lowerarm`, as Larian's
  clothing does. Hello Owlie's jacket left it drawn and Body Type 2's shoulder skin (half on the shoulder twist bone)
  came through behind each armpit in every loop (the user in game, 1.0.0.31). Weight blends round the armpit only made
  it worse (skin pixels 2,598 -> 15,234 and 25,612); the mask took it to 162, all neck and open front, both bodies, with
  no holes. Check first that the region lies wholly under the garment (ray along each vertex normal). And a pose
  checker's mask must be the game's: a box round the arms also hid region 30 and showed the fault as nothing
  (check_hello_owlie_poses.py now masks by region code; a cut-open body's inside test misreads points on the cut).
  Evidence: projects/hello-owlie-jacket/review/audit.md, "1.0.0.32".
- 2026-12-08 · Release · In-game photos on Body Type 2: Echo Astarion (hireling, uuid in tools/ingame_photo/spots.json)
  on the camp spot, Karlach's orbit (2.7 / 1.05 / 0.95): at 2.4 m his hair touched the top of the crop band. Two run
  notes: the temporary facing item goes at spot - 4 * (sin yaw, 0, cos yaw), since + turned him to yaw -110.8; and the
  controller can be sent by copying controller.lua into the SE IO folder (bg3photo/) and running
  `load(Ext.IO.LoadFile("bg3photo/controller.lua"))()`, with `hotbar().DataContext` swapped for the HudIndicator
  widget when the controller layout is on. Evidence: projects/hello-owlie/publishing/ingame-2026-12-08/.

### 2026-12-08 · Cloth · A held band that rides the seat is what keeps the seat out of it (Kunoichi skirt)

The Kunoichi skirt's back read in game as "pinned to the character's butt about half way down": the proxy's held and
graded band ended halfway down the seat, on weights 73% the hip twist bones. Anchoring that band to the pelvis, so it
hangs from the waist, multiplied the body crossings in every loop (run 0 -> 199 pairs), as a pelvis-only hold did on
1.0.0.13. So the anchor can't move; only where the band ends can. Put the end of the grade above the seat's fullest
point or below its fold, never across the middle of the buttock, and measure a variant offline before building it:
`tools/check_kunoichi_seat.py` counts the held and graded faces against the body in every loop.
- Evidence: `docs/validation.md`, "Kunoichi 1.0.0.34"
- Status: open (fold into cloth.md §4, the grade: where it ends on the body; in-game pick pending)

### 2026-12-08 · Cloth · A free back that lies inside the body's colliders gets pushed out into pouches below the held edge (Kunoichi skirt)

In game the Kunoichi half-skirt's back "seems to cup her buttocks" with a line at the bottom of each (the user's
screenshot, 1.0.0.34). Shortening the held band (C1-C3) made it worse, and the user kept the 12 cm grade as "the most
realistic". The cause, measured at rest: the whole back lies 14-16 mm inside HUM_F's own cloth colliders over the seat
and 20-31 mm inside them below it (the colliders' back stands at y -14.4 to -14.6 cm from z 1.04 down to .76; the cloth
at -13.3 on the seat, -11.6 at the hem). Held cloth isn't simulated, so it stays in; free cloth is pushed out onto the
leg capsules. The step at the held edge and the two capsules under it read as cupping. More free cloth, more pouch. The
fix to try is the drawn shape, not the paint: from the seat's fullest point down, the back on the colliders' surface (a
plumb line, only about 12 mm further out than a real skirt's), so the game has nothing to push. Section drawing:
`projects/kunoichi/review/seat-colliders-section.png`. §3 of cloth.md says end the held part where the shape clears the
colliders; a close back half-skirt never clears them, so its shape has to be moved to them.
- Evidence: `docs/validation.md`, "Kunoichi 1.0.0.34"; the section drawing
- Status: open (fold into cloth.md §3 and §7); the reshaped back (test D) passed in game 2026-12-08, human, elf and
  tiefling, and ships from 1.0.0.36

### 2026-12-08 · Cloth · Moving a hanging panel onto the colliders: where the push starts, where it stops (Kunoichi skirt, test D)

To draw the Kunoichi half-skirt's back where the game's colliders would put it (`tools/kunoichi_skirt_back_d.py`), each
inner-face vertex inside the colliders is pushed out horizontally to 3 mm outside them, smoothed, and faded in. Three
things the first tries taught:
- Start the fade where the panel leaves its support, not at the seat. The colliders stood 13-17 mm out from her seat
  even at its fullest point, so a push faded in only from the fullest point down made the cloth step outward under the
  seat: a shelf, a light band across the clay's back. Faded in from the channel seam to the fullest point, the back runs
  out from the waistband like an A-line and hangs straight; its cost is 23 mm off the skin at the seat (4 before).
- Keep it where the problem is. Pushed out at the sides too, the half-skirt's ends met her swinging hand in the elf walk
  (14 -> 104 pairs, every body face the hand's); faded out by angle round the body (full within 50 degrees of the
  centre back, none past 75), every loop matched the shape the game had already passed.
- Leave what lies on the cloth alone. The fan's foot and its cord's tails rest on the panel's top: pushed under them the
  cloth went through them (773, then 71 pairs). The cloth within 6 mm of them stays and the push fades in over 20 mm.
- Evidence: `docs/validation.md`, "Kunoichi 1.0.0.35"; `projects/kunoichi-clothes-d/review/audit.md`
- Status: open (fold into cloth.md §3 with the entry above); D passed in game 2026-12-08 ("yes D is better")
