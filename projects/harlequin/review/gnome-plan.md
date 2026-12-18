# Harlequin for gnome women: stage 1 plan

2026-12-17. The user, on the outline: "Your defaults are good, go ahead with the gnome plan." Each stage below ends
with renders beside Body Type 1 and the numbers, and waits for the user's go-ahead.

**Have we made this before?** Yes. Derethee's gnome fit (`projects/dorothy/review/gnome-plan.md`) passed in game on
2026-11-22 (1.1.0.6). It is the model for this plan. The method is in the outfit skill's `references/other-bodies.md`,
and the gnome's measured facts are in `docs/outfit-art-workflow.md` §1, "Gnome and halfling females". The body map
`reference/game/bodies/map_HUM_F_GNO_F.npz` (`--bone-scale`, 93.0% anchored, 24 triangles turned: fingers, toes and
6 crotch slivers) is already built.

Labels on numbers: **[measured]** read from the repo or the local extracts; **[agreed]** the user's decision;
**[Derethee]** carried over from the Derethee gnome fit; **[mine]** my proposal or estimate until the user confirms it.

## 1. Goal

All five Harlequin items get a second fitted body, the gnome female (`GNO_F`):

| Item | Slot | Body Type 1 mesh [measured] |
| --- | --- | --- |
| Harlequin Motley (bodysuit, straps, garters, garter rings) | camp clothes (`ARM_Camp_Body`) | `HUM_F.glb`, plus `TIF_F.glb` for tieflings |
| Harlequin Heels and Stockings | camp shoes (`ARM_Camp_Shoes`) | `HUM_F.glb` |
| Harlequin Glove | Underwear (`ARM_Underwear`) | `HUM_F.glb` |
| Harlequin Choker | Underwear | `HUM_F.glb` |
| Harlequin Choker and Glove | Underwear | `HUM_F.glb` |

**What stays the same [agreed]:** Body Type 1 exactly as it shipped in 1.0.0.60. The module, the Toolkit identity
(cb4dfc5e), the item UUIDs, templates, localisation handles and the pouch also stay. So do the design, the piece
counts, the materials, dyes, masks and textures (one texture set for both bodies, as with Derethee and Larian's own
gnome camp clothes).

## 2. Who the gnome mesh reaches

- The camp body and camp shoes race maps give Gnome Female her own vanilla visual, with no fallback [Derethee,
  measured on `RootTemplates.lsx`]. A `GNO_F` entry replaces it for forest, deep and rock gnome women alike.
- **The Underwear parent (`d40b567d…`) has not been checked for her.** Stage A reads its race map. If it has no gnome
  entry, the glove and choker items show nothing on her today, and the fit adds one.
- No companion is a gnome woman, so testing needs a player character (§7).

## 3. Where Harlequin's landmarks land on her

These are estimates [mine], made by each landmark's share of its bone on Body Type 1 (hip joint 1.015 → 0.576 m,
knee 0.563 → 0.307, ankle 0.073 → 0.071; shin −52%, thigh −40%, torso −15% [Derethee]). Stage A replaces them with
the map's numbers.

| Landmark | Body Type 1 [measured] | On her [mine] |
| --- | --- | --- |
| Stocking top (band 0.807–0.849) | 0.849 m, 63% up the thigh | about 0.48 m |
| Garter ring (moved out of the hip crease, 2026-12-01) | 0.945 m, 85% up the thigh | about 0.53 m |
| Drop strap's connector | 0.895 m | about 0.50 m |
| Boot collar | about 0.255 m, 37% up the shin | about 0.16 m |
| Heel / platform | 100 mm / 28 mm | about 60 / 17 mm at Larian's ×0.6 (§5, B) |
| Glove top | 47% down the upper arm | the same share of her shorter arm |
| Choker band | middle at z 1.575, on the head's neck | on her heads' necks (§5, D) |

## 4. Method, piece by piece

