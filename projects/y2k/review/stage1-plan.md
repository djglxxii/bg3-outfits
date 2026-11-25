# Y2K Street Outfit: stage 1 plan

2026-11-24. Nothing gets modelled until you confirm this plan. The open questions are in §10, each with
the default I'd use.

## Agreed (2026-11-24)

- **Scope:** the top and the bottom only. No sunglasses.
- **Split (your call):** the tee is the chest piece. The jeans and the sneakers are one item in the camp
  shoes slot.
- **Conflicts with other camp outfits don't matter.** What counts is modelling the sheet accurately.
- **My recommendations stand where you left them to me.** Those are marked [mine] below and are yours to
  change.

Labels on numbers:
- **[measured]**: read today from the sheet, the local game extracts or the repo.
- **[doc]**: from `docs/` or the skill.
- **[block-out]**: measured on the throwaway block-out (`temp/y2k/blockout.py`, `hands.py`).
- **[mine]**: my proposal, until you confirm it.

## 1. The reference

`projects/y2k-jeans/art/source/reference/y2k-turnaround.png`: 1672 × 941, eight T-pose views, top and
bottom views, and detail tiles. Metadata stripped. It has to be composited on grey, because its
background is junk colour under low alpha. Each figure is about 415 px tall, so fine detail comes from
the tiles (tee, waistband, cargo pocket, denim, sneaker).

One scale fits the whole figure: **4.59 mm per px, with z 0 at the floor (y 424)** [measured]. It puts the
natural waist on HUM_F's (z 1.23) and the neck at 1.53–1.55 against her shoulder top 1.534.
Two things on the sheet aren't HUM_F's:
- The figure stands 47 mm wider per leg at the knee (146 mm from the midline, HUM_F 99).
- Its shoe is 353 mm long at this scale, against HUM_F's 248 mm foot. The shoe gets its own scale (§4.3).

## 2. Items and slots

| Item | Contents | Slot | Project |
|---|---|---|---|
| Cargo Jeans and Sneakers | jeans, cargo pockets, trims, sneakers | camp shoes (`ARM_Camp_Shoes`, VanityBoots), no AC | `y2k-jeans` |
| Cropped Lettuce-Hem Tee | tee | camp body (`ARM_Camp_Body`, VanityBody), no AC | `y2k-tee` |

Both ship in one bundle, `projects/y2k` ("Y2K Street Outfit", working name), in a bag in the tutorial
chest, as Derethee and Aerobics do.

**A shoes item may cover the whole leg** [measured]. Vanilla has one:
`HUM_F_ARM_Druid_A_1_Pants_Footwear`, in the `Footwear` visual slot, hides `Thighs`, `knees`, `shins`,
`feet` and the lower underwear. Our builder writes any of those masks for any slot, so it needs no change.

What follows from the split:
- The hem rests on one known shoe, so it can match the sheet.
- Each item takes its own dye and its own texture set.
- Worn alone, the jeans show the vanilla bra above them, and the tee shows bare legs and the vanilla
  underwear below it.

## 3. Bodies

HUM_F (Body Type 1) first. Through the parent's race map it is also worn by female elves, half-elves, drow
and tieflings [doc]. Other bodies later, on request, as Derethee's.

## 4. What the sheet shows

Heights are z in metres on HUM_F at 4.59 mm/px [measured].

### 4.1 Tee

| Part | What the sheet shows | Mesh / texture |
|---|---|---|
| Body | fitted white cotton jersey following the bust; soft horizontal pulls between the breasts, drag folds from the armholes | mesh: a plain shell; folds in the NM |
| Neck | ribbed crew neck, about 68 mm either side of the midline, its front edge at z 1.528 | mesh: a turned band; rib in the NM |
| Sleeves | short set-in cap sleeves ending 70–80 mm past the shoulder joint, narrow hem | mesh; the armhole seam in the NM |
| Hem | lettuce edge, about 9 waves across the front; z 1.294 at the front centre, 1.265 at the sides, 1.253 at the back | mesh: the waves change the outline |
| Back neck | a small V of stitching | NM/BM |
| Side seam | a straight line from the armhole to the hem (90° view) | NM/BM |

### 4.2 Jeans

| Part | What the sheet shows | Mesh / texture |
|---|---|---|
| Waistband | about 35 mm deep, low rise: top at z 1.089 front, 1.139 side, 1.157 back; one metal button, off-centre to the wearer's left | mesh; topstitching NM/BM |
| Belt loops | five: two at the front (about 80 mm either side), two at the side-back, one at centre back | mesh |
| Fly | a placket with a J-stitch on the wearer's left, bar tack at z 0.904. I called it a button fly earlier; the sheet shows only the waist button, so I read it as a zip fly | mesh: a raised placket; stitches NM/BM |
| Front pockets | curved scoops with doubled stitching | NM/BM, with a small step in the mesh at the edge |
| Yoke and back pockets | a V yoke (centre z 1.071); two pockets about 129 × 147 mm, z 1.051–0.904, a rivet at each upper inner corner | pockets: mesh steps; rivets: mesh |
| Patch | a tan leather patch, about 63 × 26 mm, on the waistband at the wearer's right back | mesh; left plain, no lettering |
| Legs | very wide: 230 mm across at the knee, 280–294 mm deep; crotch dropped to z 0.833 (HUM_F's is 0.95) | mesh |
| Cargo pockets | on the outer thigh: 203 mm wide, z 0.833–0.558, an 80 mm flap, one wide box pleat about 86 mm with its own hem, rounded lower corners | mesh: raised pocket, flap standing off, pleat edges; stitches NM/BM |
| Knee seams | diagonal darts at z 0.50 (front), 0.41 (outer seam), 0.45 (back) | NM/BM |
| Inseam and outseam | flat-felled, puckered | NM/BM relief |
| Hem stack | one deep roll at z about 0.23, smaller ones below it, the hem on the shoe: z 0.071 at the heel, 0.147 over the instep | mesh, from a cloth drop (§6) |
| Wash | stone-washed grey: faded thighs and seat, whiskers at the hips, pale seams | BM/NM |

### 4.3 Sneakers

| Part | What the sheet shows | Mesh / texture |
|---|---|---|
| Sole | chunky off-white sculpted sole, about 0.17–0.18 of the shoe's length tall, flowing wave lines, an arch cut-out, small lug notches, a patterned tread | mesh: form, waves, arch, notches; tread NM/BM |
| Upper | taupe suede mudguard and eyestay overlays, a white leather toe, white side straps over a pale mesh | mesh: overlay steps; grain NM/BM |
| Laces | flat white laces, about four visible crossings before the hem covers them | mesh |
| Collar, heel, tongue top | never visible on the sheet | plain forms, my design; seen only when the hem lifts |

**Scale:** about 285–290 mm long [mine], as Derethee's boots and the Aerobics sneakers (279–290 mm),
keeping the sheet's height-to-length ratio. At the sheet's own 353 mm they would read as clown shoes.

## 5. Plan decisions

### 5.1 Legs on HUM_F

Her stance is narrower than the sheet's, so the width goes on the outside [block-out]:
- **Inseam:** about 10 mm clear of the midline each side. The legs then overlap only as they pass, by
  21 mm in the walk and 37 mm in the run, for a frame or two.
- **Width:** 210–220 mm across from the knee down, 270 mm deep.
- **Outer thigh, z 0.75–0.90:** slimmed 20–30 mm [mine], because the hands hang there. With the sheet's
  outline they sat up to 27 mm inside the cloth in idle and 30 mm in the walk.
- **Cargo pocket:** flap top lowered about 3 cm to z 0.80, total height about 250 mm instead of 275, and
  no more than 10–12 mm thick at hand height [mine].

### 5.2 Offsets

- **Tee:** 4 mm off the skin [mine], following the breasts and bridging the cleavage and underbust.
  The nipples get a dome on a fit body, as the Aerobics leotard's [doc]. It's thin cotton, so the bust's
  form shows but the nipples shouldn't poke.
- **Waistband:** 4–6 mm, snug all round so nothing shows behind it.
- **Trims on cloth:** at least 1 mm; rivets and button on 0.25 mm base rings [doc].

### 5.3 Masks

| Item | Body region | Covered by |
|---|---|---|
| Jeans | `Thighs` | jeans, only if the waistband clears the region's top edge (below) |
| Jeans | `knees` | jeans |
| Jeans | `feet` | sneakers, collar top above z 0.11 |
| Jeans | `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts`, `ModestyLeaf` | jeans |
| Tee | `Underwear_Bra`, `Nipple Covers` | tee |

- **`Thighs`** tops out at z 1.089 front, 1.135 side, 1.129 back [measured]. The sheet's waistband top is on
  that edge in front. I'd raise the front 10–15 mm [mine], to about 1.10, so the region can be hidden and
  no skin can come through the hips or the hip crease.
- **`shins` stay drawn.** The hem is open, and a lifted hem would otherwise show an empty leg. They are deep
  inside the cloth, so they can't poke through.
- **No `Torso` mask.** The midriff is bare.

### 5.4 Materials and dyes

| Part | Material | Roughness | Channel | Default target [measured on the sheet] |
|---|---|---|---|---|
| Denim | worn denim, from Derethee's recipe on Poly Haven `denim_fabric_04` (CC0, on disk) | 0.85 [mine] | `Cloth_Primary` | grey, sRGB 85–92 dark to 135 faded; saturation only 0.02–0.08, so one dye covers it |
| Topstitching | thread, part of the denim maps | 0.75 [mine] | `Cloth_Tertiary` | tan, sampled at stage 6 |
| Patch | leather | 0.6 [mine] | `Leather_Tertiary` | tan, sRGB 160 144 129 |
| Button, rivets | metal | 0.32 [doc] | `Metal_Primary` | dull silver |
| Sneaker white panels, side straps | leather, Poly Haven `leather_white` (CC0, on disk) | 0.55 [doc] | `Leather_Primary` | sRGB 223 223 225 |
| Taupe overlays | suede; CC0 source to be found at stage 6 | 0.9 [mine] | `Leather_Secondary` | sRGB 167 154 146 |
| Soles | rubber, ambientCG `Rubber004` (CC0, on disk) | 0.86 [doc] | `Cloth_Secondary` | off-white, sRGB 186 182 177 lit |
| Laces, tongue, shoe mesh | cotton | 0.75 [mine] | `Cloth_Secondary` | white |
| Tee | Poly Haven `cotton_jersey` (CC0, on disk) | 0.75 [mine] | `Cloth_Secondary` | white, sRGB 230 229 233 lit |

The tee and the laces share `Cloth_Secondary`, so one dye on both items keeps the top different from the
jeans and matched to the shoes. Soles share it too because the two leather channels are taken; they could
go elsewhere if you'd rather dye them apart.

- **Shader:** `CHAR_BASE_AlphaTest_2S` on both, because the hems, sleeves and waist are seen from inside.
- **Surface model:** Derethee's worn denim (Sugewa's measurements) and its shorts' fold numbers (the Dolphin
  Shorts), unless you name a baggy-jeans mod (§10).

### 5.5 Atlas and UVs

- **Jeans and sneakers: one 4096 set.** About 1.2 m² of unique surface with mirrored halves [mine,
  estimate] gives about 2,900 texels/m. The floor is 1,300; Derethee's clothes have about 4,000.
- **Tee: one 2048 set**, about 3,500 texels/m or better [mine, estimate].
- **Unique UVs:** fly, waistband front, patch. Everything else mirrors.

### 5.6 Triangles

**No cap** (user, 2026-11-24: "don't cap yourself with triangle use, unless there is a technical reason to do so"; be
careful only where it would cause a rendering problem on low-end PCs). The plan first capped the item at Phantom of
Ruins' camp item, 68,968; that cap is gone. Technical limits checked the same day:
- **Indices:** Divine writes and reads back a 110,664-vertex, 166,326-triangle mesh with 32-bit indices, with no change
  [measured]. Ribbon Requiem ships one mesh of 79,574 vertices that the game draws [doc]. So 65,535 is not a limit.
- **Meshes per item:** Derethee's clothes ship two meshes in one GR2 and work in game [in game], so the sneakers can be
  their own mesh if one mesh ever gets too large.
- **Low-end PCs:** the builder makes no distance levels (LODs), so the full mesh is drawn at every distance. Triangles go
  where they change an outline or a modelled form, not into an even subdivision. If a distance level is ever needed, it
  is a builder addition [mine].
- **Expected:** jeans about 122,000 (stage 3c), sneakers about 40,000 (3d), tee about 10,000 [mine].

### 5.7 Details (`garment-details.md`)

| Detail | Where |
|---|---|
| Hem stack, knee breaks, broad drag folds | mesh, from the drop |
| Whiskers, fine folds, puckered seams, weave | NM/BM |
| Topstitching, doubled on pockets, fly and flap | NM/BM |
| Roped hem (the tile shows strong roping) | BM/NM |
| Pocket edges, flap, pleats, loops, button, rivets | mesh |
| Tee: rib neck, sleeve and side seams, pulls between the breasts | NM/BM; neck band and hem waves in the mesh |
| AO under flaps, loops, the stack and the crotch | BM |

## 6. How the jeans get made

1. **Sneaker's outer form first.** The drop needs something to land on.
2. **Shell:** rings by height from the sheet's front, side and back outlines, fitted to HUM_F (§5.1), left
   half mirrored.
