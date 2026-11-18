# Dorothy clothes redo: stage 1 plan

2026-11-18. Nothing is modelled until you confirm this plan. Questions are in §9, each with
the default I'd use.

Labels on numbers:
- **[measured]**: read today from files in the repo or the local extracts.
- **[agreed]**: your earlier decisions (2026-11-15 to 11-17).
- **[doc]**: from `docs/` or the skill.
- **[prelim]**: a first reading from the reference images, redone on 4× crops before modelling.
- **[mine]**: my proposal, until you confirm it.

## 1. Where we start

| | Clothes now (v1) | Boots (finished, 1.0.0.4) |
|---|---|---|
| Triangles | 16,076 [measured] | 40,801 [measured] |
| Vertices after UV splits | 12,096 [measured] | 32,374 [measured] |
| Art | one flat colour per piece, 940 texels/m | one 4096 set, 8,612 texels/m on visible leather |
| Export check | 1 FAIL: 11 folded UV triangles from the placeholder UVs | 0 FAIL |
| Reference match | read by eye from the turnaround | camera solve, 17 landmarks, RMS 11.7 px |

The redo rebuilds every clothes piece from scratch on the skill's libraries (`meshlib`,
`skinlib`, `uvlib`, `texlib`), to the boots' standard: proportions from body landmarks and
solved cameras, real construction in the mesh, one textured atlas, and dye defaults solved from
the reference colours.

**What stays [agreed]:**
- The `dorothy-outfit` project: module `DorothyOutfit`, its UUIDs, template and handles, in
  the Dorothy bundle and bag.
- Camp body (`ARM_Camp_Body`, VanityBody), no AC.
- HUM_F only.
- `CHAR_BASE_AlphaTest_2S` with `bg3-ag` normals.
- The masks (§4.6).
- Footless stockings that end in a 12 mm cuff at z 0.088, inside the boot shaft.
- The boots themselves. Out of scope: hair, hair ribbons, necklace, earrings.

## 2. What the references show

Sources:
- `dorothy-photo.png`, 690 × 1,599: the better source for front detail. The model is walking.
- `dorothy-turnaround.png`, 2,170 × 725: eight views in T-pose, plus a row of craft close-ups.
  It's the better source for shape and the back.

Counts are [prelim] and get confirmed on 4× crops (§5).

| Piece | Features | Counts | Mesh / texture |
|---|---|---|---|
| Stockings | White thigh-highs, footless in the boots. Wide welt. The turnaround's close-up shows a net/lace pattern with skin showing through, and the photo reads semi-sheer | 2 | tube and double welt: mesh. Pattern: §9 Q2 |
| Thigh ribbons | Light-blue satin band all round, just below the welt. Bow at the front-outer: knot, two loops, two notched tails reaching about 15 cm down the thigh | 2 bows, 4 loops, 4 tails | mesh |
| Garters | White elastic strap at the front, from under the frill to the welt, with a slider and a clip | 2 | mesh, slider on metal |
| Shorts | High-waisted denim: waistband, button fly, overlapping placket with a J-stitch, centre-back seam, side seams, short inseam, hem rising toward the outer thigh | 5 fly buttons (photo and craft tile agree) | shape and placket: mesh. Twill, fading, stitching: texture |
| Belt loops | On the waistband. Two show at the front in the craft tile | 7 in v1; confirm on crops | mesh |
| Belt | Thin brown leather, small rounded metal buckle near centre front, tip to one side | 1 belt, 1 buckle | mesh |
| Leg frill | White eyelet lace (broderie anglaise), gathered, scalloped, 3–4 cm below the hem, all round | 2 | gathers: mesh. Eyelets and scallops: alpha cut-out |
| Corset | Ivory satin, sweetheart neckline dipping to a V, moulded cups with seams, centre busk panel, boning seams, V hem at the centre front | 1 | mesh. Satin sheen and boning channels: texture |
| Embroidery | Blue floral: a vine down the busk, sprays across the cup tops and on the side panels | 1 motif, mirrored | texture, with its own dye channel. My own motif in that layout, not copied from the images |
| Corset side lace | White lace showing below the hem at the sides | 2 | gathers: mesh. Holes: alpha |
| Vest | Cropped open denim vest, narrow fronts over the outer bust, deep armholes, high back neck, bound edges, centre-back seam | 1 | mesh. Stitching: texture |
| Studs | Domed silver, in pairs alternating with singles down each front | about 12 per front, 24 in all (v1 has 22) | mesh |
| Shoulder bows | Large white satin bows tied on the shoulder seam. Tails reach about 15–18 cm in the photo | 2 bows, 4 loops, 4 tails | mesh. Length: §9 Q3 |