| Piece | Rule |
| --- | --- |
| Bodysuit shell, edge piping, straps | Carried through the map (`tools/refit_to_body.py`), the gaps put back. The painted lines, diamonds and image-model creases are in the texture and come along unchanged. |
| Garter rings, sliders, buckles, connectors, pendant | Rigid, shape kept. **One scale per piece, from how much her body shrinks around it** [agreed: Derethee's rule, the user's default]. Reseated with `tools/seat_rigid_parts.py`. |
| Stockings | Carried with the thick calf (K 0.55) following her shorter shin. The shin and knee are masked under them, as on Body Type 1. |
| Heels | Larian's gnome heights, ×0.6 soles included (`--foot-height=0.6`), then the upper pushed off her foot, which is as tall as Body Type 1's [Derethee]. A taller heel is shown beside it at stage B for the user to pick [agreed: the default]. |
| Glove | Carried. Its hems are flat cuts (1.0.0.16): after the carry, each opening is measured against its plane and re-cut there if it strays. It is never nudged to the hand. |
| Choker | **Made again at her size, not carried.** The neck belongs to the head mesh. On Body Type 1 the band was fitted to the largest of 31 heads' necks (`tools/measure_sock_hop_neck.py` → `create_harlequin_choker.py`). On her it is the same object (a level band of one width with its ring and pendant) fitted to the largest of the gnome women's heads. |
| Weights | From her own body, as Derethee's gnome fit did. Pose checks run her own loops, idle, walk, run and sprint (her run bends the knee about 140°, Body Type 1's 101° [Derethee]). |

Nothing on Harlequin is simulated cloth, so Derethee's cloth stage (E) has no counterpart here.

## 5. Stages

- **A. Set up and measure.** Build her workbench (`reference/game/workbench/harlequin-gno.blend`) from Body Type 1's,
  with her body and skeleton, and recheck the map against its gate (90% anchored, 99% of faces within about 1.5 mm
  [Derethee]). Extract and measure the gnome female heads' necks. Read the Underwear parent's race map, her hide
  regions against the masks in §1, and her loops. Then the landmark table (§3) with measured numbers.
- **B. Heels and Stockings.** ×0.6 with the push, beside a taller heel, then weights and her loops.
- **C. Motley.** Carried, rigid parts scaled and reseated. The garter ring is checked in her hip crease and the crotch
  neck at her crotch (the map's 6 crotch slivers sit there).
- **D. Glove and Choker.** The glove carried and its openings checked as planes. The choker made at her neck. The
  Choker and Glove item is the two together, as on Body Type 1.
- **E. Weights and poses** for the Motley, glove and choker, with her loops.
- **F. Review, export, build.** A gnome garment review per item (`python outfit.py audit <item> --body GNO_F`) and
  the fresh-eyes reviewer on each. Then `GNO_F.glb` in each item, `GNO_F` in `bodies`, the version above 1.0.0.60,
  build, install, Toolkit sync.
- **G. In game** on a gnome woman (§7), then a Body Type 1 character to show nothing changed. Then the user's
  Publish Local and my package audit.
- **H. Text and release.** Tooltips and Mod Manager summary say "and female gnomes". The listing gets the Gnome tag.
  The live update, the Outfit Pack rebuild and the Patreon and Ko-fi posts follow, each on the user's word.

## 6. Risks

- **The heels.** A stiletto on a platform at 0.6 of its height may read as a kitten heel. That is why stage B shows
  two heights.
- **The thick calf on half a shin.** The shaping that passed on Body Type 1 may bulge on a shin half as long. If it
  does, the calf shape can be eased (K below 0.55), which is a choice for the user.
- **The hip and crotch.** The garter ring had to move out of Body Type 1's hip crease. Her hip is lower and her run
  deeper, so she may need her own ring height. The bodysuit's crotch neck sits where the map is weakest.
- **The fingers.** The glove's finger openings sit where the map turned triangles.
- **The choker.** The gnome heads have not been measured yet. A neck that varies widely between heads makes a looser
  band.

## 7. Decisions

From the user's "your defaults are good" (2026-12-17):
1. **Hardware size:** one scale per piece, by how much her body shrinks around it [agreed].
2. **Heel height:** Larian's ×0.6, with a taller version shown beside it at stage B [agreed].
3. **Test character:** asked at stage G, as with Derethee [agreed].
4. **Release:** the outline gave no default. Mine: the gnome fit ships on its own as a content update (1.1), unless
   the user wants to hold it for more bodies. Ask again at stage H [mine].

## 8. Stage A results: setup and measurements (2026-12-17)

The user: "go ahead with stage A".

**The starting meshes.** `reference/game/workbench/harlequin.blend` matches the shipped 1.0.0.60 GLBs vertex for vertex
(Motley, Heels and Stockings, Glove and Choker: 0.000 mm) [measured]. The gnome fit carries these pieces:

| Item | Pieces (triangles) [measured] |
| --- | --- |
| Motley, 44,162 | HQ_Motley 14,034, HQ_Piping 5,556, HQ_Straps 16,880, HQ_Hardware 1,344, HQ_Garter 6,348 |
| Heels and Stockings, 67,366 | HQ_BootUpper 25,598, HQ_BootSole 15,952, HQ_BootStrap 7,000, HQ_BootBuckle 480, HQ_BootZip 96, HQ_Stocking 18,240 (HQ_Leg_Form is a form only, not exported) |
| Glove, 7,978 | HQ_Glove |
| Choker, 3,936 | HQ_Choker (the Choker and Glove item is the two together) |

**The map.** `map_HUM_F_GNO_F.npz` from Derethee's stage A is reused: 93.0% anchored, 24 turned (fingers, toes,
6 crotch slivers), 99.76% of faces within 1.3 mm [Derethee]. Nothing new was needed.