3. **Drop:** Blender's cloth on one leg, with 12–15 cm of spare length [mine], pinned above the knee,
   colliding with the leg and the sneaker. The method is the one behind Derethee's vest and thigh tails.
   Resample the settled cloth to clean rings, then compare with the 0°, 90° and 180° views.
4. **If the drop doesn't look like the sheet:** model the rolls as the leg warmers were, each hung over the
   next.
5. **Pockets and trims** are laid on the settled shell.

**Skinning:** each ring follows the leg's axis, not the nearest skin, so the wide cloth moves as one tube.
A wide blend at the knee, hip weights from the body, the hem partly on the ankle so it stays on the shoe.
No cloth physics.

## 7. Order and gates

One stage at a time. I show each result and wait.

| Stage | Work | Gate |
|---|---|---|
| 0 | projects, bundle, reference | done 2026-11-24; both manifests validate |
| 1b | a crude test build of the block-out (optional, §10 Q1) | your look in game |
| 2 | workbench `reference/game/workbench/y2k.blend` | armature in Pose Position |
| 3a | sneaker outer form | review sheet |
| 3b | jeans shell and drop | 0 crossings, hands and passing legs re-measured in the loops, review sheet |
| 3c | pockets, waistband, fly, loops, hardware | as 3b |
| 3d | sneaker detail | review sheet |
| 4–8 | jeans: skin, UV, textures, export, build | the skill's gates |
| 9 | jeans in game | your check |
| 3e, 4–9 | tee, the same way | your check |

Jeans first, because they carry the risk.

## 8. Risks

- **The shoes slot has never carried trousers here.** Vanilla does it, but we haven't seen ours in game.
  The test build in Q1 settles it.
- **Deep knee bends.** The run bends the knee 101° and the sprint up to 135° [measured]. A wide tube folds
  into itself behind the knee. The block-out's silhouette held up; the mesh's self-crossings there need
  the same pose checks as Derethee's.
- **The drop may not match the sheet's stack.** §6 step 4 is the fallback.
- **Hem against shoe in the run.** The ankle flexes 22° or more; the hem follows it partly.
- **Tieflings' tails** come through any trousers fitted to HUM_F. To be looked at in game. (2026-11-25: "tieflig and human check out find", the user; §46.)
- **White cotton can read plastic**, as the first leotard did. The larger knit (3×) and roughness 0.65 fixed
  that one [doc]; the tee starts from there.

## 9. Out of scope

Sunglasses, earrings, necklace, waist chain (my reading of "top and bottom"), hair and makeup.

## 10. Questions, with my defaults

1. **A crude test build first?** *Default:* yes. I skin the block-out, mask the leg regions, put it in the
   shoes slot and you look at it in game before any real modelling. It answers whether the slot works, how
   the hands sit, and whether passing legs bother you. The Aerobics sweatbands were tested this way.
   - Alternative: go straight to modelling.
2. **A baggy-jeans or cargo mod whose cloth you like?** *Default:* none; Derethee's denim numbers.
3. **Waist chain:** *Default:* left out. It would be easy to add to either item later.
4. **Name:** *Default:* "Y2K Street Outfit", changeable until release.

## 11. Test build 1.0.0.1 (2026-11-24)

The user: "Go ahead with the test build". Questions 2-4 weren't answered, so their defaults stand.

- **What it is:** the stage 1 block-out, not the item's art (`tools/create_y2k_jeans_test.py` →
  `reference/game/workbench/y2k-jeans-test.blend`, then `tools/export_y2k.py -- --item jeans-test`). Sheet:
  `test-jeans.png`.
  - Jeans: 22,146 triangles, one shell. Waistband top at front 1.111, sides 1.149, back 1.152 [measured], above the
    `Thighs` region's edge (1.089 / 1.135 / 1.129). Outer thigh slimmed to x 0.200 at z 0.85 [mine], cargo pockets
    as 11 mm bumps.
  - Sneakers: the Aerobics outfit's own high-tops as a stand-in, so `feet` can be masked.
  - Flat 512 maps; three dye channels (denim, uppers, soles).
- **Masks:** `Thighs`, `knees`, `feet`, `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts`,
  `ModestyLeaf`. `shins` stays drawn.
- **Export:** 0 FAIL, 55,442 triangles, 36,888 exported vertices, 16-bit indices. 0 crossings at rest. The warnings
  (texel density, UV overlap, long edges, shoe vertices inside the masked feet) are the block-out's.
- **In the game's own loops** [measured, 24 frames each; hand-frames = 2 hands x 24]:

  | | Stage 1 block-out | Test build |
  |---|---|---|
  | Idle: hands inside a leg | 23 of 48, 27 mm deep | 3 of 48, 4 mm |
  | Walk: hands inside a leg | 8 of 48, 30 mm | 5 of 48, 20 mm |
  | Run: hands inside a leg | 0 | 0 |
  | Legs overlap as they pass, walk / run | 21 / 37 mm | 21 / 37 mm |

  Slimming the outer thigh took most of the hands out. The overlap needs the inseams apart or the legs slimmer.
- **Bundle:** lists only `y2k-jeans` until the tee has art; `y2k-tee` goes back in then.
- **Deployed** 2026-11-24 with BG3 closed: pak matches the build, one entry in the profile, the 40 others kept.
- **To check in game:**
  1. The item ("Cargo Jeans and Sneakers") is in the Tutorial Chest and goes in the camp shoes slot.
  2. The jeans draw; no hole at the waist, hips or hems, no skin or underwear through them.
  3. With a camp body item on: what that slot's own trousers or skirt do.
  4. Hands in the idle and walk; legs passing in the walk and run.
  5. Tail (tiefling), and how the jeans fall when sitting or crouching, if convenient.

## 12. Stages 3a and 3b: sneaker form and jeans shell (2026-11-24)