**First readings** against v1 (a planning-test agent measured these from column scans; I'll
redo them on crops):
- The button pitch and the stud rows are 10–20% too tight.
- The frill shows too little below the hem.
- The photo's corset looks taller, with higher cups. That may be the photo model's longer
  torso; the torso camera solve will separate the two.

## 3. Bodies and slot

- **Supported:** HUM_F, with a fitted mesh.
- **Need one look in game, if you play one:** female elves, drow, half-elves and tieflings
  [doc]. They inherit the human equipment mapping, so they should show the HUM_F mesh, but
  their proportions aren't checked. Phantom ships separate tiefling pantyhose, so tiefling legs
  may differ.
- **Unfitted:** strong female (half-orc), githyanki, dwarves, gnomes, halflings and
  dragonborn. The builder writes no race entry for them, and the fallback is unverified [doc].
- **Slot:** camp body, VanityBody, no AC [agreed].

## 4. Plan decisions

### 4.1 Parts and materials

| Part | Material | Roughness | Metal |
|---|---|---|---|
| Stockings | fine white knit | 0.62 [doc: stretch jersey] | 0 |
| Thigh ribbons, shoulder bows | satin ribbon | 0.40 [mine] | 0 |
| Garters | elastic | 0.60 [mine] | 0 |
| Shorts, vest, belt loops | denim | 0.85 [mine] | 0 |
| Frill, corset side lace | cotton eyelet lace | 0.75 [mine] | 0 |
| Corset | satin | 0.38 [mine] | 0 |
| Embroidery | cotton thread | 0.55 [mine] | 0 |
| Belt | smooth leather, `leather_red_03` as on the boots | the boots' 0.33 | 0 |
| Studs, buttons, buckle, garter slider and clip | polished silver | 0.32 [doc] | 1 |

The roughness values are starting points for stage 6. You said the boots look great in game,
so I'm treating the boots' gloss as acceptable.

### 4.2 Layers, inside out (also the build order)

Gaps are measured along each vertex's own ray. The v1 values worked [doc, as built]; at least
1–2 mm between layers.

1. **Stockings:** 4 mm off the thigh, 3 mm below the knee.
2. **Thigh ribbons:** 1.5 mm off the stocking.
3. **Garters:** on the stocking and under the shorts' hem.
4. **Shorts:** 5 mm off the skin, with a 6.5 mm turned hem.
5. **Frill:** its top hidden under the hem facing.
6. **Belt and loops:** 0.7 mm off the shorts.
7. **Corset:** 4–5 mm off the skin, with the side lace under its hem.
8. **Vest:** at least 4 mm outside the corset, lace and shorts.
9. **Shoulder bows:** at least 1.3 mm off the vest.
10. **Hardware (studs, buttons, buckle, slider):** 0.25 mm off the cloth under it, placed
    against every split of the surface (`ml.tree_any`).

### 4.3 Shader

`CHAR_BASE_AlphaTest_2S` [agreed]:
- **Two-sided:** the insides of the vest, the shorts' legs and the frill are in view.
- **Cut-out:** this rebuild uses it for real: lace eyelets and scallops, notched ribbon tails,
  and the stocking pattern if §9 Q2 chooses it.

The cut-off threshold has never been measured in game [doc]. Lace holes are at least 8 texels
across with graded alpha, and the first in-game test checks the lace near and far. If lace
thins out at a distance, texconv's alpha-coverage option is a small builder change, made only
after we've seen it in game.

### 4.4 Dye channels

Every texel gets a channel.

| Channel | Parts | |
|---|---|---|
| `Cloth_Primary` | denim: shorts, belt loops, vest | [agreed] |
| `Cloth_Secondary` | whites: corset, frill, side lace, stockings, garters, shoulder bows | [agreed] |
| `Accent_Color` | embroidery and thigh ribbons | **proposed change** from `Cloth_Tertiary` (§9 Q4) |
| `Leather_Primary` | belt | [agreed] |
| `Metal_Primary` | studs, buttons, buckle, garter hardware | [agreed]; silver default, as in the photo |