**Who sees what today.** The Underwear parent (`Underwear_Humans_A`) gives Gnome Female (`c491d027…`) her own vanilla
underwear visual, with no fallback [measured: `bg3outfits.reference.race_map`]. So today a gnome wearing the Glove or
Choker sees plain vanilla underwear, and a gnome wearing the Motley or Heels sees vanilla camp clothes [Derethee]. The
fit replaces each of these with ours. Nobody else changes.

**Her loops.** idle, walk, run and sprint (`GNO_F_Rig_DFLT_*`) are extracted and `anim_poses.loop_files("GNO_F")`
finds all four [measured]. Gnomes wear only their own set.

**Landmarks through the map** [measured: each point carried by the map's 12 nearest anchored body points; shrink is
the size of that neighbourhood on her against Body Type 1; sheet `review/gnome/stageA-landmarks.png`, red on her]:

| Landmark | Body Type 1 | On her | Local shrink |
| --- | --- | --- | --- |
| Stocking top | 0.846–0.849 m | 0.476–0.497 m | 0.74 |
| Garter ring (24 mm) | 0.945 m, 70 mm under the hip joint | 0.552 m, **24 mm under her hip joint (0.576)** | 0.79 |
| Bust strap ring (15 mm) | 1.487 m | 0.983 m | 0.97 |
| Boot collar | 0.255–0.259 m | 0.146–0.152 m (×0.6 gives 0.153) | 0.60 |
| Glove top | 1.425 m | 0.950–0.956 m | 0.99 |

- The garter ring comes out much nearer her hip crease than on Body Type 1: 9% of the thigh below the hip joint
  against 15%. On Body Type 1 the ring was moved out of the crease because rigid hardware sank 17–20 mm in sit and
  crouch. Stage C tests her sit, crouch and run before anything is decided; if it sinks, the ring moves down the
  thigh by its own height number, as on Body Type 1.
- The torso hardware shrinks very little (0.97), the thigh hardware about 0.8. With one scale per piece, the garter
  ring and the bust rings are separate pieces only if they are split: today both are in HQ_Hardware, so one median
  scale would serve both. Stage C reports both and asks if they differ by more than about 10% [mine].

**Her neck, for the choker** [measured: `tools/measure_sock_hop_neck.py`, now with `--body`, `--heads`, `--out`,
`--report`; the six player heads GNO_F_A–F (`temp/harlequin-gno/extract_gno_heads.py`; Head_B_111 would not convert
and Head_E_Damaged is left out, both NPC variants); report `review/gnome/stageA-neck.json`]:

| | Body Type 1 (31 heads) | Gnome (6 heads) |
| --- | --- | --- |
| Body's top edge at the neck, front / side / back | 1.518 / 1.557 / 1.553 m | 1.011 / 1.042 / 1.073 m |
| Where the chin starts (front profile steps out) | 1.599–1.608 m | 1.088–1.092 m |
| Choker band | 1.568–1.582 m (14 mm), 11 mm over the side edge, 17–26 mm under the chin | window 1.053–1.071 m by the same two margins |
| Neck round the largest head, at the band's middle | 325 mm (width 109, depth 97) | 377 mm at 1.060, 365 at 1.066 (width 108–113, depth 118–119) |
| Spread between heads | up to 5.5 mm in radius | up to 7.3 mm |

- **Her neck is thicker than Body Type 1's, not thinner:** about 1.12–1.16 times round, and 20% deeper front to back.
  So the choker on her is a longer band, not a smaller one. The band's width (14 mm) and the ring and pendant
  keep their size [mine: the local scale round her neck is above 1, and shrinking them would not follow the rule].
- **Proposed:** band 14 mm, its middle at about 1.062 m, fitted round the largest of the six heads at the same gap
  as Body Type 1 [mine]. The pendant's drop onto her chest is checked at stage D.

**Hide regions.** The boots mask `feet`, `shins` and `knees`; her `knees` region ends 23 mm below her knee joint
[Derethee], far under the stocking top (0.48 m), so no bare band shows. The Motley's underwear masks need no change.

Next: stage B, the Heels and Stockings at ×0.6 beside a taller heel, on the user's go-ahead.

## 9. Stage B: the Heels and Stockings carried (2026-12-17)

The user: "go ahead with stage B". Carried with `tools/refit_to_body.py` as Derethee's boots were: Larian's heights
(`--foot-height`), the foot blend into her leg's field, the upper pushed off her foot and stocking (`--foot-clear`),
one scale per piece (`--rigid-scale=piece`). Two Harlequin-only steps, both outside the tools
(`temp/harlequin-gno/prep_boots_refit.py`, `post_boots_refit.py`): the stocking is carried first, from its own
collection, so the push can read it (it takes the same foot transform, with the boot's sole as its rim), and the leg
form is dropped. Workbenches: `harlequin-gno.blend` (×0.6), `harlequin-gno-heel068.blend` (×0.68). Reports:
`review/gnome/stageB-refit-0.6.json`, `-0.68.json`. Sheet: `review/gnome/stageB-heights.png`.

**Command (×0.6):** `--collections=HQ_StockingItem,HQ_BootsItem --rigid=HQ_BootBuckle,HQ_BootZip
--spatial=HQ_StockingItem:0.008 --body-clear=HQ_StockingItem
--carriers=HQ_BootStrap:HQ_BootUpper,HQ_BootBuckle:HQ_BootStrap,HQ_BootZip:HQ_BootUpper
--foot=HQ_StockingItem:HQ_BootSole,HQ_BootsItem:HQ_BootSole --foot-blend=0.16,0.26 --foot-height=0.6
--foot-clear=HQ_BootsItem:HQ_Stocking --rigid-scale=piece`. ×0.68 is the same with `--foot-blend=0.16,0.30`.

**The heights tried** [measured, `temp/harlequin-gno/measure_boots.py`]:

| | Body Type 1 | Gnome ×0.6 | Gnome ×0.68 | Gnome ×0.75 |
| --- | --- | --- | --- | --- |
| Heel seat (heel + platform) | 103 mm | 62 mm | 70 mm | not kept |
| Platform at the toe | 38 mm | 23 mm | 26 mm | |
| Boot collar | 0.259 m | 0.148 m | 0.154 m | |
| Sole length | 267 mm | 227 mm | 227 mm | |
| Crossings between pieces, rest | 0 | 0 | 0 | strap ×1,508 (own), upper ×strap 347 |
| Stocking or boot inside her visible skin (above the knees region) | 0 | 0 | 0 | |
| Stocking off the calf, median / most | 3.2 / 7.8 mm | 3.4 / 7.9 mm | 3.3 / 8.8 mm | |
| Ankle strap height / buckle | 15.1 mm / 19×18 mm | 8.4 mm / 12×13 mm | 6.8 mm / 12×12 mm | |

- **×0.75 does not fit her leg.** Below the blend the boot takes the foot's heights (×0.75), above it her leg's field,
  which shortens her shin to about 0.6. They part by 35–46 mm, the upper turns over (124 edges) and the strap crosses
  itself. A taller heel than about ×0.68 would need the boot's foot redrawn steeper (a new last), not a number.
- **×0.68** needs the blend widened to 0.16–0.30 m (at 0.26 the strap crossed itself in 85 pairs); then it is clean.
- **The thick calf** carries well: the stocking stands off her calf as it does off Body Type 1's (3–9 mm), so the
  risk in §6 did not show at rest.
- **The ankle strap and buckle shrink with the boot** (×0.56 and ×0.68), as Larian's gnome boot details do. Keeping
  the strap's width (`--ribbons`) gives the same ×0.62: the surface itself shrinks that much there.

**Next, on the user's pick of height:** weights on her body (`tools/skin_harlequin_boots.py` gains a `GNO_F` branch:
the rigid boot as on Body Type 1, the stocking's weights read off her body with Body Type 1's thick-calf form carried
to her), then the pose checks with her own loops (`tools/check_harlequin_boots_poses.py`).