The user after the test build: the slot works, go ahead with the real model; "be careful around the butt and crotch
area. don't make that area super baggy, the reference image is perfect if you can match that as close as possible."
Review sheets: `stage3b-jeans.png`, `stage3a-sneakers.png`. Approved 2026-11-24 ("go ahead with the next stage, yes to
both downloads"); the shell is saved in the workbench.

### 12.1 The sheet's hips are bigger than HUM_F's

- The sheet's waistband is 344 mm wide and 243 mm deep at z 1.09; HUM_F is 306 and 203 there [measured], so the sheet's
  hips are 1.13-1.19 times hers. Divided by that, its jeans stand 2-10 mm off the hips' sides and about 10 mm off the
  seat. **The hip and seat are close; the bagginess starts under the seat.** The block-out had missed this.
- So the hip is her body's hull plus 7 mm (front, sides) and 9 mm (seat) [mine], falling nearly plumb under the seat as
  on the sheet (8 mm in, in the side view). Measured: 4.7 mm off the skin at the least, 6.8 median, above z 0.96.
- **Crotch:** a U-shaped seam from front to back, lowest at z 0.858 [mine]. The sheet's is at 0.827, HUM_F's own crotch
  at 0.953. The block-out's flat box at 0.815 is what read as "super baggy". The seat keeps its two cheeks and a
  shallow cleft, 10-28 mm deep [mine], as on the sheet.
- **Legs:** each leg keeps the sheet's width x 0.884 and moves in, because the sheet's feet stand wider apart (129 mm
  from the middle after scaling, HUM_F's 100). Under the knee it is 15 mm wider and 12 mm deeper than that [mine]: plain
  scaling looked slim beside the sheet, because her legs are longer for her width. Inner edges 13.5-15 mm from the middle.
- **Waistband top:** front 1.104, sides 1.151, back 1.158, so it covers the `Thighs` region (§5.3).
- Outer thigh at z 0.84: 0.202 (test build 0.200 at 0.85), so the hands should sit as they did. Not re-measured yet:
  stage 4, in the game's loops.

### 12.2 The stacked hems: a cloth drop

- `tools/drop_y2k_jeans.py`: the left leg below z 0.77 is cut 0.83 m long (the way down to the hem is 0.64-0.71) and
  tapers from z 0.31 to a 0.61 m hem. It starts 0.22 m too high with a level hem round the ankle. Over 100 frames its
  top comes down and the hem is led to its place on the sneaker; then it settles for 50.
- It folds against the sneaker (a height field with the collar closed, 3 mm proud for the laces to come), the shin, and
  a wall at x 0.010 that keeps it off the other leg.
- Cloth [mine, tuned by eye against the sheet]: mass 0.3, bending 22 (angular; the turned hem 8 times that), tension 40,
  shear 20, gravity 4, quality 20, self-collision 3 mm. Low bending crumples in 2 cm wrinkles; over 80 is unstable.
- Then a volume-keeping smoothing (6 passes) takes the saw-teeth off the creases, and the hem's back and sides sink
  8 mm onto the sole's edge.
- The result is data in `projects/y2k-jeans/art/source/leg-drop.npz` (positions only). The same inputs give the same
  drop to the bit; a small change of the shape gives other folds, so rerun it only when the shell changes.
- **Both legs are the same drop, mirrored**, so they can share UVs.

### 12.3 Numbers

| | Triangles | Crossings |
|---|---|---|
| `Y2K_Jeans` (both legs; shell only) | 31,728 | 0 |
| `Y2K_SneakerUpper` | 8,334 | 0 |
| `Y2K_SneakerSole` | 10,928 | 0 |

Sneakers: 290 mm long, 112 mm wide, low-top, sole thickness as §4.3 scaled to her foot. Overlays, laces, the
sole's waves and lugs are stage 3d.

### 12.4 Textures

- **Denim:** the user picked Poly Haven **Denim Fabric 06** (CC0, 254 mm tile) over 04 and 05. Downloaded 2026-11-24 with the
  user's OK to `reference/cc0/polyhaven_denim_fabric_06/`: diffuse, displacement and roughness at 2K.
- **Suede:** ambientCG **Leather039** (CC0), 2K JPG zip, downloaded 2026-11-24 with the user's OK to
  `reference/cc0/ambientcg_leather039/` (29.5 MB, not unpacked yet).

## 13. Stage 3c: the jeans' pieces (2026-11-24)

`tools/create_y2k_trims.py` runs `create_y2k_jeans.py` and lays the pieces on it. Review sheet: `stage3c-trims.png`.
Approved 2026-11-24 ("that all looks good to me. proceed") and saved in the workbench (backup `y2k-pre-3c.blend`).
A first version (43,402 triangles) was drawn under the old cap; this is
the second, after the user lifted it (§5.6).

| Piece | Triangles | How |
|---|---|---|
| Shell (both legs), front pocket mouths, turned hems | 68,194 | the mouth is cut into the shell, its front 2 mm proud and fading over 18 mm; the hem stack is drawn at twice the drop's resolution |
| Waistband | 2,304 | 33.5 mm deep, 1.75 mm proud, rounded top, a facing 22 mm down inside |
| Waistband overlap, button | 256 + 840 | on the wearer's left; its edge at the centre front; a 17 mm button with a raised rim, 15 mm to the left |
| Fly | 492 | 33 mm wide, 1.3 mm proud at the edge, ends at z 0.936 |
| Belt loops (5) | 2,700 | 12 mm wide, 1.8 mm thick with rounded edges, standing 2-3 mm off the band |
| Back pockets | 1,904 | 115 mm wide, 122 mm tall, 1.3 mm proud, the mouth gaping 1.2 mm more |
| Cargo pockets | 26,432 | 180 x 233 mm, 4-18 mm deep, a folded gusset all round, box pleat 76 mm, drape on the panels, 14 gathers along the bottom; the hidden shell under them is removed |
| Cargo flaps | 15,736 | 190 x 72 mm, 2.4 mm thick, turned and stitched edge, rounded corners that hang 5 mm lower, standing off 17 mm at the lower edge |
| Patch, rivets (8) | 82 + 3,264 | patch on the wearer's right back; rivets at the front and back pockets' upper corners |
| **Jeans in all** | **122,204** | |

- **Crossings:** 0 inside each piece, between pieces, with the sneakers and with the body. Smallest gap 0.11 mm.
- **The hem:** the cloth drop's 9 mm cells left corners of up to 1.45 mm (0.9 mm on average) on the rolls. It is the
  approved drop, drawn smooth: 4-point subdivision through its points, then Taubin smoothing below the knee. Settling it
  again as cloth at that resolution crumpled it.
- **Hands** [measured, the game's own loops, stand-in leg weights]: the pieces add nothing; the hands stay above z 0.77
  and the cargo flap starts at 0.80. Idle touches the cloth by 2 mm in two hand-frames. The walk is 7 mm into the hip
  (z 0.88-0.91) in 3 of 48 hand-frames (30 mm on the block-out). Run and sprint are clear. §5.1 limited the pocket to
  10-12 mm at hand height; as the hands don't reach it, the flap and pocket are now as full as the sheet's.
- **Differences from the sheet [mine]:** the cargo pocket sits 3 cm lower (§5.1). The fly ends at the same share of the
  rise as drawn, because her rise is 10 mm shorter. The folds and gathers are drawn after the sheet's, not copied one by
  one: it has 4.6 mm a pixel there.
- **Left for the textures (stage 6):** stitching, the yoke seam, outseam, inseam, knee seams, whiskers, puckers, wash.

## 14. Stage 3d: the sneakers' detail (2026-11-24)

`tools/create_y2k_sneakers.py`; shared parts in the skill's `scripts/shoelib.py`. Review sheet: `stage3d-sneakers.png`.
Approved 2026-11-24 ("yes, save it and go ahead with
stage 4") and saved in the workbench (backup `y2k-pre-3d.blend`).

**How it was traced.** The Sneakers tile's camera was solved on the shoe's outline: 65.7 degrees round to the side, 9.0
up, rolled 4.3, field of view 23.7 [measured]. A first guess without the roll (62 and 11) made the toe look 10 mm too
tall. With the solved camera, the tile's lines were cast as rays onto the model and read on two unrolled surfaces: the
sole's wall (length round the shoe, height) and the upper (girth from the top line, length from the toe).

| Piece (both shoes) | Triangles | What |
|---|---|---|
| Upper | 28,638 | white toe panel, suede mudguard, suede throat band running into the eyestays and down between toe and straps (1.3 mm proud), tongue, two white side straps with suede edges, a white tab, rolled collar |
| Sole | 40,816 | toe bumper (+7.6 mm), fin by the ball of the foot (+20 mm) with its oval dip, the lip over the upper; 13 flowing ridges 0.9-1.9 mm high, traced; 8 lug notches a side |
| Laces | 6,840 | flat, 4.2 mm wide: a bar and criss-cross strands over 4 rows; the last pair goes in under the hem |
| **Sneakers in all** | **76,294** | |

- **Crossings:** 0 inside each piece, between pieces and with the jeans. Nearest to the jeans: laces 1.55 mm, upper
  3.3 mm, sole 10.5 mm. The bare foot (769 vertices) is inside the shoe.
- **Changes to the form approved in 3a**, all from the solved camera: the arch is about 10 mm further forward; the toe's
  sole is 4-10 mm lower with less spring; the toe box is lower; the instep is 5 mm lower under the hem, for the laces;
  the sole's wall now rides up with the bumper, fin and lip; the heel's corners are smoother. Overall 288 mm long
  (290 before) and 124 mm wide at the widest bulge of the wall (121).
- **Differences from the sheet [mine]:** no heel counter, because the hem hides it. The inner side repeats the outer one,
  because the sheet doesn't show it. The tongue, collar and heel are hidden by the hem in the standing pose, and are plain. Lace loops and
  eyelets are left to the textures: the tile is too coarse to place them.
- **Left for the textures (stage 6):** the suede's nap, stitch rows, mesh weave, eyelets, finer grooves on the sole,
  scuffs.

## 15. Stage 4: skin weights for the jeans and sneakers (2026-11-24)

`tools/skin_y2k_jeans.py`, checked by `tools/check_y2k_jeans_poses.py` (95 poses: rest, check_garment's eight, foot, leg
and spine poses, and the game's HUM_F idle, walk, run and sprint every 0.1 s), drawn by `tools/render_y2k_poses.py`.
Review sheet `stage4-skin.png`; numbers `stage4-skin.json`, `stage4-poses.json`. Approved by the user ("yes, save it and go ahead with stage 5", 2026-11-24) and saved in the workbench (backup `y2k-pre-4.blend`).

- **Legs:** the cloth is up to 270 mm deep at the knee, and the body's own hip-to-knee blend is 80 mm tall, so copied
  weights would fold it over itself. Instead each leg's weights are a function of place: the thigh's share is the body's
  own mix by height, the shin's share follows the angle round the knee, with a wide span behind it (15 to 165 degrees)
  and a narrower one in front (50 to 130) [mine, tuned on the poses].
- **Hem and shoe** share one fan round the ankle (the Aerobics footwear's), so the hem rides with the shoe.
- **Hips:** the body's weights. In front of the hip joint, in the middle, the pelvis' share is a straight ramp of the
  angle round the joint (30 to 115 degrees). All of it is averaged over 12 mm in space. Before, the run folded the cloth
  over at the pocket mouths and showed a torn patch: 117 crossing triangle pairs there at worst, 1 after.
- **Trims** follow the shell; the fly, back pockets and loops are fitted to it as it bends. The button and the rivets take
  the weights right under each vertex: as one set each they stood 1-2 mm in or off the cloth in 40-50 poses, now none of
  the walk or run. The laces are fitted to the upper: crossings with it went from 791 pairs to 11 at worst (0.3 mm).
- **Structure:** every vertex weighted, at most four bones, normalized; 15 bones used. `check_garment` on the joined item
  also found 12 zero-area triangles and 9,266 unused vertices in the sneakers, left by the generator. `meshlib.tidy`
  takes them out: 76,280 triangles the pair now (76,294), 0 crossings as before, nothing visible changes.

**Measured in the game's loops, with the real weights**

| | Now | Stand-in weights (3c) / block-out |
|---|---|---|
| Hands in the cloth | idle 1.6 mm (20 of 1,673 vertices, at the cargo flap's height); walk 0.9, 5.8, 7.1 mm in 3 frames at z 0.88-0.92; run and sprint none | walk 7 mm in 3 frames / 30 mm |
| Legs passing | walk 9.0 and 6.9 mm in 2 frames; run 20.4 mm in 1 | - / 21 and 37 mm |
| Shell folding over itself | idle and walk none; run 6 of 14 frames, behind the knee only; sprint all frames, behind the knee, under the seat and in the hip crease | - |
| Shoe's plain heel and collar showing | not in any frame looked at: the hem stays with the shoe | |

**What crosses, and why it stays** (none shows in the renders unless said):
- behind the knee and in the hip crease in the run, sprint, sit, crouch and kneel: cloth lies on cloth there, as the
  body's own skin does;
- thigh on calf, cargo pocket on calf: up to 12 mm past 110 degrees of knee;
- the shin's skin in the collar's back, up to 16 mm in 8 poses: under the hem;
- the fly: up to 1.4 mm in the run; in the sprint's two highest knee lifts a few lines crumple beside it, seen from below
  or close up (shows a little);
- one shoe's sole brushes the other hem by 1.8 mm in one walk frame.

## 16. Stage 5: UVs for the jeans and sneakers (2026-11-24)

Review sheet `stage5-uv.png`; numbers `stage5-uv.json`; script `tools/uv_y2k_jeans.py`. Approved by the user ("Proceed",
2026-11-24) and saved in the workbench (backup `y2k-pre-5.blend`).

One 4096 map for jeans and sneakers, left and right halves sharing it (§5.5). The parts with no twin are laid out whole:
fly, waistband tab, back loop, patch, button.

**Seams** are where jeans are sewn: the rise (the mirror edge), the outseam, the inseam, the front pockets' mouths, the
waistband's join, the hem's edge, the cargo pockets' gusset. The outseam and inseam each follow one column of the mesh, so
they are straight lines. Two cuts stay hidden: the strip of cloth under the waistband, and the hole under the cargo pocket.
- **Outseam above the pocket.** Stage 3 marked the pocket bag's side edge in steps of 13 mm across the mesh. The bag now
  ends at the outseam's column instead. That column leans forward going up (11 to 27 mm at the band's edge), and the
  reference's outseam is upright. Stage 6 draws the seam's groove and stitches on an upright line; the break in the weave
  follows the column beside it.
- **Grain:** every denim part keeps the garment's vertical up the map. Strips under 8 mm wide (pocket edges) and the
  sneakers' parts may turn.
- **Sneakers:** tongue, mesh, collar and suede apart; the suede ring cut on both sides of the toe; midsole cut at heel and
  toe; the sole's upright edge apart from the tread.

**Density** (texels per metre; the shares are mine): denim outside 3,277; suede, white parts and patch 3,932; midsole, laces
and hardware 3,277; mesh and tongue 2,785; collar 2,458; hem inside 1,966; waistband lining 1,638; tread 1,475; flap underside
1,311; cloth under the band 819; footbed and the sole wall's inside 492, neither seen. The plan estimated 2,900 for denim.
The map is 66% full: the back leg panel (1.24 m from waist to hem) fills its height and sets the scale. A cut across the
leg would raise it, but the reference has no such seam.

**Gate:** overlaps 0, flipped or folded triangles 0, empty faces 0, outside the map 0; the joined item's `check_garment`
says no folded UV triangles. Its 460 triangles "wound against their side" are exactly the one-off parts' triangles at
x <= 0 (back loop 302, patch 82, fly 56, tab 20). Denim's density is even to 3% (5th and 95th percentiles 0.97 and 1.02).
18 small islands have a few faces far off their density: the straps' and loops' end caps, and one 0.04 mm sliver beside
the midsole's 3-vertex crack (left as it is: 2 mm long, 0.04 mm wide).

## 17. Stage 6: textures for the jeans and sneakers (2026-11-24)

Approved by the user with wear B ("B, go ahead with the next stage", 2026-11-24).
Review sheet `stage6-jeans-textures.png`; numbers `stage6-jeans-texture-report.json`; script `tools/texture_y2k_jeans.py`
(reads the CC0 scans listed in `projects/y2k-jeans/art/source/cc0-materials.md`). Maps 4096: `projects/y2k-jeans/art/textures`.

**Denim.** A wash field W (0 dark cloth, 1 the faded thigh) gives tone = 0.58 + 0.27 W. Its places were measured on the sheet:
the front fade follows the leg's front (84 degrees round the leg, 37 wide) from z 0.95 down to 0.40, strongest 0.83-0.50; a weaker
one on the back of the thigh; dark within 45 mm of the rise and on the inner thigh. On top: mottling at 48, 20 and 12 mm, broken
pale lines, whiskers fanning from the crotch at the outer hip, worn edges, puckers across every seam, dark lines beside seams and
round the sewn-on pockets, and pale high spots from the mesh's own folds. Wrinkles run level over the hips and upright down the legs.
Seven soft pulls at the knee and down the back are relief only (2-5.6 mm in the NM).
- **Weave:** Denim Fabric 06 turned a quarter (its slub runs down the leg), drawn at 381 mm instead of 254: its twill lines are
  0.82 mm apart in the scan [measured], 2.7 texels, which mips blur away. Tilt 5 degrees [mine].
- **Colour:** the sheet's denim is bluer where it's dark and warmer where it's faded [measured by lightness: red/blue 0.95 at L 67-97,
  0.98 at 112, 1.01 at 127, 1.02 at 142]. One dye can't do that, so BM carries a small tint: up to 4.5% either way in the cloth, 7.6%
  beside the stitching (`texlib.encode_maps(cast=)`). On another dye it reads as the same wash. This is mine; a grey BM is one switch.
- **Wear:** `--wear` scales whiskers, mottling, edges and puckers (and the thigh fade at 0.3 of it). A = 1.0, B = 1.4.
  B is nearer the sheet's local contrast on hip, knee and seat; A on the lower leg (4-8 mm band: hip 3.6 on the sheet, A 2.4, B 3.0;
  knee 2.2, 1.6, 2.0; seat 3.1, 2.1, 2.5; lower leg 2.2, 2.2, 2.7).

**Dye channels** (plan 5.4): denim Cloth_Primary, its thread Cloth_Tertiary, patch Leather_Tertiary, button and rivets Metal_Primary,
toe and straps Leather_Primary, suede Leather_Secondary, soles, laces, mesh, tongue and collar Cloth_Secondary. Every texel has one
(undyed 0); the default colours are sampled from the sheet. Shown on black denim with red thread in the sheet.

**Shadow (AO).** Three bakes: the one-sided pieces (fly, tab, patch, button) with everything; the shared pieces without them, because
their shadow would print on both halves; and, below the crotch, without the other leg, which swings away when she walks.

**Checks:** height steps without stitching 0; tilt by material in the report; maps free of non-finite values; the cut-out shader's
see-through block at (3616, 3872), 160 px. Denim relief tilt 5.4 degrees, suede 4.0, white leather 3.8, laces 6.8, air mesh 15.5 (holes).

**Left as it is:** both legs show the same wash marks (they share texels, §5.5). The stitching is 1.4 mm wide at 4.6 mm pitch, larger
than life (real topstitching is about 3 mm), so that it shows at the game's camera [mine].

## 18. Stage 7: export of the jeans and sneakers (2026-11-24)

`tools/export_y2k.py` writes `projects/y2k-jeans/art/mesh/HUM_F.glb` (8.7 MB), replacing the test build's. Reports:
`projects/y2k-jeans/review/export-check.json` and `export-check-parts.json`. The workbench is unchanged.

**Two meshes, one material.** As one mesh the item has 109,290 vertices, and the jeans with their hardware 66,044, 509 over
what 16-bit indices reach. So the button and rivets go with the sneakers. Every mesh of ours that has been in game had 16-bit
indices, and Derethee ships two meshes in one GR2. The export refuses a mesh over 65,535.

| Mesh | Pieces | Triangles | Vertices as exported |
|---|---|---|---|
| `HUM_F_ARM_Y2KJeans_Body` | the jeans' 10 cloth pieces and the patch | 118,100 | 63,483 |
| `HUM_F_ARM_Y2KJeans_Parts` | sneakers, button, rivets | 80,384 | 45,807 |
| **In all** | | **198,484** | **109,290** |

**Gate:** `check_garment` 0 FAIL on both; crossings at rest 0 in each mesh and between them; folded UV triangles 0; the 460
triangles wound against their side are exactly the one-off parts' at x <= 0. Every edge is used once in each direction, so no
face is turned round.

**The warnings, explained:**
- *UV overlaps:* left and right halves share texels on purpose (§5.5).
- *Shoe vertices inside the body (856):* all in the sole, all inside the `feet` region, which the item hides.
- *Faces toward the body (1,144 and 2,453):* the waistband's lining and rim, the loops' backs, the flaps' turned edges, the
  collar's lining, the sole's inside wall and footbed, and 138 faces in the hem's folds (z 0.10-0.20).
- *Object name:* the second mesh doesn't end in `_Body`. The builder names each mesh from the file.

**Through Divine to GR2 and back** [measured]: positions exact, weights within 0.003, normals within 1.5 degrees, triangle order
kept. **UVs become half floats**, up to 1 texel off at 4096 (0.3 mm). Derethee's 4096 boots are rounded the same way. Rendered
with rounded UVs, stitching and weave look the same in close-ups (`render_y2k_poses.py halfuv=1`).

## 19. Stages 8 and 9: build 1.0.0.2, deployed (2026-11-24)

The user: "yes, build it and deploy it". `projects/y2k` built as 1.0.0.2 and deployed with BG3 closed.

- **Build audit:** the visual lists both meshes (`..._Body.0`, `..._Parts.1`) on one material; `CHAR_BASE_AlphaTest_2S`; slot
  `Footwear`; the seven masks of §5.3; seven dye defaults with their preset; BM BC3 sRGB, NM DXT5, PM and MSK DXT1, all 4096 with 13
  mips; module, template and text IDs unchanged; GR2 4.7 MB (16-bit indices), pak 33 MB.
- **Deploy:** the installed pak matches the build, one entry at 1.0.0.2. The user turns mods on and off themselves, so a changed number
  of other entries is theirs.
- **In game (2026-11-24):** the user: "dude, that looks freaking AMAZING. Excellent job." and "what you have generated looks absolutely
  perfect". They didn't go through the list (single poses, each dye, the hem's skin), so those stay unconfirmed one by one.

### 19.1 Triangles: the user's question, and what they cost other players

The user: "why other mod authors used a lower triangle count? I am concerned with ours using far more what knock-on effects will that
have for other playes?" Measured the same day (`temp/y2k/lods.py`, `temp/y2k/decim.py`):

| | Triangles close up | Farther away |
|---|---|---|
| Vanilla trousers (`CLT_Pants_C`, Druid B) | 3,678 / 4,170 | halved from 11 / 7 m, down to 228-258 by 40 m |
| Vanilla boots (10 looked at) | 2,524 - 6,408 | halved from 7-23 m |
| Shadowheart's body, head and hair | 16,068 + 15,483 + 42,484 = 74,035 | LODs from 6-20 m |
| Derethee's clothes / boots | 54,388 / 40,801 | the same (no LODs) |
| Phantom of Ruins' camp item / boots | 68,968 / 61,544 | no LODs on the belt and panties; the rest doesn't read back |
| Ribbon Requiem's body | 131,766 | no LODs |
| **Ours, 1.0.0.2** | **198,484** | the same (no LODs) |

- **Ours has far more than its shape needs** (the texture seams need more care than this measure shows: §19.3). Copies of each piece simplified by edge collapse, 99.5% of the surface staying within:
  0.1 mm 96,849 triangles; **0.2 mm 62,072**; 0.3 mm 49,109; 0.5 mm 31,122. The worst offenders: cargo pockets 26,432 (3,964 at
  0.2 mm), flaps 15,736 (2,360), soles 40,814 (8,162), uppers 28,626 (7,156), shell 68,194 (34,096).
- **It costs at every distance:** no LODs, and the two-sided shader draws the far side too.
- **The user's answer (2026-11-24):** "Maybe keep the triangle count and create reduced versions for distance or whatever." So the close-up
  model stays as it is, and the reduced copies measured above become the distance versions.
- **What I had proposed:** simplify to about 60,000 with the dense model's normals kept on the result, so shading and
  textures stay; recheck crossings (layers are as close as 0.11 mm) and poses; then distance versions as vanilla has, which is
  builder work (it refuses LOD meshes today). 0.2 mm is mine: 0.4 of a pixel at 1080p from 1 m with a 30-degree camera.

### 19.2 The badge (2026-11-24)

The user asked for lettering on the rear badge, "djgLXXII Limited Edition" or something creative, and to discuss ideas first.
Mock-ups: `badge-ideas.png` (Windows fonts, for the sketch only). The user: 'The "5 natural 20" version definitely', and, while it was built:
"we will try to use this new badge on all outfits going forward if there's an area for it, so you may want to stash it in a general area".

- **General home:** `shared/badge/` (the masks and a README on how to use them), drawn by `tools/draw_badge.py`; placing and reading the mask
  is in `texlib.py` (`arc_frame`, `decal`). Lettered in Inter Black (SIL OFL), as Arial Black in the mock-up isn't free to pass on.
- **Size:** 57 x 23.5 mm [measured on the mesh; I had said 63 x 26, the reference's].
- **UVs:** the badge's face is an island of its own, now in a UV group `badge` at 11 texels per mm (651 x 274 px; it had 3.9), in free room
  at x 1188, y 3680. `tools/uv_y2k_jeans.py --badge` moved only that island: every other UV and every vertex is bit for bit the same, and
  the gate's numbers are unchanged.
- **Look:** burned in (the mock-up's finish): 0.155 of the leather's brightness as the game reads the map (§19.4), warm cast, pressed 0.17 mm, roughness +0.14, faint scorch; the groove round it moved from
  4.4 to 3.5 mm in. Dye channel still Leather_Tertiary, so it stays darker than the patch in any dye. Amounts are mine.
- **Bent with the patch:** the face lies bowed in the map (radius about 270 mm), so the letters follow that arc and sit straight on the patch.
- **What changed in the maps:** the badge's 162,514 texels and the gutter round its new and old spots; no other covered texel in any of the maps.
- Review sheet `badge-natural20.png`. Built as **1.0.0.3**; not deployed. **To check in game:** the reading direction (the workbench is
  mirror-handed), and how it reads at the game's distances.

### 19.3 What made the difference, and what the triangles did

The user: "did our increase triangle usage improve the quality signficantly? because what you have done with this one blows away the prior
two." Rendered side by side with the same textures (`triangles-compare.png`): 198,484 triangles, and copies collapsed to 62,072 and 31,122.

- **Shape:** the whole figure, the hem's folds, pockets and soles look the same at 62,072; 0.5% of the picture's pixels differ by more than 12 of 255.
- **But the simple collapse tears the textures' seams:** the outseam's stitching turns jagged and the toe's white leather gets wrong highlights. So §19.1's
  "far more than it needs" holds for shape only: 0.2 mm measured the surface, not the UVs or normals. A reduced copy has to keep the UV seams and
  hard edges (or be generated coarser); then count again.
- **So the gain came from elsewhere:** cloth-dropped hems with real folds, pieces built separately with thickness, denim from a scan at its real size with a
  wash, fades and puckers tied to the seams, and what Derethee and Aerobics taught. The free triangle count helped by letting those be modelled directly.

### 19.4 The builder brightens base colour (found 2026-11-24)

Checking the badge's built DDS against BM.png: PNG 60 / 100 / 150 / 200 is stored as 132 / 167 / 203-206 / 231, the linear-to-sRGB curve. The builder calls
`texconv -f BC3_UNORM_SRGB` on a PNG with no sRGB chunk; texconv takes its values as linear and encodes them. The DDS and the texture bank both say sRGB,
so the game decodes them back: BM's 0.58 is drawn as linear 0.58, where the docs, `texlib`'s previews and every recipe meant sRGB 0.58 (linear 0.30).
The same in every built outfit measured (Derethee's clothes and both boots, Aerobics, Primal Furs).
- **What it means:** in game the dark tones are lighter and the contrast lower than in my renders; colours at tone 1 are right. Not seen in game
  by me: it follows from the stored bytes, so the user is asked which picture their game matches (`game-brightness.png`: A as built, B as my renders were).
- **Nothing changed for it:** every outfit was approved in game as built. A fixed builder would darken them all, so it would need each BM converted
  to the same look, or a flag for new items. The user's decision.
- The texture script's previews now show A (`preview_maps(..., as_built=True)`), and the badge's letters are set for it.

### 19.5 The user's answers (2026-11-24)

- **Brightness:** "don't change the brightess, I'l double check next time I'm in the game." Open: A or B.
- **Triangles:** after the numbers (mesh 4.7 MB against 67 MB of textures; 65K would save about 3 MB of VRAM and 2 MB of pak): "I'm fine keeping it the way it is for
  now ... We'll circle back to the poly count later unless you thin it's imperative". Not imperative; come back to it, and to the distance
  versions, before the release. A seam-keeping reduction is written but not run (`temp/y2k/decim_seams.py`).
- **Next:** "Let's move on to the top piece". 1.0.0.3 (the badge) isn't deployed yet; it goes out with the tee's first build, or when the user asks.

## 20. Stage 3e: the tee's model (2026-11-24, approved and saved)

`tools/create_y2k_tee.py` (one minute), review sheet `stage3e-tee.png`, numbers in `stage3e-tee.json`.
Approved by the user on 2026-11-24 ("this looks good to me") and saved (backup `y2k-pre-tee.blend`).

- **Cut like the garment:** one connected shell; front, back and sleeves share their vertices along the shoulder, side and armhole seams (the UV cuts
  go there), a 16 mm neckband on the neckline. Left half built and mirrored; only the hem's waves differ from side to side.
- **Shape:** each panel starts on the body, then the shell is relaxed as a membrane under tension over a smooth copy of the body (cubic PN triangles,
  facets faired). It stays 4 mm off [4-7 mm rule] and bridges: chest, back and sleeves with a 75 mm span [mine], from under the bust to the hem nearly
  straight. Valley between the breasts 17 mm at z 1.38, her own is 37 [measured]; sheet: shallower still, but her form should show.
- **Heights** [sheet 1.294 / 1.265 / 1.253, moved down by the bust apex's difference, 1.390 - 1.369]: hem 1.273 front, 1.246 sides, 1.234 back;
  14 mm off her belly, 9 at the sides and back. Opening 142 mm wide [sheet], front edge z 1.5195, 14 mm lower than the sheet's drop gives,
  because her throat starts at 1.53 [mine]. Armhole from x 142 (top) to 150 mm. Sleeve about 105 mm over the deltoid [tile 107], 6 mm off the arm.
- **Bust:** her breast comes to a corner at the nipple; rounded by a 12 mm blur that gives back what it took off except the corner, so the cloth stands
  about 7-8 mm off there. **The user asked for "a very ever so slight" outline of the nipples:** a 1.6 mm rise 8 mm across (amount mine), grid drawn
  closer there so it is smooth. Shows in raking light.
- **Lettuce hem:** 20 waves round 694 mm (33 mm median, 20-53), +-3.0 mm up and down and +-2.6 mm in and out, gone 15 mm above the edge, a 2.8 mm bead
  [tile: 30-41 mm, 5-8 mm notch to lobe, 2.5-3 mm rim, smooth above].
- **Edges:** neckband stands 0.9 mm up from its seam and is turned over with a facing; sleeve hems turned, 11 mm facing inside.
- **Numbers:** 39,520 triangles, 20,656 vertices (the whole outfit 238,004). 0 self crossings, 0 with the jeans, 0 with the body and head B's neck; least clearance
  2.3 mm over the faces (the neckband's facing), cloth 3.3 mm or more.
- **Left to the textures:** the knit, seams and stitch rows, the sheet's pulls between the breasts and from the armholes, the V at the back neck.
- **Badge:** none on the tee [user, 2026-11-24: "no badge on the tee"].

## 21. Stage 4: the tee's weights (2026-11-24, approved and saved)

`tools/skin_y2k_tee.py` (5 s), checked by `tools/check_y2k_tee_poses.py` (96 poses, 14 s) and `tools/render_y2k_poses.py` (now draws the tee, head B, upper-body
views and a red-light test), sheet `stage4-tee.png`, numbers in `stage4-tee-skin.json`. Approved by the user on 2026-11-24 and saved
(backup `y2k-pre-tee4.blend`). Rebuilt the same day without 672 vertices that had no faces (left over from the first neckband): positions and weights identical.

- **Method:** the tee lies on the skin, so it copies the body's weights at the nearest skin. Below z 1.43, the armpits, the panels may not read skin the upper arm moves by
  more than 0.65, the sleeves none it moves by less than 0.15; above that they read any. Mixed over 30 mm round the armhole, averaged lightly (2 passes, 4 more within
  30 mm of the underarm point, 40 where the cloth hangs free of her); the bead and facings move with the nearest cloth [numbers mine, tuned by the check].
  At most 4 influences; no arm-below-shoulder, hand or leg bones; largest weight step 0.13 (the underarm point).
- **Smoothing less was the fix.** The first weights were averaged 6 times everywhere and 60 times in the armpits. Her torso then came through the panels in 1,997 crossings
  over the 96 poses, up to 5.7 mm, and at each shoulder tip with the arms overhead it showed. Now 42, all with the arms straight forward (75 and 90 degrees), up to 3.6 mm inside the armpit.
- **Result:** her torso never comes through the tee in the game's idle, walk, run or sprint, nor in any torso pose, sit, crouch, stride, neck turn, or arms raised to 60 degrees forward or overhead.
- **The armpits fold when the arm hangs** (idle up to 314 crossings of the tee with itself, walk 357, run 210, sprint 202): her own arm presses into her side there (78 crossings of the
  body with itself in the idle). No weight setting changes that by more than a fifth. Her arm through the sleeve: up to 5.3 mm, the underside, inside the same closed armpit.
- **Does it show? No.** The covered skin was drawn as a red light in 19 poses from 7 sides (133 pictures): red only within 9 mm of an opening (sleeve, hem, neck).
- **Seen but left:** with the arms raised 60 degrees or more the cloth tucks along the back of the armhole seam, a short dark line that reads as the seam.

## 22. Stage 5: UVs for the tee (2026-11-24, approved and saved)

`tools/uv_y2k_tee.py` (12 s), sheet `stage5-tee-uv.png`, numbers `stage5-tee-uv.json`. Approved ("Proceed") and saved the same day.

- **Whole, not mirrored halves** (the plan said halves, §5.5): the sheet's folds differ from side to side, a white tee has little else to see, and the mirror line would run
  down the middle of the chest. The leotard's mirror line showed as a crease.
- **Pieces, cut as a tee is sewn:** front, back, two sleeves, the neckband with its join at the left shoulder, the rolled hem in two strips cut at the side seams. The sleeve and its turned
  hem are one piece, the neckband and its inside one piece, so no cut runs along a fold. The front and back keep the garment's vertical up the map, the sleeves the arm's direction.
- **Density:** 5,243 texels/m on a 4096 map, 2,622 if it goes down to 2048. Even to 0.86-1.08 on the front (the bust doesn't lie flat), 0.97-1.03 on the rest of the cloth. Compare: jeans 3,277 at 4096, leotard 3,640.
  Map 52% full: the front and the back stacked are as tall as the map.
- **Map size is decided at stage 6,** on one layout (16 px margins at 4096 are 8 at 2048). A 4096 set is about 67 MB of video memory, a 2048 set 17 [doc]. I'd use 4096: the plan's 3,500 can't be met whole at 2048 [mine].
- **Gate:** overlaps 0, flipped or folded triangles 0, empty faces 0, outside the map 0, stretched islands none; `check_garment` 0 FAIL (warnings: the object's name, and the facings facing in on purpose).

## 23. Stage 6: textures for the tee (2026-11-24, approved)

`tools/texture_y2k_tee.py` (30 s at 4096), `tools/relief_y2k_tee.py` (the folds), sheet `stage6-tee.png`, numbers
`stage6-tee-texture-report.json`, sources `projects/y2k-tee/art/source/cc0-materials.md`. Maps are in `projects/y2k-tee/art/textures`.

- **Folds come from the sheet's own pictures.** Each view (the front tile, back, right, left) is laid on the model by landmarks, the sheet's light is fitted
  from the model's own normals, and what is left (the folds' shading) is integrated along the vertical light to a height. So the centre pulls under the bust, the fans at the
  armholes, the sleeve folds, the X across the back and the creases in the small of the back sit where the sheet shows them. Heights p1/p99 -0.78/+0.83 mm, drawn x1.35 [mine]. A
  fine invented crinkle covers what the sheet doesn't show. Folds fade to nothing at the hem, the neckband, the sleeve hems and the seams.
- **Cloth:** Poly Haven cotton_jersey (CC0), its wales running up the tee, 1.4 mm loops (twice the scan's) so the knit survives at the game's distance [mine], tilt 4.5 degrees.
- **Drawn parts:** overlock thread round the rolled hem (1.5 mm pitch), 1.9 mm rib on the neckband, a topstitch row under it, twin rows on the sleeve hems (7.8 and 10.4 mm in),
  raised armhole seams, shoulder and side seams, the V at the back of the neck (48 x 27 mm, read off the sheet).
- **Colour:** one dye channel, `Cloth_Secondary` (the soles' channel), so one dye changes the tee and the sneakers' soles. The default is solved to the sheet's white,
  (230, 229, 233), as it reaches the game (handbook, BM is linear).
- **Map size:** 4096, the user's pick ("keep 4096"); the comparison is the sheet's last row. Up close the knit, the stitching and the overlock thread are crisp, and 2048 blurs them. At the game's normal
  distance they look the same. The four built maps are 67.1 MB with their mips [measured], against about 17 at 2048.
- **Masks:** Underwear_Bra and Nipple Covers hidden; the clear block is 160 px at 4096.
- **Gate:** 0 height steps without stitching at both sizes; 0 undyed texels; mean tilt 6.3 degrees (front and back), 6.6 (sleeves), 10.6 (neckband); roughness mean 0.80.
- **Known:** the armhole fans are a little straighter than the sheet's.

## 24. Stage 7: the tee's export, and build 1.0.0.4 (2026-11-24, deployed)

`tools/export_y2k.py -- --item tee` writes `projects/y2k-tee/art/mesh/HUM_F.glb`; report `projects/y2k-tee/review/export-check.json`. The workbench is unchanged.

- **One mesh,** `HUM_F_ARM_Y2KTee_Body`: 39,520 triangles, 20,632 vertices as exported, 16-bit indices. Laid out whole, so no triangle may be wound against its side (0 are), and none is folded.
- **Gate:** `check_garment` 0 FAIL, 16 OK, 1 WARN; crossings at rest 0.
- **The warning:** 1,733 faces face toward the body: the neckband's and sleeves' turned-in insides and the hem's underside, on purpose (§22).
- **Through Divine to GR2 and back** [measured]: positions exact, weights within 0.003, normals within 1.5 degrees, triangle order kept, UVs half floats (at most 1 texel at 4096). Same as the jeans, which look
  right in game. The tangents read back turned by 90 degrees with the other handedness, as on the jeans (handbook: LSLib's reader).
- **Build:** `projects/y2k` now lists the tee and the jeans, all three manifests at 1.0.0.4; pak 52 MB. Read back: version 1.0.0.4, template and handles unchanged, race map has HUM_F's entry, shader
  `CHAR_BASE_AlphaTest_2S`, `Cloth_Secondary` default (0.8617, 0.8532, 0.8873) with its preset, masks Underwear_Bra and Nipple Covers, BM BC3 sRGB, NM DXT5, PM and MSK DXT1, all 4096 with 13 mips.
- **Deployed 2026-11-24** (the user: "BG3 is closed, go ahead and deploy it"), with the Natural 20 badge (1.0.0.3 was never deployed). The installed pak matches the build; one entry for the module, at 1.0.0.4; 39 other entries kept.
- **In game (2026-11-24):** the user, after the list below: "I don't see a damn thing wrong with any of it. Looks great." Then, retracted the same day: "I think the tee's texture looks a little on the rough side." The tee's surface is open again; the jeans, sneakers and badge stand. The brightness A/B wasn't answered separately.
- **To check in game:** the tee on the character (the crude tee passed in 1.0.0.1), the bra and nipple masks, walking and running, the dye on tee and soles together, the close-up in a dialogue, the badge's reading direction,
  and the A/B of `game-brightness.png`.

## 25. The tee's surface, softer: 1.0.0.5 (2026-11-24, deployed)

The user, after 1.0.0.4: "I don't see a damn thing wrong with any of it. Looks great.", then "actually I retract that... I think the tee's texture looks a little on the rough side. is this a setting? or
should we possibly look for a different texture for the tee?" It is a setting: the knit, the fine crinkle and the fold gain in `tools/texture_y2k_tee.py`. The jeans, sneakers and badge were not questioned.

- **Where it was rough** [measured, `temp/y2k/bands.py`, normal map tilt by width]: 3-8 mm 1.92 degrees and 8-20 mm 2.51 on the tee's front, against 1.18 and 0.53 on the Aerobics leotard the user liked
  (1.0.0.8). Below 3 mm the tee is no coarser (1.36/2.53/1.77 against 1.08/2.68/3.01). So the crumpling, not the scan.
- **Options** in `tee-smoothness.png`: A 1.0.0.4; B crinkle 0.03 and folds 1.0; C = B with knit x1.5 at 3 degrees; D C with crinkle 0.02, folds 0.8, knit tilt 2; E C with roughness 0.65. The user: "C".
- **C now the defaults:** knit 1.5 (1.0 mm loops, 5.4 texels), tilt 3.0, folds 1.0, crinkle 0.03. Mean tilt 4.28 degrees on the front (6.28 before), 4.24 back, 4.7 sleeves, 10.5 neckband; 0 height steps.
- **Build 1.0.0.5:** the tee's BM, NM and PM changed, the version, nothing else: every other file's text is identical to 1.0.0.4's. Deployed with BG3 closed; the installed pak matches the build,
  one entry at 1.0.0.5. In-game check pending.
- **Still open if C reads rough in game:** D.

## 26. Sunglasses and waist chain: plan (2026-11-24, agreed: "real see-through lenses, everything else is fine, go ahead")

The user, after 1.0.0.5: "it still has this odd leathery look to it but I'm not going to worry about it. I'd like to move on and in fact I changed my mind and would like to model the
sunglasses + belly chain as a underwear item". Both sit on the sheet's detail tiles ("Sunglasses", "Waist Chain"); hoop earrings and the thin neck line on the sheet are not asked for.

### 26.1 What the sheet shows [sheet, estimate; 1 px = 0.93 mm in the face tile, from an interpupil distance of 68 px against 62.4 mm on the median head]

- **Sunglasses:** small oval wire frames on the nose, dark metal wire (about 1.7 mm thick), a thin bridge wire (about 19 mm between the lenses), small nose pads, round hinge ends in lighter metal, straight wire temples that
  run back over the ears. Lenses about 50 x 35 mm, tinted brown: the eyes show faintly through them.
- **Waist chain:** a thin gold rope chain (about 2.3 mm, against the 17 mm jeans button) in one closed loop over the hips: about 30 mm above the jeans' waistband at the front (below the navel) and 40 mm at the sides, a 50 mm dip
  between the sides and the middle. It shows across the back too.

### 26.2 What I measured

- **Heads:** 31 female heads wear HUM_F's fit (the same 31 as the sweatbands). Relative to the eyeball's front, median and spread over the heads (`temp/y2k/heads_glasses.py`): eye height 1717.4 mm, spread 6.8; eye front depth spread 8.5;
  interpupil 62.4, spread 8.8; nose bridge 11.5 mm in front of the eyes, spread 9.4; brow ridge 8.1 in front, spread 9.3; lashes 8.5 in front, spread 2.9; head width at the temples 138.8, spread 8.0 (the sheet's frame is
  about 139 wide); ear tops 5-35 mm above the eye line (elf ears are the high ones). Vertical eye line and width fit the sheet's frame.
- **The fit can only be one per body:** the game has one visual for HUM_F, whatever head is chosen. A lens plane 16 mm in front of the median eye clears the lashes on all 31 heads by 2.7 mm and the brows by 1.8, and stands 11-20 mm in front of the eyes
  (14 mm leaves 0.7 mm to the lashes). The nose line runs 0.6 mm in front of that plane on the longest nose and up to 8.0 mm behind it on the flattest, so nose pads rest on some heads and stand off on others. Larian's own monocle is one mesh per body too.
- **Larian's glass** [measured]: the vanilla monocle (HUM_M, HUM_MS, DWR_M, GTY_M) has its lens as its own mesh, 49 vertices, rigid to Head_M, on `Public/Shared/Assets/Materials/Base/Base_Glass_Simple.lsf` (MaterialType 27; textures
  basecolor with alpha, normalmap, physicalmap; `GlassFresnel`, `Reflectance`, `ColorMultiplier`). Its base colour is (176, 170, 166) with alpha 112 of 255 (51-192): so vanilla draws a real tinted lens with
  graded alpha on a character. The shader file says `IsDiscardingPixels` (and `BlendStateID` 0), so whether the alpha is blended or dithered can't be read from the files: the test build shows it. Not dyeable: a colour multiplier on the material only.

### 26.3 Plan, with my defaults

| | Default | Source |
|---|---|---|
| Item | one Underwear-slot item, "Sunglasses and Waist Chain", in the Y2K bundle | the user |
| Slot | `--kind underwear` as the sweatbands: draws only itself, and the character's own underwear comes off while worn (`keep_parent_visuals` off) | [doc], Aerobics |
| Bodies | HUM_F | [agreed] as the tee and jeans |
| Lens | **real brown glass**: its own mesh, its own material (`Base_Glass_Simple`), a small 512 set with alpha about 0.65, darker at the top; needs builder work (a second material per item, with tests) and a test build first | [mine], vanilla precedent |
| Lens, fallback | opaque dark brown lens on the item's own material, if the glass fails | [mine] |
| Frame | wire tubes (1.6 mm), hinge ends, nose pads, temples; gunmetal, `Metal_Primary` (the jeans' hardware channel, one dye for all) | [sheet], [agreed dye rule] |
| Chain | rope of two twisted strands, 2.4 mm, about 0.95 m round; gold, `Metal_Secondary`; laid on the body and weighted like the skin under it | [sheet], [mine] |
| Fit | glasses rigid to Head_M on the median of the 31 heads; chain: skin beneath, smoothed along its length | §26.2 |
| Map | one 1024 set for frame and chain (2,300 texels/m on the chain), 512 for the lens | [mine] |
| Masks | none | [mine] |
| Wearing it alone | no underwear, as the sweatbands (the user's call there) | [agreed] |
| Triangles | chain the larger part, about 10k; glasses about 4k | [mine] |

### 26.4 Order

1. Builder: a second material for lens meshes, with unit tests, and the crude test build to see the glass on the head. 2. Model (stage 3), review. 3. Skin, UVs, textures, export, each with a review, as before.

**To agree:** real glass or opaque lenses; the item's name; HUM_F only.

### 26.5 The tee's look

The user also said they may look for another texture. The scan is Poly Haven Cotton Jersey (only its height; the knit is about 0.02 mm either way). What the bigger bumps are made of is measured in §25: the folds read from the sheet and the fine
crinkle, not the scan. Candidates must be CC0 (Poly Haven, ambientCG), with a height or normal map and a known tile size.

### 26.6 Builder and test build 1.0.0.6 (2026-11-24, deployed with the user's "Go ahead", user's report below)

- **Builder:** `glass_suffix` in `art/material.json` (`docs/windows-workflow.md`). The meshes whose names end in it take a second material resource that copies the vanilla monocle's (`Base_Glass_Simple`, MaterialType 27, its parameters and
  their off switches) with their own `Glass_BM/NM/PM`. Nothing else about an item changes: the tee's and jeans' files in 1.0.0.6 have the same text as the installed 1.0.0.5. 82 unit tests and the smoke test pass; the built pak reads back with the lens on
  the glass material and the frame and chain on the item's.
- **Project:** `projects/y2k-accessories` (module `Y2KAccessories`), third in the bundle.
- **Crude test item** (`tools/create_y2k_accessories_test.py`): plain frames, a plain 2.4 mm tube for a chain, flat maps; 9,200 triangles. The two lenses differ on purpose: the wearer's left is one sheet at alpha 0.65 (roughness 0.15), the wearer's right has a back sheet and runs from 0.90 at the top to 0.30 at the bottom (roughness 0.5).
- **Corrections to §26.1** [measured]: the chain is 688 mm round, not 0.95 m (my estimate took the hips' girth, not the waist's). The sheet's eyes sit in the upper third of the lens: the lens centre is about 9 mm under the pupils, the bridge wire 4 mm under them, at 0.206 mm a pixel in the face tile.
- **The user, in game:** "I honsetly could not see a difference between the two lens. The glasses, structurally, look good. but they are sitting off the character's face. ... Also be careful with the belly chain. it looks good, but I can see some kinks as it follows the contours of the body." So the item loads, the slot works with the tee and jeans, and both pieces draw where they should. Asked again, the user said "The lenses were transparent, but dark". So the glass blends, as read from the shader. Not answered one by one: the other points below.
- **To look at in game:** is the glass see-through, and blended or dotted; do the eyes show at 0.65; does the left lens vanish from behind; do the tee, jeans and character's underwear behave with the item in the Underwear slot; do the glasses sit on the nose on your character and on a head of another shape; does the chain show between hem and waistband and stay on the skin when she moves.

## 27. Stage 3: the accessories' model (2026-11-24, approved and saved, backup y2k-pre-3acc.blend)

Built by `tools/create_y2k_accessories.py` on the 31 heads' depth maps (`tools/measure_y2k_heads.py`). Sheet: `projects/y2k-accessories/review/stage3-model.png`.

### 27.1 What the user's report meant
- **Off the face.** [measured] The test's lens plane was a fixed 16 mm in front of the eyes, its nose pads stood free, and its arms ended in the air before the ears. The model stands 13.0 mm from eye to lens on the median head (7.9 to 16.6 over the 31), wraps 9 degrees, leans 8, has pads on the nose's sides and arms that go over the ear's root and 18 mm down behind it.
- **Kinks.** The test's tube took each vertex's weights from the nearest skin, and its line was the body's own outline. Two causes, two fixes: the line (here) and the weights (stage 4: one weight set a ring, smoothed along the chain).

### 27.2 The glasses
- Oval rims 50.2 x 32.2 mm (superellipse power 2.12) on 35.0 mm centres, 9 mm under the pupils [sheet]; wire 1.7 mm; one arched bridge 2 mm under the pupils with solder joints; two-knob end pieces; wire arms 1.5 mm with a 2.3 mm sleeve on the hook; a front and a back lens sheet (the glass shader culls back faces).
- Over the 31 heads (min, 10%, 25%, median, mm; plus = clear of the skin): rims -0.8, 0.0, 1.6, 3.1; lenses 0.9, 2.2, 3.5, 4.9; bridge over the ridge -2.5, 0.1, 1.5, 2.3; pads -3.3, -2.3, -1.5, -1.0 (they press in, as pads do); arm over the side of the head -1.7, -1.0, 0.0, 0.7. Tightest: Human C (cheeks), Tiefling B and Human J (nose), Elf D and E (temples).
- So one pair fits every head; on the ones with the biggest nose or cheeks parts sink up to 3 mm, and on the smallest the pads stand up to 2 mm off.

### 27.3 The chain
- A closed two-strand rope: 12 sides, one twist each 8 mm, 3.2 mm thick [sheet: about 3 mm, diagonals every 4-6 mm], 689 mm round, 86 twists, 16,512 triangles. Six ropes were compared; 8 sides reads as beads.
- The line: four harmonics of the angle from the front for its height (even on both sides, flat behind), then the skin's outline made convex (a taut chain bridges the spine's hollow, 4.5 mm at most) and smoothed over 16 mm of its length. Gap to the skin 0.13 to 4.5 mm, median 1.1; it bends 1.08 degrees a mm at most [measured], half that at the median.

### 27.4 Counts
- 25,396 triangles: frame 7,876, lenses 1,008, chain 16,512. No crossings between pieces, none in the chain or lenses; the frame's 668 are where its wires are joined (rim to bridge, knob, pad arm), on purpose.
- The user: "The lenses were transparent, but dark. Go ahead with stage 4. Try 80%": the lenses' BM alpha will be 0.80 [agreed].

## 28. Stage 4: the accessories' weights (2026-11-24, approved and saved, backup y2k-pre-4acc.blend)

Built by `tools/skin_y2k_accessories.py`; tested by `tools/check_y2k_accessories_poses.py` in 92 poses (rest, check_garment's eight, the body poses, idle, walk, run, sprint every 0.1 s).

- **Glasses:** every vertex Head_M 1.0, as Larian's monocle.
- **Chain:** one weight set a ring of 12 vertices, copied from the torso's skin under the ring's centre, averaged along the chain with a Gaussian of 20 mm [mine]. Bones Spine1 0.64, Spine2 0.27, Root 0.09. The largest step from ring to ring is 0.0045.

| [measured over the 92 poses] | test build's chain | real chain |
| --- | --- | --- |
| turns at most, degrees a mm (windows of 8 mm) at rest | 2.81 | 0.46 |
| turns at most in any pose | 2.90 | 0.47 |
| departure from its own 30 mm average | 1.02 mm | 0.28 mm |
| least gap to the skin | 0.0 mm | -0.2 mm (spine forward 25) |
| rings with their centre under the skin | 0 | 0 |

- So the test's kinks were in the line itself: the new chain is six times smoother, and its weights add nothing. Without the averaging it still bends to 0.90 (pelvis tilt).
- It crosses nothing: jeans, tee, arms, hands, itself, in all 92 poses.
- Segments stretch 0.82 to 1.24 at most, in sprint (spine twist); it doesn't show on a 1 mm segment.

## 29. Stage 5: UVs for the accessories (2026-11-24, approved and saved, backup y2k-pre-5acc.blend)

Laid out by `tools/uv_y2k_accessories.py` straight from the model's own grids, with no unwrapping: every pipe is a strip (length along u, the circumference along v, each ring as wide as it is round), the caps and the pads' faces are discs. Sheet: `projects/y2k-accessories/review/stage5-uv.png`.

- **Map:** 1024 [mine], 14 texels a millimetre [measured: 13.3-14.0 in every group but the caps and the 0.8 mm pad wires], 32% filled; the left half is laid out and the right shares it. The wires are 1.5 to 3.4 mm thick, so 65 to 130 texels around.
- **The chain repeats:** its first two twists (16 rings, 16 mm) are every other two, 43 times. 86 twists divide by two, so it closes without a seam.
- **Lenses:** the glass set's own map, 512 [mine, 10 texels a mm]; front and back sheets and both lenses share one ellipse, planar.
- **Gate:** overlaps, zero-area faces, flipped triangles, loops outside the map, winding against its side: all 0. The pad wires' island is uneven (0.75 to 2.07 of its density), on bends of a 0.8 mm wire: it doesn't show.

## 30. Stage 6: the accessories' textures (2026-11-24, approved)

`tools/texture_y2k_accessories.py`; sheet `projects/y2k-accessories/review/stage6-texture.png`, numbers `stage6-texture.json`.

### 30.1 Two corrections to the model, found here (saved; backup of the state before them: y2k-pre-6acc.blend)
- **The chain's triangles.** [measured] The AO bake came out dark on the strands' crowns. Each quad of a twisted tube is drawn as two triangles; split from corner to corner one way the diagonal lies on the surface (0.02 mm), the other way it cuts up to
  0.23 mm into the crown of a 1.6 mm rope. Blender had split all 8,256 the wrong way. The faces now start at the next corner, which turns the diagonal. Vertices, weights, UVs and triangle count are the same (compared corner by corner with the backup); AO
  over the crown went from 0.82 to 1.00.
- **The lens's seat.** The lens ended 0.05 mm short of the wire, so no piece crossed another, and in close renders a light line of skin showed all round it. Its edge now ends 0.30 mm inside the wire's middle [mine], as a lens sits in a groove. Lenses and frame
  cross 926 times there, on purpose; the export gate has to allow it, like the frame's 668 joints. The lens inside the rim keeps its surface; only the edge moved. Counting that edge, the lens is now -0.2 mm on the tightest head (0.9 before), where the wire around it is -0.8.

### 30.2 The maps
- **Set:** 1024 BM, NM, PM, MSK for frame and chain; 512 Glass_BM, NM, PM for the lenses. No scans and no download: all drawn from the model.
- **Frame:** dark gunmetal, reflectance (0.145, 0.128, 0.120) linear [mine, by eye to the sheet], metal 1, roughness 0.24-0.34 with a little unevenness; knobs three times as bright and smoother (0.16); AO at the joints. Pads and arm sleeves dark plastic. One channel,
  **Metal_Primary**: tone 0.34 on the frame, 1.0 on the knobs, so a dye tints the frame dark and the knobs full.
- **Chain:** gold (0.86, 0.62, 0.30) linear, as in the test build, roughness 0.24-0.29, **Metal_Secondary**. The maps add the wire links across each strand (0.8 mm apart, 0.055 mm high [mine]) and darken the grooves with the baked AO, averaged by place across the strand so
  the 16 mm strip repeats without a seam.
- **Lenses:** alpha 0.80 [agreed], roughness 0.12, a slightly darker edge. The tint went from the test's (0.105, 0.058, 0.030) to **(0.070, 0.024, 0.011)** linear: through-the-lens colour over the skin beside it is 0.28, 0.20, 0.15 on the sheet [measured], and at 80% solid over mid-tone skin
  the new tint gives 0.28, 0.23, 0.21, the old one 0.34, 0.33, 0.29.
- The renders' lens casts no shadow, as blended glass doesn't; whether the game's does is for the game to show.

## 31. Stage 7: the accessories' export, and build 1.0.0.7 (2026-11-24, deployed: chain passed, glasses not attached)

`tools/export_y2k.py -- --item accessories` writes `projects/y2k-accessories/art/mesh/HUM_F.glb`; reports `projects/y2k-accessories/review/export-check*.json`. The workbench is unchanged (backup y2k-pre-7acc.blend).

- **Three meshes:** `_Body` the frame (7,876 triangles, 4,644 vertices as exported), `_Chain` (16,512; 9,503), `_Lens` (1,008; 580). 25,396 triangles; none wound against its side, none folded.
- **Crossings by design:** the export now takes the numbers the model script counted (`stage3-model.json`): 668 within the frame (its joints) and 926 between frame and lenses (the lens's seat), and refuses any other number or pair.
- **Gate:** `check_garment` 0 FAIL on chain and lens; the frame's one FAIL, 326 faces crossing, is its joints, and is written down as a warning "by design". The other warnings: the meshes' names (the docs' `_Body` pattern), UVs shared
  by the halves and by the chain's repeats, and the chain's 3,658 faces that face the skin, as the underside of a round rope does.
- **Through Divine to GR2 and back** [measured]: positions exact, triangle order kept, weights within 0.003, normals within 1.5 degrees; the tangents read back as on the jeans and tee.
- **Build:** all four manifests 1.0.0.7. Against the installed 1.0.0.6: the same 35 files; only the accessories' mesh, maps, default colours, texture sizes and bounds and the version differ. Glass_BM reads back at alpha 204 (0.80) everywhere. 82 unit tests pass.
- **Deployed 2026-11-24** with BG3 closed, on the user's yes. The installed pak matches the build; one entry for the module, at 1.0.0.7; 39 other entries kept.
- **To check in game:** the lens colour and how much of the eyes shows; whether the lens throws a shadow on the face; the frame's gunmetal and bright knobs; the chain's line when she walks, sits and bends (no kinks); the chain between tee and waistband; the glasses on the user's character's nose and ears;
  a dye on the item (frame and chain in separate channels); the item alone, and with the tee and jeans.
- **In game (the user, 2026-11-24):** "the chain looks great though. no problems there". The glasses: "still sitting far off from the face", then "the glasses don't seem like they are "attached" to the head. they are floating and do not move with animations. so I think there's something incorrect with
  how they are mounted? just a guess". The guess was right (section 32). Their screenshot shows the lens brown and see-through (the eyebrow reads through it), the frame dark with lighter knobs, and the glasses about 3 cm too high. Lens colour, metals and dye were not commented on.

## 32. The glasses follow the head: build 1.0.0.8 (2026-11-24, deployed, passed in game)

- **Cause** [measured, GR2s read with LSLib]: Divine's glTF import writes a mesh whose vertices all follow one bone without bone weights, and with mesh flags 0, neither Skinned (16) nor Rigid (32). 1.0.0.7's frame and lenses: one binding (Head_M), no weights, flags 0. The chain, with four bones: weights, flags 16.
  Larian's monocle has one binding and no weights too, but flags 40, Rigid among them. The studied one-bone mod pieces (qmdrss's circlet, the Witching Hour hat) carry weights and flags 16. So the game drew the glasses at their rest place and never moved them. 1.0.0.6's glasses "off the face" were the same fault; I had put it down to the crude model.
- **Fix:** frame and chain are one mesh (five bones), as the Aerobics headband is one mesh with its wristbands, which is proven in game. The lenses need a mesh of their own for the glass, so one vertex of theirs, at the bottom of the rim and 0.46 mm inside the wire, takes 2/255 of Neck_M's weight
  (`tools/skin_y2k_accessories.py`, backup y2k-pre-8acc.blend). In the game's loops and the synthetic poses it strays at most 0.53 mm from where the head alone would put it (sprint), so it stays in the wire.
- **Builder:** refuses a converted mesh that follows a single bone and isn't Rigid (`bg3outfits/assets.py`, `check_bound`). It refused 1.0.0.7's mesh. 83 unit tests and the smoke test pass.
- **Read back** [measured]: both meshes have weights and flags 16; frame and chain five bindings, 14,147 vertices; lenses two, 580 vertices, one with a second bone (253 and 2). Weights add up to 255 everywhere.
- **Build:** two meshes instead of three, 25,396 triangles as before; crossings by design as before (668, 926). Against the installed 1.0.0.7: the same 35 files; only the accessories' GR2, its visual's object list, the tee's BM, NM and PM (section 33) and the version differ.
- **Deployed 2026-11-24** with BG3 closed, on the user's yes. The installed pak matches the build; one entry for the module, at 1.0.0.8; 39 other entries kept.
- **In game (the user, 2026-11-24):** "The glasses and chain are perfect. Well done."

## 33. Fabric060 for the tee? No: the jersey at x3, in 1.0.0.8 (2026-11-24, deployed: "too rough looking")

The user's download, ambientCG Fabric 060 (4K JPG, unpacked to `reference/cc0/ambientcg_Fabric060/`, ignored by Git). Sheet: `tee-fabric060.png`; trial script `temp/y2k/f060/texture_tee_f060.py`.

- **What it is** [doc, its page; measured]: a procedural twill weave, 256 diagonal ribs across the tile, with loose white fibres in the colour map. Its page gives no size; drawn at 400 mm a tile [mine], 1.1 mm from rib to rib. A tee is a jersey knit; a twill is denim's weave, and the jeans under it are denim.
- **At the game's distance it changes little** [measured on the normal map, box-filtered to 0.76 mm a pixel]: weave 1.38 degrees against the jersey's 1.27 now, and the folds (over 3 mm) 2.7 in both. At twice the size the weave is 2.15, but it reads as white denim up close, and the fibres as faint loops.
- **My option, 4 on the sheet:** the same jersey at x3 (loops 2.1 mm) at 4.5 degrees, folds x0.8, no fine crinkle, roughness 0.92: weave 2.57, folds 2.62. Smooth cloth with soft folds and no weave is what leather looks like [my reading]; the leotard read as plastic for the same reason and x3 cured it (`texturing.md`).
  1.0.0.4's crumpling was what read rough (section 25), and that is gone here; but its loops are larger than 1.0.0.4's, so it is for the game to say.
- **The user: "yes to both, go ahead and deploy it".** Option 4's values are `tools/texture_y2k_tee.py`'s defaults now: knit 3.0 (2.07 mm loops, 10.9 texels), tilt 4.5, folds 0.8, crinkle 0, roughness 0.92. Mean tilt 5.60 front, 5.42 back, 5.99 sleeves; 0 height steps; same default colour. The previews are byte for byte option 4's.
- **In game (the user, 2026-11-24):** "I'm still not liking the tee texture. It's too rough looking". The reading above (too little weave) was wrong; section 34 has the cause.

## 34. The tee's leather grain was the cotton scan: 1.0.0.9, option A (2026-11-24, deployed, "A looks good")

- **Evidence:** the user's screenshot of 1.0.0.7 at full size (`temp/y2k/ig_tee2.png`, about 0.45 mm a pixel [measured off the tee]). Along the edge of the shadow under the bust the cloth has irregular, worm-like bumps 2-4 mm long: leather grain. The knit's own loops show beside them as a faint regular grid.
- **Reproduced** in Blender with one hard light whose shadow edge crosses the bust (`temp/y2k/f060/term.py`). Layer by layer: without the folds the bumps stay, without the knit they go. So they are the jersey scan's uneven yarn (slubs 1.3-2.6 mm long at real size), and enlarging the scan enlarged them: x2 in 1.0.0.4 ("a little on the rough side"), x1.5 in 1.0.0.5 ("leathery"), x3 in 1.0.0.8 ("too rough").
- **Not the cause** [measured, built DDS decoded mip by mip, `temp/y2k/f060/bcerr.py`]: BC3 adds 0.5-0.7 degrees rms to the up-down slope, spread evenly; drawn from the DDS's own mip the cloth looks the same.
- **A second fault:** the folds read off the sheet carry its picture noise as bumps of 3-8 mm (1.46 degrees; 0.74 without the folds).
- **Fix in `tools/texture_y2k_tee.py`:** the scan is gone; the knit is drawn, every stitch alike (`tl.v_stitches`), `--knit=<wale mm>` and `--knit-tilt=<deg>`; the folds are blurred by 1.6 mm (`--fold-min`), which removes what is narrower than a fold. No fine crinkle. Roughness stays 0.92. The tee now needs no download.
- **Candidates**, sheet `tee-smooth2.png`: A wale 1.3 mm at 3.5 degrees, folds 0.8 (my pick: a regular knit is just visible, so the cloth doesn't go plastic); B wale 1.0 mm at 1.5 degrees, folds 0.55. Tilt at 1.2-3 mm 0.66 degrees in both (seams and hems only), against 2.48 in 1.0.0.8 and 1.0 in 1.0.0.5; 0 height steps.
- **The user: "Let's try A first".** A's values are `tools/texture_y2k_tee.py`'s defaults; the maps are byte for byte the candidate's. Build 1.0.0.9 against the installed 1.0.0.8: the same 35 files; only the tee's BM, NM and PM, its default colour (by 0.0004) and the version differ.
- **Deployed 2026-11-24** with BG3 closed. The installed pak matches the build; one entry for the module, at 1.0.0.9; 39 other entries kept. 1.0.0.8's tee maps are in `temp/y2k/tee-1008`.
- **In game (the user, 2026-11-24):** "I think A looks good. If we could add just a touch of roughness that might be perfect but this is good enough if you don't think it's worth tweaking further".

## 35. A touch more knit: 1.0.0.10, A+, then 1.0.0.11, A++ (2026-11-24, in game: "keep A++")

- Sheet `tee-touch.png`: 1.0.0.8, A, A+ (wale 1.6 mm at 4.0 degrees), A++ (1.6 mm at 5.0). Weave left at 0.38 mm a pixel [measured]: A 1.92, A+ 2.29, A++ 2.78 degrees; 1.0.0.8 2.98. At 0.76: 0.94, 1.11, 1.31; 1.0.0.8 2.57.
- A+ is my pick for "just a touch": the game's shadow edge has more contrast than my render's, so the step shows more there. 0 height steps (a tilt of 5.0 on 1.3 mm wales had one, on the neckband's inside).
- Built as 1.0.0.10; against the installed 1.0.0.9 only the tee's BM and NM and the version differ. 1.0.0.9's tee maps are in `temp/y2k/tee-1009` (`--knit=1.3 --knit-tilt=3.5`).

- **Deployed 2026-11-24** with BG3 closed, on the user's "let's try A+". The installed pak matches the build; one entry for the module, at 1.0.0.10; 39 other entries kept.

- **1.0.0.11, A++ (2026-11-24):** the user, after A+: "Let's try A++" (nothing said about A+ itself). Wale 1.6 mm at 5.0 degrees, now the script's default; the maps are byte for byte the candidate's, 0 height steps. Against the installed 1.0.0.10 only the tee's NM and the version differ.
  Deployed with BG3 closed; the installed pak matches the build; one entry for the module, at 1.0.0.11; 39 other entries kept. 1.0.0.10's tee maps are in `temp/y2k/tee-1010` (`--knit=1.6 --knit-tilt=4.0`).

- **In game (the user, 2026-11-24):** "keep A++ and move on to the release work". All three items are accepted: the jeans and sneakers (section 19), the sunglasses and chain (section 32), the tee here.

## 36. Icon brief (2026-11-24, written; the icons are the user's to make)

- **Container icon, the user:** "I'm thinking a purse", then a photo of a pink-and-white faux-fur handbag: "something like this without the Hello Kitty Emblem. Perhaps something more Baldur's Gate'ish like a mindflayer head?". Of four sketches (`purse-sketch.png`) the user picked "The first one (1)": half white fur, deep purple head, no robe collar; on its octopus look: "nah it's fine (octopus)".
- **Brief:** `projects/y2k/icon-brief.md`. Three item icons and the purse; save paths, prompts, measured colours (the previews as built), checks.
- **References:** `projects/y2k-*/review/icon-reference.png` (`tools/render_y2k_icon_refs.py`, on the new library `iconref.py`), `projects/y2k/review/purse-layout.png` and `purse-emblem.png` (`tools/draw_y2k_purse.py`, drawn from shapes). Not attached: the turnaround sheet (a person), the user's purse photo (a brand's character).
- **Mine, changed from sketch 1:** hearts upright, plain pink behind the emblem, a dark stitched outline, a larger emblem, the tee moved to the middle against the jeans (white on white fur), the chain at the right rim.
- **Open:** the container's name "Y2K Street Purse" (my proposal, not objected to); `loot.json` at the text stage, owner `y2k-tee`.

## 37. Icons and the purse: 1.0.0.12 (2026-11-24, deployed, in-game check pending)

- **Icons, the user's four PNGs:** 1024 x 1024 RGBA, corners clear, nothing to strip (an ICC profile only), solid parts at alpha 250-254. Compared piece by piece with the items and the brief: the tee's one wavy hem, one cargo pocket a thigh, one button, the knee seams, brown oval lenses, the purse's two handles, two straps, six gems, the face's two eyes and four tentacles. No lettering or logos.
- **Container:** `projects/y2k-tee/loot.json`, "Y2K Street Purse" (my proposal, not objected to), its UUID and handles from `bg3outfits.model`; the other two items deliver none, so the chest holds one purse in place of three loose items. The items' own UUIDs, templates and handles are unchanged.
- **Bundle description:** the sunglasses and chain and the purse added, since it named neither.
- **Checked in the pak:** against the installed 1.0.0.11 only the three icons' names, the container (template, stats, treasure tables, two texts), the description and the version differ, plus 28 added files (16 loose icons, 3 sheets with index and bank, metadata, the container's two). The icons decoded from the pak: `icons-built.png`. 83 tests pass.
- **Deployed 2026-11-24** with BG3 closed, on the user's word. The installed pak matches the build; one entry for the module, at 1.0.0.12; 39 other entries kept.

## 38. Slimmer jeans? (2026-11-24, mock-ups; the user picked B, section 39)

- **The user:** "How much effort would it be to make the jeans a little less baggy? My concern is they look a bit over the top. They sort of look inflated".
- **Why they look inflated** [measured, girth of one leg's outline]: 685 mm under the crotch (z 0.85), 739 at 0.70, 804 at the knee (0.55), 826 on the calf (0.40), then gathered to 613 at 0.10. It grows 141 mm on the way down and closes at the hem: a balloon. Her calf is 376 mm. Below the knee it is also 15 mm wider and 12 mm deeper than the sheet scaled to her [mine, section 12.1].
- **Mock-ups:** the finished mesh warped (`temp/y2k/slim/slimlib.py`): at each height every point moves toward the leg by nearly the same distance, less where it is already close to the leg or the shoe, so the folds and the pockets keep their depth and their order. Hips, seat, crotch and hem stay. Topology, UVs, weights and textures are kept. Sheet `jeans-slim.png`: A 700 mm round the calf, B 640 (straight from the thigh down, my pick), C 580.
- **Checked at rest:** A and B 0 crossings in and between the jeans' pieces and with the sneakers, at least 8.2 and 7.6 mm off her leg (now 10.2). C: 112 triangle pairs with the sneakers and 8 with the cargo pockets, so it needs more work. Poses not gated yet.
- **If the user picks one:** a stage script that writes it to the workbench (backup first), the stage 4 pose gate again with her run and sprint, export, build, a sheet, deploy. The denim's weave gets narrower by the girth's change (22% on the calf in B) and the baked AO is the old shape's; look at both before deciding to bake again.

## 39. Slimmer jeans B, 1.0.0.13 (2026-11-25, deployed, passed in game)

- **The user:** "B, go ahead and build it".
- **Script:** `tools/slim_y2k_jeans.py`, run once after the UV stage; it marks the pieces and refuses a second run. The solved curve is `projects/y2k-jeans/art/source/slim.json`, the numbers `projects/y2k/review/slim-jeans.json`. Backup `reference/game/workbench/y2k-pre-slim.blend`. Topology, UVs, weights and textures unchanged: in the GLB only the jeans mesh's positions, normals and tangents differ, and the sneakers' mesh is the same.
- **Two changes to the mock-up** (both mine): the warp's curve is smooth (the mock-up's was straight between 20 mm steps, which showed faintly in the inner outline), and it dies out between z 0.165 and 0.095. Without that the cloth above the hem met the laces by 0.9 mm as the toes lift.
- **Girth of one leg** [measured]: 694 / 674 / 648 / 639 / 644 / 640 / 636 / 613 mm at z 0.80 / 0.70 / 0.60 / 0.50 / 0.40 / 0.30 / 0.20 / 0.10 (before 694 / 739 / 784 / 817 / 826 / 815 / 754 / 613). At least 7.6 mm off her leg (before 9.9) and 1.4 off the shoe (1.5). 0 crossings at rest.
- **Poses** (95, `slim-poses.json`, against the old jeans checked the same day): the walk's legs no longer cross (376 pairs, 9 mm before); the run's overlap 8.3 mm (20.4); folds through the cloth 4,067 pairs (5,046), pieces 4,744 (7,249). Worse, all in places hidden by the folded cloth or under 3 mm: the cargo pocket's wall at the back of the knee in the run (2.6 mm) and deeper in the sprint (14.1 mm, 11.7 before, with fewer pairs); the shin against the thigh's inside in the sprint (15.5 mm, 14.9).
- **Textures kept.** Weave, stitches and seams read the same in close-ups though up to 22% narrower on the calf; AO of the old shape doesn't show.
- **Build 1.0.0.13:** against the installed 1.0.0.12 only the jeans' mesh, its bounds and the version differ. 83 tests pass. Sheet `jeans-slim-built.png`.
- **Deployed** on the user's word ("BG3 is closed, go ahead and deploy it"); the installed pak matches the build.
- **Not redone:** the jeans' icon and icon reference (still fit), `stage4-poses.json` (the old shape's).

## 40. Handbag and its frame, 1.0.0.14 (2026-11-25, deployed, passed in game)

- **The user:** "can we rename the purse to "handbag"? and remove the green outline from the bag icon and replace it with something less bright. like a subtle pink or other color".
- **Name:** "Y2K Street Handbag", its text "Open this handbag to find ...", and the bundle description's "In a handbag in the Tutorial Chest". Same UUID and handles. The files keep their names (`Y2KStreetPurse.png`, `purse-*.png`, `draw_y2k_purse.py`); no player sees them.
- **The green** was not in the icon (15 greenish pixels in the PNG). The builder made every container Uncommon, and the inventory frames an Uncommon slot in green (`rarityFrame_uncommon_front/back`, Game.pak, `DataTemplates.xaml`) [measured].
- **Now:** `loot.json` `"icon_frame": "#CE84A2"` (new builder option, `docs/windows-workflow.md`, "Container frame"): no rarity, as vanilla's bags, and a thin soft dusty pink frame drawn into the sheet's cell and the controller icons. Colour, width and softness are mine. The tooltip loses the green name and the word "Uncommon".
- **The game's own frames:** Rare blue, Very Rare crimson, Legendary gold. Sheet with the built one, lilac, cream, Very Rare and none: `temp/y2k/frames/bag-frame-sheet.png` (it shows Larian's frames, so it stays out of Git).
- **Pak against the installed 1.0.0.13:** the two texts, the description, the version, the bag's two controller icons, its sheet cell, one line of `Object.txt`. 84 tests pass.
- The three items inside are still Uncommon, so their slots keep the green frame.
- **Deployed** on the user's word ("BG3 is closed, go ahead and deploy it"); the installed pak matches the build.

## 41. No rarity on the items, 1.0.0.15 (2026-11-25, deployed, passed in game)

- **The user,** on 1.0.0.14: "yes that looks perfect, the jean revision too.  also for the colored outline, I'd like the outfit items to not have a rarity so that their icons will not have a green outline."
- **Change:** `"rarity": "Common"` in the three `outfit.json`. The parents (`ARM_Camp_Body`, `ARM_Camp_Shoes`, `ARM_Underwear`) have none, and three studied mods write "Common" [measured]. No frame is drawn in its place; the handbag keeps its pink one.
- **Pak against the installed 1.0.0.14:** three lines of `Armor.txt` and the version. 84 tests pass.
- **Deployed** on the user's word ("BG3 is closed, go ahead and deploy it"); the installed pak matches the build.
- **Other outfits, the user (2026-11-25):** "yes to both": a new project's items are Common by default and every container has no rarity (builder); Derethee's and the Aerobics manifests say Common, for their next update. Neither is rebuilt or synced. Primal Furs wasn't named and stays Uncommon.
- **Thumbnail, the user:** "we'll not worry about the thumbnail -- it's close enough": no picture is redone for the slimmer jeans or the rename.

## 42. Tooltips say only what the item is, 1.0.0.16 (2026-11-25, deployed, in-game check pending)

- **The user:** "For the tooltip text, keep the description to just what the item is. don't mention body type or which slot it fits in."
- **Texts now,** under the same handles:
  - Tee: "A fitted white cropped tee with a lettuce hem."
  - Jeans: "Baggy washed grey denim cargo jeans stacked over chunky white and taupe sneakers." ("Very" dropped: they were slimmed, mine.)
  - Accessories: "Oval sunglasses with brown see-through lenses and a thin gold waist chain."
  - Handbag: "Open this handbag to find the Cropped Lettuce-Hem Tee, the Cargo Jeans and Sneakers, and the Sunglasses and Waist Chain." (contents kept, mine)
- **Not a tooltip, so unchanged:** the bundle's description (Mod Manager), which names Body Type 1. The Underwear slot is named nowhere in the mod now; the mod.io listing must say it.
- **Pak against the installed 1.0.0.15:** the four texts and the version. 85 tests pass.
- **Deployed** on the user's word; the installed pak matches the build.
- **Derethee and Aerobics, the user:** "yes to the trim": their eight texts are trimmed in source for their next update, not built. Their listings already name the bodies, and the Aerobics one the Underwear slot.

## 43. The other two outfits follow (2026-11-25, synced to the Toolkit)

- **The user:** "go ahead and take care of the Aerobics Instructor and Derethee rarity highlighting issues.  I want these all to be consistent with the new Y2K Outfit".
- **Done:** Derethee 1.1.0.25 and Aerobics 1.0.0.24 built and synced: items Common, the bags with the handbag's frame `#CE84A2` (my reading of "consistent": the same colour on all three; an own colour per bag was drawn beside it, `temp/y2k/frames/bags-sheet.png`), tooltips trimmed. Record: `docs/validation.md`.
- **Publish Local** 1.1.0.26 and 1.0.0.25 by the user, audited, profile raised (2026-11-25); in game: "all icons look right in game". mod.io: only on the user's word (Derethee's update waits for githyanki).

## 44. The Toolkit project's identity, 1.0.0.17 (2026-11-25, passed in game as 1.0.0.20)

- **The user:** "now we need to create a Toolkit project for the Y2K outfit", then "Toolkit project is created, Toolkit and BG3 are closed".
- **Adopted:** module `Y2KStreetOutfit_44f8fd07-4883-d39c-5fd3-44f6b93a9ab1` and UUID `44f8fd07-4883-d39c-5fd3-44f6b93a9ab1` (project UUID `d1316f4e-94d4-a294-4c75-21278f2ba14a`). The test builds' UUID `7176ccbc-04b7-4256-81b7-f9ced1fb0b32` is retired; never reuse it. Items, handbag, templates and handles keep theirs.
- **Mod description:** "A Y2K streetwear outfit" became "A Y2K street outfit". It was 251 characters, one over the mod.io summary's 250; now 247 (my wording).
- **Pak against the installed 1.0.0.16:** 63 files, the same apart from the name, the ID, the description and the version. No file names the old identity. 85 tests pass.
- **Synced:** 61 files and the merged `meta.lsx`; a second dry run finds all 61 matching. Record: `docs/validation.md`.
- **Publish Local 1.0.0.18** by the user, audited; the old test pak retired and its profile entry replaced (backup `projects/y2k/dist/deployment-backups/20261125-091430`). In-game check pending, on fresh Tutorial Chest items.
- **Next build** must be above 1.0.0.18, and goes through `outfit.py toolkit`, not `deploy`.

## 45. Distance versions, 1.0.0.19 (2026-11-25, Publish Local 1.0.0.20 passed in game)

- **The user:** "go ahead with the triangle count work", on my recommendation to keep the close-up meshes and add distance versions (§19.1: "Maybe keep the triangle count and create reduced versions for distance or whatever").
- **Close up stays:** 198,484 (jeans, sneakers) + 39,520 (tee) + 25,396 (glasses, chain) = 263,400 triangles, up to 6 m from the camera.
- **Versions**, whole outfit [measured]:

| from | triangles | of the close-up | strays by, 99% of the surface | at 4K, 30° lens |
| --- | --- | --- | --- | --- |
| 6 m | 71,067 | 27% | 0.54-0.62 mm | 0.36-0.42 px |
| 12 m | 35,312 | 13% | 1.1-1.5 mm | 0.37-0.50 px |
| 25 m | 22,092 | 8% | 1.2-2.2 mm | 0.20-0.36 px |

- **Where the distances come from:** 6 m is where Larian's HUM_F body switches; its clothes switch at 6-15 m and halve. 12 and 25 m, and half a pixel as the limit, are mine.
- **Checks:** at rest, walking and sprinting (phases the versions were not made with) the pictures differ from the close-up mesh by 1.0-2.4 of 255 on average at the real distance; skin crossings are fewer than the close-up mesh's own in every pose. Small flaws show only from far nearer than a version is drawn: the chain breaks into dashes and the lenses turn many-sided at the 12 m and 25 m versions, a dark fleck on the back pocket in a sprint at the 25 m version.
- **Cost:** the three GR2s grow from 6.3 to 9.8 million bytes (9.3 MB), next to 133 MB of textures in the pak, unpacked (67 MB was the jeans item alone); no texture is added.
- **Sheets:** `lods_true_size.png` (real pixels at each distance, close-up mesh beside each version) and `lods_magnifier.png` (all versions from 2.2 m). Tools: `tools/make_lods.py`, `tools/render_lods.py`, `art/lods.json` per item; builder: `assets.check_lods`.
- **The user:** "yes, go ahead and build it, Toolkit and BG3 are closed". Written with `make_lods write=1`: byte for byte the GLBs of the sheets, and the close-up meshes' data equal to before. Built as 1.0.0.19 (50.6 MB, was 47.9) and synced: 61 files match, backup `toolkit-backup/20261125-102645`. Against the last build only the three GR2s, the three visual banks and the version differ.
- **Publish Local 1.0.0.20** by the user, audited, profile entry raised (backup `projects/y2k/dist/deployment-backups/20261125-102925`).
- **In game:** "everything looks right in game" (the user, 2026-11-25), in answer to the list of the switches, the close-up look, and the handbag, icons and tooltips on fresh items. Whether the game really switches is not shown by it: versions that blend well and versions that are ignored look the same. A build with each version in its own colour would tell; not asked for.
- **Next build** must be above 1.0.0.20.

## 46. Thumbnail, 1.0.0.21 (2026-11-25, Publish Local 1.0.0.22 installed)

- **Brief:** `projects/y2k/thumbnail-brief.md`, from `docs/modio-thumbnail-template.md`. The character is the one in the user's screenshots, and the jeans panel is drawn from a fresh render of the slim jeans.
- **Image:** made by another session from the brief (`thumbnail-prompt.md`, `thumbnail-validation.md`), checked against the screenshots, the render, the icons, the manifests' names and at 320 x 180. Passed, with three small flaws.
- **Retouched:** the jeans label's second line down 9 px (its "g" touched the "S"), the title down 5 px (its "f" ran into the gold border), a faint 3 px mark on the tee smoothed. The user: "use the retouched one, Toolkit and BG3 are closed".
- **Build 1.0.0.21** (53.0 MB; was 50.6 as 1.0.0.19): against 1.0.0.19 only `mod_publish_logo.png` (new, the same bytes as `art/modio/`) and the version differ. 87 tests pass.
- **Synced:** the logo and `Projects/<Folder>/thumbnail.png` are new; a second dry run finds all 63 files matching. Backup `toolkit-backup/20261125-105418`.
- **Publish Local 1.0.0.22** by the user, audited, profile entry raised (backup `projects/y2k/dist/deployment-backups/20261125-110046`). The next build must be above 1.0.0.22.
- **Races in game (2026-11-25):** elf, half-elf, drow, tiefling and human, all fine (the user; `docs/validation.md`). That closes the plan's worry about tieflings' tails.
- **Published** by the user 2026-11-25 as 1.0.0.23 (mod.io ID 6552733), audited (`docs/validation.md`). The next build must be above 1.0.0.23.
- **Listing:** in `projects/y2k/publishing/` with the user's body-type message, 2026-11-25. Dyes confirmed by the user the same day. The character's tattoo and jewelry are vanilla (the user); the hair wasn't named.