**Why move the embroidery.** The embroidery is a fine pattern inside the satin, so mips and BC1
blend its mask colour with the satin's. By the shader's cone weight [doc], a 50/50 blend of
`Cloth_Secondary` and `Cloth_Tertiary` keeps 0.18 + 0.18 of the colour: the border goes about
63% dark. A 50/50 blend with `Accent_Color` keeps 0.42 + 0.42, only about 15% dark [mine, from
the doc's formula]. `Accent_Color` hasn't been tested in game yet.

Default colours are solved per region from the turnaround's palette swatches (cream, denim
blue, brown) and the images' ribbon and embroidery blue.

### 4.5 Masks

`mask_slots` stay as now [agreed], each covered by a part:

| Body region | Covered by |
|---|---|
| `Underwear_Bra`, `Nipple Covers` | the corset |
| `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts`, `ModestyLeaf` | the shorts |
| `knees`, `shins` | the stockings (the `knees` region tops out at z 0.542 [doc]; the stocking top stays above 0.72) |

There's no `Thighs` and no `Torso` mask, because the bare thigh band and the midriff show. If
§9 Q2 picks a see-through net over the whole stocking, `knees` and `shins` come off, so that
skin shows through the holes.

### 4.6 Atlas and UVs

- **One 4096 set** (one material per item). 4096 is proven in game by the boots.
- **Mirrored halves share UVs,** as on the boots: stockings, ribbons, garters, frill, corset,
  side lace, vest, bows and studs.
- **Unique UVs** only on the asymmetric centre-front strip: fly, placket, buttons, belt tip
  and buckle.
- **Seams at real seams:** side seams, inseam, rise, waistband, hem folds, corset panels and
  busk, vest side and shoulder seams, edge bindings, the stocking's back line.
- **Relative density** [mine]:

  | Region | Density |
  |---|---|
  | Corset front | 1.25 |
  | Visible denim, lace, ribbons | 1.0 |
  | Stockings | 0.7 |
  | Metal | 0.6 |
  | Facings, insides, and the corset back under the vest | 0.3 |

- **Expected density:** about 4,000 texels/m on visible cloth [mine: v1's 1.20 m² measured,
  mirrored, about 60% fill]. Half the boots' density, three times the doc's floor.
  - **Enough for:** lace eyelets (12–20 texels across), stitching at a 3 mm pitch, embroidery
    petals.
  - **Not enough for:** denim's 0.7 mm twill wale, which becomes a soft diagonal, slub and
    fading.

### 4.7 Triangle budget

The rule is yours: match the reference, with no self-imposed limit, capped at the example
mods.

**The cap:** Phantom of Ruins' camp item, the closest like-for-like (one camp-body item).
Checked today from the local extract: body 38,124 + belt 30,556 + panties 288 = **68,968
triangles** [measured].

**My estimate:** about 64,000 [mine], against 16,076 now:

| Piece | Now | Estimate | Spent on |
|---|---|---|---|
| Stockings (pair) | 4,512 | 11,000 | 40 columns, rows of about 8 mm over the knee, a double welt with a rolled top, the cuff |
| Thigh ribbons and bows | 1,136 | 4,000 | rolled edges, twisted loops, knot folds, notched tails |
| Garters and hardware | 136 | 2,000 | strap thickness, slider, clip |
| Shorts with waistband and placket | 2,464 | 10,000 | about 8 mm quads at the hip crease and seat, placket step, rolled hems |
| Leg frill | 672 | 5,000 | a gather about every 2.5 cm |
| Belt, loops, buckle | 1,068 | 3,000 | rounded edges, keeper, wire buckle with prong |
| Fly buttons (5) | 420 | 1,500 | rim, dome, shank |
| Corset | 1,904 | 8,000 | cups with seam creases, busk, piping, V hem |
| Corset side lace | 240 | 2,000 | gathers |
| Vest | 1,924 | 9,000 | 8 mm quads, 3 mm rolled edges, facings |
| Studs (about 24) | 880 | 3,000 | dome and flange, about 120 each |
| Shoulder bows | 720 | 4,000 | as the thigh bows, larger |
| **Total** | **16,076** | **about 62,500–64,000** | |

**Vertices.**
- At the boots' ratio of 0.79 vertices per triangle [measured], 64k triangles is about 51k
  vertices: under 65,535, so 16-bit indices as now.