### Stage B results: ×0.6 chosen, weights and poses (2026-12-17)

The user: "go with x0.6 and do the weights". `harlequin-gno.blend` is the gnome workbench (unweighted copy:
`harlequin-gno-pre-skin.blend`); `harlequin-gno-heel068.blend` is kept only for reference.

**Weights** (`tools/skin_harlequin_boots.py -- --body=GNO_F --save`): Body Type 1's rules on her body.
- The boot, sole, strap, buckle and zip: rigid, Knee 0.8 + Ankle 0.2, as on Body Type 1.
- The stocking: rigid with the boot below Z0, her body's own weights from Z1. Z0, Z1 and the sources' top are Body
  Type 1's 0.25, 0.40 and 0.97 m carried to her by the map: 0.141, 0.207 and 0.568 m [derived].
- Her thick-calf form, which the stocking's weights are read from, is her body moved by Body Type 1's reshape at the
  same place (the map pairs each of her vertices with Body Type 1's). `create_harlequin_boots.py` now also writes the
  body that the reshape applies to (`build-harlequin/boots-form-body.npy`; written once by hand from the workbench
  today, identical).
- At the boot's rim (0.148 m) the stocking's weights equal the boot's (difference 0.0000).

**Poses** (`tools/check_harlequin_boots_poses.py -- body=GNO_F`, now with `body=`; her idle, walk, run and sprint at
0.1 s, plus the synthetic poses; `review/gnome/stageB-boot-poses.json`). Body Type 1's same check, run today as the
baseline (it passed in game):

| New crossings | Body Type 1 | Gnome |
| --- | --- | --- |
| Boot, sole, strap, buckle, zip: with each other, the stocking or the visible body | 0 | 0 |
| Stocking with itself, walk / run / sprint: frames, most pairs | 13 / 13 / 13 frames; 130 / 229 / 398 | 8 / 12 / 10; 92 / 388 / 293 |
| Stocking into the visible body, walk / run / sprint | 13 / 13 / 13 frames; 316 / 569 / 721 | 12 / 13 / 10; 278 / 707 / 585 |
| Sit / crouch / kneel, stocking with itself | 242 / 445 / 313 | 239 / 462 / 316 |
| Sole under the floor in standing frames, run | to 43 mm | to 50 mm |

- All of the stocking's crossings are at the back of the knee (her z 0.24–0.34, Body Type 1's 0.46–0.54), where the
  thigh and calf press together as the knee bends: the body's own crease. Hers are the same kind and size as Body
  Type 1's: more in her run, fewer in her sprint.
- The sole dips under the floor in standing frames as on Body Type 1 (the heel posture under a flat-footed walk); the
  vanilla foot itself goes to 22 mm under.