- Going past about 83k triangles would need 32-bit indices. Ribbon Requiem ships a single mesh
  with 79,574 vertices on 32-bit indices [measured], so the game accepts it. Our Divine path
  hasn't been tested there.

I report the count at every gate. If a piece overruns its estimate without a visible gain, I
cut it.

### 4.8 The boots

`create_dorothy_boots.py` reads the live `DOR_Stockings` mesh between z 0.105 and 0.225 to
shape the shaft [measured, lines 313 and 353]. Rerunning it after a new stocking would give
different boots, invalidating their face order, weights, UVs and textures.

**Default:** decouple them before touching the stockings.
- Save the v1 stocking's lower leg to a data file beside the boots' source.
- The boots' generator reads that file.
- Check that it rebuilds identical boots (the same regression method as the libraries).

**Then the new stocking must:**
- keep the boots at least 3.0 mm clear of the visible stocking at rest
- pass the 17-pose boot check

The boots are never regenerated.

## 5. How I'll match the images

1. **Protect v1.**
   - Copy the workbench to `reference/game/workbench/dorothy-pre-redo.blend`.
   - Move the v1 pieces into a hidden `DOR_Garment_v1` collection, for side-by-side
     comparison only.
   - A commit if you say yes (§9 Q7).
2. **Make 4× grid crops** of both images (`photo_match.py grid`). Confirm the counts in §2,
   then mark landmarks into `art/source/reference/{turnaround,photo}-landmarks.json`.
3. **Turnaround:** a camera per view (front, side, back) from 12–20 landmarks spread in depth:
   - buttons, studs, buckle
   - the corset's V and cup peaks
   - hem corners, garter clips, bow knots
   - the stocking top

   The turnaround is in T-pose, so the shoulder area is compared relative to the shoulder
   joint and kept out of the solve.
4. **Photo:** a torso-only solve (buttons, studs, buckle, corset points, bow knots). The walking
   legs aren't solved.
5. **Every piece's review sheet** has:
   - overlays and side-by-side renders from the solved cameras
   - v1 beside v2
   - per-landmark residuals

**When the images disagree** (§9 Q5): the turnaround sets shape and placement, the photo sets
front construction and hardware, and the turnaround's palette sets colours.

## 6. Stages and review groups

One stage at a time. I show you each result and wait for your go-ahead, and save the workbench
after every step.

| Stage | Pieces / work | Gate |
|---|---|---|
| 3a Legs | stockings, thigh ribbons and bows, garters | 0 crossings (`ml.crossings`); offsets 3–4 mm; `check_garment` clean apart from explained warnings; boots ≥ 3.0 mm clear and the 17-pose boot check unchanged |
| 3b Shorts group | shorts, waistband, placket, frill, belt, loops, buckle, buttons | the same; frill and belt ≥ 1 mm off the shorts; hardware 0.25 mm lift |
| 3c Corset | corset, piping, side lace | the same; photo torso solve |
| 3d Vest group | vest, studs, shoulder bows | the same; ≥ 4 mm outside the corset |
| 4 Skin | `skinlib`: pieces on skin, pieces on other pieces, distance blends for frill and garters, fitted weights for hardware | `pose_crossings` over `body_poses` + the standard set: no new crossings against rest except the body's own residue (back of the knee, hip crease in sit, armpit at arms-forward) |
| 5 UV | new `uv_dorothy_outfit.py` on `uvlib` | 0 overlaps, zero-area faces, flips and folded triangles on the left; 0 `flipped_right`; density per group |
| 6 Texture | new `texture_dorothy_outfit.py` on `texlib`: CC0 denim, satin and knit scans (I ask first, naming files, sources and sizes); procedural lace, embroidery and stitching | report clean, tilt in range, every texel dyed, renders beside the references |
| 7–8 Export, build | `outfit` added to `TEXTURED`; bundle bumped to 1.0.0.5 | 0 FAIL; vertex count checked |
| 9 Deploy | only when you ask, with BG3 closed | in-game checklist: fit while walking, running, sitting and in combat; masks; each dye channel; lace near and far; dialogue close-up |

Each piece's script prints `OUT` lines for triangles, offsets, clearances and crossings. Its
constants carry their source in a comment.

## 7. Files

- **Rewritten:** `tools/create_dorothy_{stockings,stocking_bows,shorts,corset,vest,hardware}.py`,
  on `meshlib`. They keep the `DOR_*` object names, so the skin and export scripts carry over.