- Renders of her deepest frames: `review/gnome/stageB-boot-poses.png` (run 0.0 and 0.3 s, sprint 0.1 and 0.5 s,
  walk 0.4 s; the boots' masked regions removed). Nothing shows through.

Not done here: the garment review and the fresh-eyes reviewer (stage F, per item); export.

## 10. Stage C: the Motley carried (2026-12-17)

The user: "go ahead with stage C", then "try untangle first, then remake the garter if needed". The whole gnome
workbench is now made by one tool, `python tools/refit_harlequin.py GNO_F` (prep, refit, ring ride, stocking back,
boot weights); report `review/gnome/stageC-refit.json`. The stage B boots come out as before (same command and
weights). Sheets: `review/gnome/stageC-motley-worn.png`, `stageC-motley-alone.png`.

- **Sizes on her:** strap widths ×0.936, rings ×0.929, garter strap ×0.909, its slide and clip ×0.891.
- **Rings and straps** crossed where each strap loops round its ring (200 pairs with the rings, 64 of the straps'
  own). Seating and lifting the rings made it worse (358). Fixed by the strap riding its ring
  (`tools/seat_hardware_clusters.py`, new `--keep`, `--ride`, `--scale`, parts by region): 0.
- **The garter's strap**, doubled back through its slide, crossed itself (32 pairs). Riding it on the slide made it
  worse (72, 132); `--untangle=HQ_Garter` in the refit cleared it (32, 9, 0). The ring ride then crossed it again
  (14) where its 30 mm fade reached the slide; the garter's fade is 15 mm: 0.
- **The bodysuit's belly rippled** in bands (her body there is smooth; the gap varied, not the normals). Field
  smoothing 8 mm → 16 mm: the ripples mostly gone. 30 mm was smoother still but loosened the suit (median gap 5.2 mm
  against Body Type 1's 3.3) and put the garter into the stocking (144 pairs). At 16 mm: median gap 4.3 mm, 95%
  7.5 [measured].
- **Crossings at rest, all pieces of both items:** only the piping's own end overlaps, 102 (Body Type 1's shipped
  mesh: 121). Nothing crosses her visible body.
- The crotch gusset's notch shows more between her thighs than on Body Type 1; the same shape, no fault.
- **Not yet:** the garter ring sits 24 mm under her hip joint (Body Type 1: 70): her poses decide it (stage E). The
  garment review and fresh-eyes reviewer come at stage F.

## 11. Stage D: the Glove and the Choker (2026-12-17)

The user: "go ahead with stage D". Both are now steps of `python tools/refit_harlequin.py GNO_F`, which rebuilt the
workbench end to end (stages B–D, same results). Sheet: `review/gnome/stageD-glove-choker.png`.

**Glove** (carried, field 8 mm): nothing inside her arm, no crossings. Its openings against their planes [measured]:

| Opening | Body Type 1 | Gnome, carried | Gnome, re-cut |
| --- | --- | --- | --- |
| Top (upper arm), round | 253 mm, 0.27 mm off its plane | 267 mm, 2.25 | 0.38 |
| Knuckles | 181 mm, 0.60 | 222 mm, 2.59 | 0.52 |
| Thumb | 59 mm, 0.29 | 78 mm, 0.33 | kept |

- Re-cut by the new `tools/recut_openings_to_plane.py`: each straying opening's deviation from its own best-fit plane is
  taken off along the plane's normal, fading over 6–25 mm into the cloth (the opening put back on its plane, never
  moved toward the body). The move slid the knuckle hem onto the skin (24 vertices, 0.24 mm in), so `--floor=0.00025`
  keeps the hem its design 0.25 mm off (HEM_SKIN): 83 vertices out by 0.49 mm at most. Gap to her arm: least 0.25 mm,
  median 1.40 (Body Type 1: 0.23, 1.10).
- Not made again from her arm (`create_harlequin_glove.py` would run on her body): its new UVs would not take the
  glove's painted maps.