- **Rewritten:** `tools/skin_dorothy_outfit.py`, on `skinlib`.
- **New:**
  - `tools/uv_dorothy_outfit.py` and `tools/texture_dorothy_outfit.py`
  - the landmarks JSON
  - `art/source/cc0-materials.md`
- **Changed:**
  - `tools/create_dorothy_boots.py`: reads the frozen stocking data (§4.8). Its output must not
    change.
  - `tools/export_dorothy.py`: `TEXTURED`.
  - `tools/render_dorothy_review.py`: overlays for the clothes.
- **Docs:**
  - lessons in `docs/outfit-art-workflow.md` as we go
  - the Phantom camp-item counts in `docs/third-party-mod-study.md`
  - results in `docs/validation.md`

## 8. Risks

- **Long tails with no cloth physics.** They're skinned, not simulated; a free tail cuts
  through the arm when it moves. That's why v1's tails are short (§9 Q3).
- **Gathered lace in bends.** The frill can cross itself and the shorts in sit, crouch and
  kneel. Some of that is the vanilla body crossing itself; the shorts already reach 4.6 mm in
  sit [doc].
- **Untested in game:** the alpha cut-off, `Accent_Color`, and every cloth channel except
  `Cloth_Secondary`.
- **Two 4096 sets in the bundle:** about 134 MB with mips [doc, 67 MB a set].
- **Old work is uncommitted.** All Dorothy scripts and projects are untracked (§9 Q7).

## 9. Questions, with my defaults

1. **Triangle cap.**
   - *Default:* Phantom's camp item, 68,968, against my estimate of about 64k.
   - Alternatives: Ribbon Requiem's body, 131,766 (an outlier, and above our tested vertex
     range), or the qmdrss dress at about 43.6k (gathers and bows would move into normal maps).
2. **What the stockings look like.** Both images show white with skin showing through: a net
   pattern in the turnaround, semi-sheer in the photo. Sheer can't be done; holes can.
   - *Default:* opaque fine knit with the net pattern in relief, plus a real cut-out lace welt.
     The thigh isn't masked, so skin shows through the welt's holes with no mask change.
   - Alternative A: a cut-out net over the whole stocking. This is closest to the turnaround,
     but it means dropping the `knees` and `shins` masks, risks the body showing through in
     bends, and a fine net can thin out at a distance.
   - Alternative B: fully opaque, as in v1 [agreed then].
3. **Shoulder-bow tails.**
   - *Default:* reference length (about 15 cm [prelim]). The tails rest on the vest and upper
     arm and are weighted to what they lie on. I show you pose renders before you decide, and
     go back to 8–10 cm if they cut through anything.
   - Alternative: keep 8–10 cm [agreed 2026-11-15].
4. **Embroidery and thigh-ribbon dye.**
   - *Default:* `Accent_Color`, for clean embroidery borders (§4.4).
   - Alternative: `Cloth_Tertiary`, as agreed.
5. **When the images disagree.** *Default:* the turnaround for shape and placement, the photo
   for front construction and hardware, and the turnaround's palette for colours.
6. **The boots.**
   - *Default:* decouple their generator from the live stocking (§4.8), proven to give
     identical boots.
   - Alternative: keep the new stocking's lower leg identical to v1's below z 0.25.
7. **Checkpoint before the rewrite.**
   - *Default:* the workbench copy (always), plus one commit of the current working tree on
     `workshop-initial`, which needs your yes. v1's generators exist only as untracked files.
8. **Thigh bows.** *Default:* symmetric, front-outer on both legs as in the turnaround. The
   photo's bows differ by leg because she's walking.
9. **Back details** (yoke or back pockets on the shorts, vest back seams). *Default:* only what
   the crops show; otherwise plain.
10. **In-game checkpoint.** *Default:* none until the clothes are textured (1.0.0.5). If you'd
    like to check fit early, I can deploy the skinned geometry with placeholder art first, as
    with boots 1.0.0.3.

## 10. First steps after you confirm

1. Back up the workbench, and commit if you say yes (Q7).
2. Decouple the boots' generator and prove the boots unchanged (Q6).
3. Make the crops, confirm the counts and mark the landmarks. I'll show you the annotated
   sheet.
4. Start stage 3a, the legs, and come back with its review sheet and overlays.