**Choker** (made again: `tools/create_harlequin_choker.py --body=GNO_F --neck=build-harlequin-gno/neck.npz
--band-z=1.062`, the script's new options; report `review/gnome/stageD-choker.json`):

| | Body Type 1 | Gnome |
| --- | --- | --- |
| Band | 1.565–1.583 m (18 mm) | 1.053–1.071 m (18 mm) |
| Length round | 364 mm | 421 mm |
| Least gap off the largest head's neck | 0.51 mm | 0.46 mm |
| Pendant | z 1.508–1.538, 28.3° tilt | z 0.996–1.026, 27.0° |
| Triangles, crossings | 3,936, 0 | 3,936, 0 |

The band, ring and pendant keep their size (her neck is thicker). The plan's "band 14 mm" in §8 was wrong: the band
has been 18 mm since 1.0.0.x (BAND_H); the window by the same margins is the band itself.

**Crossings at rest, every piece of all four items together:** only the piping's own end overlaps (102; Body Type 1
121). Nothing crosses her visible body.

## 12. Stage E: weights and her own loops (2026-12-17)

**Weights.** `tools/skin_harlequin_motley.py --body=GNO_F` and `tools/skin_harlequin_glove.py --body=GNO_F`, now steps
of `tools/refit_harlequin.py`. Body Type 1's heights carried by the body map: the seat zone under 0.619 (1.03), the
garter clips under 0.507 (0.88), the neck skin 0.897-1.120 (1.40-1.63); her head B for the choker's neck.

**Pose checks.** `tools/check_harlequin_motley_poses.py body=GNO_F`, 20 synthetic poses and her own idle, walk, run and
sprint (every 0.1 s, idle 0.5 s); Body Type 1's loops run the same way as the baseline. Results in
`review/gnome/stageE-*.json`. Worst depth inside the body per loop, mm:

| | idle | walk | run | sprint |
| --- | --- | --- | --- | --- |
| Garter, Body Type 1 | 0 | 0 | 2.6 | 5.5 |
| Garter, gnome | 0 | 10.3 | 15.5 | 14.0 |
| Hardware (rings), Body Type 1 | 0 | 0 | 0 | 3.4 |
| Hardware, gnome | 0 | 8.4 | 14.2 | 12.6 |
| Motley, Body Type 1 | 0 | 0 | 0 | 5.0 |
| Motley, gnome | 2.4 | 4.1 | 7.8 | 8.0 |
| Glove, Body Type 1 | 0 | 0 | 2.5 | 2.0 |
| Glove, gnome | 2.0 | 2.0 | 2.5 | 2.8 |

- **The garter is the fault.** Her ring sits 24 mm under her hip joint, 0.09 of her thigh (Body Type 1: 70 mm, 0.15);
  her stocking top at 0.29 of the thigh (0.37). When her thigh lifts in walk, run and sprint the ring and clip fold
  into the hip crease (`review/gnome/stageE-garter-run.png`).
- The Motley's crotch folds between her thighs in idle (self-crossings 80 pairs, Body Type 1 4): seen only from below.
- The glove's inner elbow: her idle bends the elbow as Body Type 1's run does, and to the same depth (2 mm), which
  passed in game.

**Tailor's answer, proposed (not done):** fit the suspender to her thigh as on the first wearer: stockings cut 21 mm
shorter (top at 0.477, 0.37 of her thigh, a level cut), the garter assembly moved down whole by 16 mm (ring at 0.15 of
the thigh), the straps above the ring cut 16 mm longer. Then rerun the checks.

### 12.1 Stockings shorter, suspender lowered (the user: "go ahead", 2026-12-17)

`tools/harlequin_refit/lower_suspender.py`, a step of `tools/refit_harlequin.py` after post.py:
- the stocking's welt and band come down 20.4 mm along her leg (top 0.4979 -> 0.4775), the plain leg shortened evenly
  from 0.32 (13 mm over the knee joint) up; a shell of her leg, every point back out to its old offset off the skin;
  its top edge still a plane cut (1.5 mm off its plane, as before);
- the clip and button move with the welt (2.0 mm off the stocking, as before); the thigh ring 21 mm down and 1.2 mm
  further out (its straps' loops lie between it and her skin); ring centre 0.552 -> 0.531, 45 mm under her hip joint
  (0.17 of the thigh); the drop strap runs between, each part folded round a bar or ring moving with it;
- the front and hip straps to the ring cut longer, still straight spans, resting on the skin at their old clearance.
Rest: only the piping's own end overlap (102); nothing crosses her body.

Worst depth inside the body, mm, Body Type 1 / gnome before / gnome now:

| | walk | run | sprint |
| --- | --- | --- | --- |
| Garter | 1.0 / 10.3 / 1.0 | 2.6 / 15.5 / 3.9 | 5.5 / 14.0 / 10.8 |
| Rings | 0 / 8.4 / 4.0 | 0.6 / 14.2 / 8.2 | 3.4 / 12.6 / 11.8 |

In her run and sprint the raised thigh comes up nearly level, and the ring on that leg still tucks into the fold
under her belly (`review/gnome/stageE-garter-lowered.png`), hidden from the front.

### 12.2 The thigh rings weighted to the thigh (2026-12-17, tried, not kept)

`tools/skin_harlequin_motley.py --ring-pelvis=k` scales Root_M on the rings. Deepest in her body, run / sprint: 8.2 /
11.8 mm as built; 17.6 / 28.1 with k = 0; 11.9 / 19.4 with k = 0.35. Worse both ways; off by default.

## 13. Stage F (2026-12-17, in progress)

Exported, distance versions made, choker split (`review/gnome/stageF-split.json`), renders in each item's
`review/renders-gno/`. The fresh-eyes reviewer found faults on all four items; the user chose (2026-12-17): "fix the
choker, drop strap, gusset and strap flaps, leave the rest" (the five new on her: `review/gnome/stageF-review-new-faults.png`).

- Choker: fixed. `create_harlequin_choker.py --oval=1`: each edge of the band an oval by its own numbers, the
  smallest that holds the traced neck (lower 141.6 x 134.2 mm, upper 113.3 x 129.5; off the traced line median 4.2 /
  0.6 mm); no corners. One oval shape for both edges stood 9-21 mm off the throat (tried).
- Drop strap: fixed. `lower_suspender.py` FOLD 10 -> 3 mm and its knots kept in order; the strap hangs straight.
- Gusset: not fixed (2 tries). Her crotch is a ridge about 24 mm across; the gusset (as on Body Type 1, about 18 mm at
  its narrowest) hangs under it and shows from behind as a tongue. Tried: bridging each section across to its upper
  hull (barely moved: the strip is flat across); carrying Body Type 1's crotch whole, x0.87, at Body Type 1's offsets
  (`carry_gusset.py`, not run): the tongue stayed.
- Strap flaps: not fixed (2 tries). The tab is Body Type 1's tab almost exactly (0.28 mm off it carried whole); her
  cup's piping sits lower and rounder under it. Re-cutting the tab's end to her piping along its own axis: only 4 of 13
  lanes met the piping, moves up to 14 mm and new crossings; removed.
- At rest after: only the piping's own end overlap (102 pairs); nothing in her body.
- The user, 2026-12-17: "leave the gusset and tabs, judge them in game". Second fresh-eyes pass on the bodysuit and the
  choker: the jogs and the band's corners gone, nothing new. Audits `audit-GNO_F.md` stamped on all five items; GNO_F
  added to each item's `bodies`. Built and installed as **1.0.0.61** (pak hash 91373cac...), Toolkit synced
  (backup `projects/harlequin/toolkit-backup/20261217-170640`). Stage F done; stage G (in game) next.

## 14. Stage G: in game (2026-12-17)

The user tested 1.0.0.61 on a gnome: "Everything looks good on the gnome". The gusset, cup tabs, garter ring in run and
sprint and the boot toe box all passed as built; nothing to change. Stage H (release) next.

## 15. Stage H: release held (2026-12-17)

The user: "we will release this at a later date." The gnome fit stays as test 1.0.0.61 (installed, Toolkit synced);
listing and bundle text still say Body Type 1 only. When the release comes: text, a release build > 1.0.0.61, gnome
gallery shots, Patreon/Ko-fi post, then the Outfit Pack.
