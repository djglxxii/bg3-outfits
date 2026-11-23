# 1980s Aerobics Instructor: stage 1 plan

2026-11-22. Nothing gets modelled until you confirm this plan. The questions are in §10, each with
the default I'd use.

## Agreed (2026-11-22)

The plan is confirmed. These answers replace the defaults and [mine] values below wherever they
differ.

- **Q1 slots:** camp body and camp shoes, no AC (default).
- **Q2 bodies:** Body Type 1 (HUM_F) for now.
- **Q3 order:** the leotard through build and an in-game look, then the footwear (default).
- **Q4 names:** the mod is **"Aerobics Instructor Outfit"**, module folder `AerobicsInstructorOutfit`.
  Every mod name ends in "Outfit" from now on. Item names are still working names: "Aerobics
  Leotard" and "High-Tops and Leg Warmers".
- **Q5 leg warmers:** raised 2–3 cm above the sheet so they hide the calves, so `shins` is masked
  as well as `feet`. Their top goes to about z 0.37–0.40 (the sheet's 0.35–0.37 plus 2–3 cm),
  clear of the `shins` region's top edge (0.37) in every pose.
- **Q6 belt dye:** `Cloth_Secondary` (default).
- **Q7 leotard gloss: roughness 0.45** on Poly Haven `bi_stretch` (CC0, 264.6 mm tile). Chosen
  from the gloss test (`reference/game/vanilla/shadowheart-camp/review/gloss-test-bi-stretch.png`,
  git-ignored). Neon's 0.44 looked wet in game, so the stage-9 look in game checks it; roughness
  is easy to change after a build.
- **Q8 back slider:** included (default).
- **Q9 surface model:** Shadowheart's camp clothes, which you named ("shiny and skin tight"). I
  measured them on 2026-11-22: her leggings sit 2.9 mm off the skin at the hips and seat, and her
  folds are soft, 3.9–4.0° mean NM tilt, about half the Dolphin Shorts' front. We take her gloss,
  her soft folds and her fit, but not her leather grain: `bi_stretch`'s fine weave goes in its place.
  The evidence is in `docs/developer-handbook.md`, 2026-11-22 entries.
- **Q10 atlases:** 2048 for both items (default).
- **§12 footwear revision (2026-11-23):** approved ("yes, start with the sneakers"): collar 0.18
  at the back, tongue 0.20, warmers bulky with modelled rolls, `leather_white` upper, `Rubber004`
  soles, Fabric031 knit decided on a stage-6 sheet.
- **Texture sources:** CC0 only. Leotard `bi_stretch`; sneaker upper Poly Haven `leather_white`
  (300 mm tile); soles ambientCG `Rubber004`; leg warmers `cotton_jersey` with ribs from our own
  scripts. All are in `reference/cc0/`. Poliigon's licence forbids game mods, so none of its
  textures can be used.

## Measured from the sheet (2026-11-22, replaces §4's [prelim] leotard positions)

Read from the sheet's pixels and checked on 5× crops. The positions are in
`projects/aerobics-leotard/art/source/reference/turnaround-landmarks.json`. Each view is scaled
from the natural waist (z 1.23) to the gusset bottom (z 0.95). Two checks support that scale: the
strap tops land at z 1.52–1.54, on HUM_F's shoulder top (1.534), and the sheet's waist and hip
widths match HUM_F's to within 6%.

| Feature | Measured |
|---|---|
| Straps | 2.0–2.5 cm wide, over the shoulder top. Centres 0.110 m from the midline at the front and 0.129 m at the back |
| Front V | bottom at z 1.361, between the nipple (1.390) and the underbust (1.32). Nearly straight edges: 9.1 cm from the midline at z 1.46 |
| Armholes | deep: the side edge reaches the body's silhouette at z 1.34–1.35, about 6 cm below the armpit (1.405). The ribcage side is bare above that |
| Back scoop | a U bottoming at z 1.278, 5 cm above the waist |
| Belt | band z 1.190–1.215 (2.5–3.0 cm), so its centre sits about 2.5 cm below HUM_F's narrowest point. The buckle reaches z 1.178 |
| Leg line | apex at the side at z 1.164–1.168, just under the belt. In front view it runs nearly straight to a 3.5 cm gusset at the crotch |
| Seat | **narrower than §4 says:** the back panel is a V that narrows into the seat cleft. At the buttocks' fullest height (z 1.0–1.06) it is only 3.4–6.6 cm from the midline. The cheeks are mostly bare, as you said |

A modelling choice for stage 3a: low on the seat, where the panel is narrower than the cleft, the
fabric can bridge the cleft or follow into it. The sheet looks like it follows in. I'll show both
on the review sheet if the bridge looks wrong.

Labels on numbers:
- **[measured]**: read today from files in the repo, the local extracts or the game data.
- **[doc]**: from `docs/` or the skill.
- **[prelim]**: a first reading from the reference sheet. I redo it on 4× crops against the body
  before modelling.
- **[mine]**: my proposal, until you confirm it.

## 1. The reference

- **Source:** `1980s Aerobics Instructor Reference Sheet.png`, 1672 × 941 RGBA, from your Downloads
  folder. It has no embedded text metadata [measured]. I've copied it to `temp/aerobics/`. At stage 0
  it goes to `projects/aerobics-leotard/art/source/reference/`, the way Dorothy's references are
  kept.
- **Not used:** `leotard.zip`, the old Neon experiment (your instruction, 2026-11-22).
- **What it is:** a drawn turnaround with 8 body views in T-pose, 8 head views, top and bottom views,
  a row of detail tiles, an outfit breakdown and a colour/material palette. Each figure is about
  365 px tall, so fine detail has to come from the detail tiles and the breakdown.
- **Reading it:** a drawn sheet has no camera to solve. I scale its front view to HUM_F by body
  landmarks (natural waist and crotch for the leotard, knee and sole for the legs) and compare it
  with orthographic renders. The method is the skill's `reference-matching.md`; Dorothy's
  `compare_dorothy_turnaround.py` is the worked example.
- **The palette** gives a colour per part, but its hex text is too blurry to read reliably. At
  stage 6 I sample the swatches and lit patches with `photo_match.py sample`.

## 2. Items and slots

| Item | Contents | Slot | Status |
|---|---|---|---|
| Leotard | leotard, belt, buckle, back slider | camp body (`ARM_Camp_Body`, VanityBody), no AC | now |
| Footwear | high-top sneakers and leg warmers | camp shoes (`ARM_Camp_Shoes`, VanityBoots), no AC | now |
| Sweatbands | headband and two wristbands | Underwear | after the other two (§9) |

They go in one bundle and bag, as Derethee does (`projects/aerobics/bundle.json`, with
`aerobics-leotard` and `aerobics-footwear`).

Camp clothes are my reading of "chest piece" and "shoe piece", because the sweatbands go in a camp
slot too (§10 Q1). Out of scope: hair, makeup and the hoop earrings.

## 3. Bodies

- **First:** HUM_F (Body Type 1), with a fitted mesh. Through the parent's race map it's also worn by
  female elves, half-elves, drow and tieflings [doc, Derethee 1.0.0.26–28].
- **Later, on request:** Body Type 2, gnome and halfling females, each refitted from the HUM_F
  topology so one texture set serves all, as Derethee did (`other-bodies.md`). The sheet's figure is
  very muscular, nearer Body Type 2 than Body Type 1. The cut lines read the same on either body.
- **Unfitted bodies** show the parent's vanilla camp clothes. A female half-orc would get Body Type 2's
  mesh once it exists, and that is known to clip [doc].

## 4. What the sheet shows

Positions are [prelim], scaled to HUM_F's landmarks (natural waist 1.23 m, crotch 0.912 m, knee
0.563 m [doc]).

### Leotard item

| Part | What the sheet shows | Mesh / texture |
|---|---|---|
| Leotard body | Hot-pink glossy spandex, skin-tight. The 0° view shows a curved side-seam line from the armhole to the waist | Mesh: a plain shell following the body's forms. Seams, folds, knit and sheen: NM/BM/PM |
| Neckline | A deep V at the front, bottoming between the bust point and the underbust, about z 1.33–1.35 | Mesh: turned edge |
| Straps | Wide tank straps, about 2.5–3 cm | Mesh |
| Back | A deep U scoop, bottoming about 17 px above the belt: z about 1.29–1.30, below the shoulder blades | Mesh: turned edge |
| Leg openings | Very high cut. At the side the leg line peaks just below the belt, about z 1.15–1.19, well above the hip joint (1.015) | Mesh: turned edge |
| Seat | A cheeky back. The leg line runs from the hip down to the crotch, covering the middle of the seat and leaving the lower outer buttocks bare | Mesh |
| Gusset | A narrow crotch | Mesh; gusset seam in the NM |
| Belt | Purple vinyl, semi-gloss, about 2.5–3 cm wide, at the natural waist | Mesh |
| Buckle | A rectangular slide buckle in the same purple, centre front | Mesh |
| Back slider | A second rectangular slider at centre back (the 180° view) | Mesh (§10 Q8) |

### Footwear item

| Part | What the sheet shows | Mesh / texture |
|---|---|---|
| Sneaker upper | White smooth leather high-top: toe cap, a side overlay panel, heel counter, stitching along every overlay | Overlays: mesh steps. Stitching and grain: NM/BM |
| Collar | Padded, ankle-high, hidden under the leg warmer in every body view | Mesh |
| Tongue | Padded, with a small tag at the top | Mesh. The tag stays plain, with no logo or lettering |
| Lacing | White flat laces, about 7 eyelet pairs (to confirm on crops); the bow is hidden under the warmer | Laces and eyelets: mesh. Hidden bow: left out [mine] |
| Sole | A white cupsole with a groove line on the sidewall. The bottom view shows a light grey outsole with a dotted tread, heel and forefoot zones | Mesh: cupsole. Tread: NM/BM |
| Leg warmers | Pink rib knit. A flatter cuff band at the top, then 5–6 scrunched rolls, flaring over the shoe collar. Top at about z 0.35–0.37, below the widest part of the calf; visible bottom about z 0.20 | Mesh: the rolls change the outline. Ribs and knit: NM |

### Sweatbands item (later)

A pink terry headband and two terry wristbands: §9.

## 5. Plan decisions

### 5.1 Materials

| Part | Material | Roughness | Metal |
|---|---|---|---|
| Leotard | glossy spandex | 0.40 [mine]: the sheet's "glossy" against Neon's 0.44, which looked wet in game [doc] (§10 Q7) | 0 |
| Belt, buckle, slider | semi-gloss vinyl/plastic | 0.45 [mine] | 0 |
| Sneaker upper | smooth leather, which the palette calls matte | 0.55 [doc: leather] | 0 |
| Cupsole, outsole | rubber | 0.86 [doc] | 0 |
| Laces | flat cotton | 0.75 [mine] | 0 |
| Leg warmers | rib knit | 0.73 [doc] | 0 |

The values are starting points for stage 6.

### 5.2 Layers and offsets

- **Leotard: 3 mm off the skin [mine].** Spandex sits on the skin. The usual 4–7 mm [doc] would read
  puffy, and Dorothy's stockings at 3–4 mm worked in game [doc]. The pose tests decide whether 3 mm
  holds anywhere. The leotard follows the breasts' form; the cleavage is open in the V. It bridges
  only the underbust fold, the seat cleft and between the thighs.
- **Belt: at least 1 mm off the leotard** [doc: layers], with a 1 mm cinch into it [doc:
  garment-details].
- **Buckle and slider: 0.25 mm off the belt** [doc].
- **Sneakers:** clear of the visible ankle skin at rest and in the game's run loop, as Dorothy's boots
  [doc].
- **Leg warmers:** loose, 6–15 mm off the calf [mine], resting on the sneaker collar and clearing it
  by at least 1.5 mm.

### 5.3 Shader

`CHAR_BASE_AlphaTest_2S`, the shader every studied mod uses [doc]. The insides of the leg openings,
armholes and the warmers' tops can be seen. No cut-outs are planned: BM alpha stays solid.

### 5.4 Dye channels

Every texel gets a channel. The pinks share `Cloth_Primary` on all three items, so one dye recolours
the whole set to match.

| Channel | Leotard item | Footwear item |
|---|---|---|
| `Cloth_Primary` | leotard | leg warmers |
| `Cloth_Secondary` | belt, buckle, slider (§10 Q6) | laces |
| `Leather_Primary` | — | sneaker upper, tongue, collar |
| `Leather_Secondary` | — | cupsole, outsole, tongue tag (2026-11-23: off-white like the soles, your pick; it was pink on `Cloth_Tertiary`) |

The defaults are solved per region from the palette swatches and lit patches. A white upper needs
a near-white BM, which the dye solve handles as it did Derethee's whites [doc].

### 5.5 Masks

| Item | Body region | Covered by |
|---|---|---|
| Leotard | `Underwear_Bra`, `Nipple Covers` | leotard front |
| Leotard | `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts`, `ModestyLeaf` | leotard seat and gusset |
| Footwear | `feet` (below z 0.099 [doc]) | sneakers |
| Footwear | `shins` (z 0.10–0.37 [doc]) | only if the warmers cover its top edge (§10 Q5) |

There's no `Torso` mask, because of the V and the open back, and no `Thighs` mask, because of the
high-cut hips. Derethee's clothes mask the same underwear set, and it works in game [doc].

### 5.6 Atlas and UVs

- **Leotard item: one 2048 set [mine].** About 0.23 m² of unique surface with mirrored halves sharing
  UVs. At about 60% fill that gives about 3,300 texels/m, which is about the density of Derethee's
  4096 clothes over their 1.2 m² (about 4,000 texels/m) [mine, arithmetic]. That's enough for 3 mm
  stitch pitch.
- **Footwear item: one 2048 set [mine],** at about 4,600 texels/m with the two shoes sharing UVs.
  Vanilla shoes are 1024 [doc]. Dorothy's boots used 4096 for photo-matched leather [doc].
- **Unique UVs** only on the buckle and back slider. Everything else is mirrored.
- **Seams at real seams:** side seams, the gusset, turned edges, overlay edges on the sneaker, and the
  warmers' back line.

### 5.7 Triangle budget

The rule is yours: match the reference, with no self-imposed limit, capped at the example mods.

| Item | Cap | My estimate |
|---|---|---|
| Leotard | Phantom of Ruins' camp item, 68,968 [measured, doc] | about 20,000 [mine]: a plain shell like the Dolphin Shorts, with denser rows at the turned edges, plus about 3,000 for the belt and hardware |
| Footwear | Phantom of Ruins' boots, 61,544 [measured, doc] | about 36,000 [mine]: 2 × about 12,000 for sneakers (laces, eyelets, overlays, cupsole) + 2 × about 6,000 for warmer rolls |

Both stay well under 65,535 vertices, so 16-bit indices as now. I report the count at every gate.

### 5.8 Details checklist (`garment-details.md`)

| Detail | Where it goes |
|---|---|
| Faint wrinkles over the whole leotard | NM |
| Soft folds: underbust, waist under the belt, hip crease, and drag from the crotch | NM, measured against a model mod (§10 Q9) |
| Spandex knit and sheen | NM weave + PM; the sheet's fabric tile shows a fine speckle |
| Twin-needle stitching on every stretch hem | NM/BM |
| Turned edges at the neckline, armholes, back scoop and leg openings | mesh, plus a stitch row |
| Side seams and gusset seam | NM/BM |
| Belt cinch, AO under the belt | mesh, BM |
| Sneaker: overlay steps, stitch rows, eyelets, lace crossings, padded collar | mesh, plus NM stitches |
| Leg warmers: rib knit, scrunch rolls, flatter cuff | rolls: mesh. Ribs: NM |

### 5.9 Anything that reads another piece

The warmers sit on the sneaker collar. I build the sneakers first, then freeze the collar's shape to
a data file before generating the warmers from it, so a later sneaker change can't silently move the
warmers [doc, Dorothy's boots and stockings].

## 6. How I'll match the sheet

1. Grid crops at 4× of every view and tile; confirm the counts (eyelets, rolls) and mark landmark
   heights.
2. Scale each front, side and back view to HUM_F by two body landmarks per region, then compare
   orthographic renders with the sheet (`compare_aerobics_turnaround.py`, copied from Dorothy's).
3. When views disagree, the 0°/180° views set the cut lines and the 90°/270° views set the depths.
   The detail tiles and the breakdown set the construction.

## 7. Order and review groups

One stage at a time. I show you each result, wait for your go-ahead and save the workbench after
every step.

| Stage | Work | Gate |
|---|---|---|
| 0 | `outfit.py new` for both items, plus the bundle; reference copied in | projects build empty |
| 2 | workbench `reference/game/workbench/aerobics.blend` with HUM_F and its armature | armature in Pose Position |
| 3a | leotard shell and turned edges | 0 crossings; offsets in range; review sheet against the sheet's 0°, 90° and 180° views |
| 3b | belt, buckle, slider | the same; belt ≥ 1 mm off the leotard |
| 4–8 | leotard: skin, UV, textures, export, build | the skill's gates |
| 9 | leotard in game, if you want it before the footwear (§10 Q3) | your check |
| 3c–3d | sneakers, then leg warmers | as 3a, plus the 17-pose foot check and the run loop |
| 4–9 | footwear: skin through in-game check | the skill's gates |
| Later | sweatbands (§9) | — |

## 8. Risks

- **Spandex reads plastic or wet.** That's what happened to Neon in game [doc]. Folds and wrinkles
  measured from a model mod, a weave in the NM and a tested roughness are the counter. An early
  in-game check of the leotard (§10 Q3) catches this before the footwear.
- **Tight fit in bends.** At 3 mm the leotard can meet the skin at the hip crease in sit and at the
  armpit with the arms forward. The body's own crossings there are counted as residue [doc].
- **The gusset and seat cleft.** Neon's leotard had 217 self-intersecting faces there [doc]. Here the
  shell gets crossing checks after every step.
- **Warmers in the run loop.** The run bends the ankle 22° and the knee up to 101° on HUM_F [doc], so
  the rolls have to stay clear of the shoe and of themselves.
- **The sneaker hiding the ankle.** With only `feet` masked, the ankle skin between z 0.10 and the
  collar is inside the shaft and must stay inside it in every pose.

## 9. Sweatbands, for later

What I checked today, so the later plan starts from facts:
- **Game data [measured, bg3-data]:** underwear uses the stats parent `ARM_Underwear`, slot
  `Underwear`, under `_Underwear` → `_Body`. The human root template is `Underwear_Humans_A`
  (`d40b567d-…`), parented to `BASE_ARMOR_Underwear` (`e419b771-…`).
- **Builder work:** the builder has no underwear preset (`bg3outfits/model.py` knows body, boots,
  gloves, head and cloak). It needs one, with a unit test.
- **Open question for the game:** whether an Underwear-slot item is drawn while camp clothes are worn.
  Camp bodies mask `Underwear_Bra` and `Underwear_Panties`, which suggests underwear stays drawn and
  is hidden region by region. If so, sweatbands without those codes would show. A small in-game test
  settles it before any modelling.
- **Design risk:** a headband sits over the hair, and hairstyles vary per character.

## 10. Questions, with my defaults

1. **Camp clothes.** *Default:* camp body and camp shoes, no AC, like Derethee.
   - Alternative: armour, with a verified combat parent.
2. **Bodies.** *Default:* HUM_F now; Body Type 2, gnome and halfling later on request.
3. **Order.** *Default:* the leotard through build and an in-game look, then the footwear. Spandex is
   the riskiest look, and that's where Neon failed.
   - Alternative: both items through each stage together.
4. **Names.** *Default:* working names, changeable at release as Derethee's were:
   - bundle `aerobics`, "Aerobics Instructor"
   - items "Aerobics Leotard" and "High-Tops and Leg Warmers"
5. **Leg-warmer height and the shins mask.** The warmers' top at about 0.35–0.37 m lands right on the
   `shins` region's top edge (0.37).
   - *Default:* the sheet's height, and mask `feet` only, unless the stage-3 measurement shows the
     warmers cover the region's top edge with room to spare in every pose.
   - Alternative: raise the warmers 2–3 cm so `shins` can be masked. The calf under them then can't
     poke through.
6. **Belt dye.** *Default:* `Cloth_Secondary`, a contrast colour.
   - Alternative: `Leather_Primary`, which most dyes make brown.
7. **Leotard gloss.** *Default:* follow the sheet's glossy finish (roughness about 0.40) and judge it
   in game; Neon's 0.44 looked wet.
   - Alternative: satin-matte, about 0.55.
8. **Back slider.** *Default:* include it, as the 180° view shows; the breakdown shows only the
   buckle.
9. **A model for the cloth's surface.** *Default:* the Dolphin Shorts' measured folds, which made
   Derethee's shorts look natural [doc].
   - Or name a leotard or bodysuit mod you like. Tifa's Bunny Bustier and Skirbie's lingerie pack
     are already extracted locally; I'd measure it first.
10. **Atlas sizes.** *Default:* 2048 for both items (§5.6).
    - Alternative: 4096 for one or both, as Derethee's. It doubles the density and adds about 67 MB
      per set.

## 11. First steps after you confirm

1. Stage 0: create `aerobics-leotard`, `aerobics-footwear` and the bundle with `outfit.py new`, and
   copy the reference in.
2. Stage 2: the workbench with HUM_F.
3. Grid crops, landmark heights, then stage 3a, the leotard shell, with its review sheet.

## 12. Footwear revision (2026-11-23)

The leotard is done (1.0.0.10, committed b1f8523). Your brief for the footwear: the leg warmers
"nice and bulky", the shoe "an obvious high top sneaker", and the warmer will overlap the top part
of the shoe. This section updates §4–§5 for the footwear; where it differs, it replaces them.

### 12.1 Measured from the sheet

The torso scale of §"Measured from the sheet" puts the soles 9 cm above the floor, so the sheet's
legs aren't HUM_F's proportions. The lower leg is scaled on its own: the knee joint (sheet y 305,
front and side views) is HUM_F's knee, z 0.563, and the floor (y 417) is z 0. That is 5.0 mm/px,
about ±2.5 cm. The crops are in `footwear-sheet-heights.png`.

| Feature | Sheet [measured] |
|---|---|
| Warmer top | z 0.35 (raised to 0.37–0.40 by Q5, so `shins` can be masked) |
| Flat cuff band | the top 4 cm, then 5–6 scrunched rolls |
| Warmer bottom | z 0.19 at the front, 0.16 at the back and sides |
| Shoe top | the tongue shows to z 0.20 at the front; at the back the collar is under the warmer |
| Warmer width | about the calf's width at its top; about twice the ankle's at its bottom (front view 26 px against 12–13 px) |
| HUM_F | ankle joint z 0.073, knee joint 0.563 [measured, armature] |

So the warmer covers the top few centimetres of the shoe, and the shoe shows from the sole to
about 0.16–0.19 m. That is 9–12 cm above the ankle joint: it reads as a high-top even with the
warmer over its collar.

### 12.2 Proposals [mine]

- **Shoe height:** collar top z 0.18 at the back, tongue top 0.20. **Warmer bottom:** 0.16 at the
  back, 0.18 at the front. About 2 cm of the shoe's top is under the warmer all round; below it
  the toe, vamp, the lower eyelets, the side overlay and the heel counter show.
- **Bulk:** the warmer is a loose knit tube, about the calf's girth plus 1 cm at the top, hanging
  round the narrower ankle, the slack taken up by 5–6 rolls 8–12 mm deep in the mesh. The rolls
  change the outline, so they are modelled; the ribs and stitches go in the NM.
- **Warmer knit:** ambientCG [`Fabric031`](https://ambientcg.com/view?id=Fabric031) (CC0,
  downloaded 2026-11-23 to `reference/cc0/ambientcg_Fabric031/`, 2K). It is a stocking-stitch
  wool knit made from one photo ("Approximation"); no real size is given. Its stitches are
  small: about 300 rows across the tile, 5 × 7 px each [measured, FFT]. Scaled up to a bulky
  yarn they'd be magnified about 5× and soft. Stage 6 shows a candidates sheet, as for the
  leotard's knit: the scan at a fine-knit size (the bulk then comes from the rolls), procedural
  bulky stitches with the scan's irregularity on top, or the 4K maps (118 MB, needs your OK).
  Broad vertical ribs, as the sheet shows, are procedural.
- **Sneaker leather:** Poly Haven `leather_white` (CC0, 300 mm tile, already on disk) rather
  than Derethee's `leather_red_03`. Both are fine, even grains and either would work, since the
  colour comes from the dye. `leather_white` has the small, even pores of sneaker leather;
  `leather_red_03` is smoother and more polished, a boot finish.
- **Soles:** ambientCG `Rubber004` (CC0, on disk): a white cupsole with its groove line, a light
  grey outsole with the dotted tread of the sheet's bottom view.
- **Default colours:** warmers `Cloth_Primary` = the leotard's Heartwarder pink (1, 0.52, 0.62),
  so they match it; sneaker upper `Leather_Primary` white; soles `Leather_Secondary` off-white.
  The upper's white is checked against a vanilla white item so it isn't glaring in game.
- **Tongue tag:** a plain fabric tag, no logo or lettering (§4), off-white like the soles (2026-11-23, your
  pick: it was pink).
- **Triangle budget:** about 2 × 12,000 for the sneakers and 2 × 8,000–10,000 for the bulkier
  warmers, 40,000–44,000 in all, under the cap of Phantom's boots, 61,544 [doc].

### 12.3 Order and risks

1. 3c, the sneakers, with a review sheet against the sheet's crops. Then freeze the collar's
   shape to a data file (§5.9).
2. 3d, the warmers, generated over the frozen collar.
3. Stage 4 with the 17-pose foot check and the game's run loop. The risk is the overlap: the
   warmer's bottom and the shoe's collar both bend at the ankle and must not cross each other.
4. Stages 5–8, then the look in game.

### 12.4 Stage 3c, the sneakers (2026-11-23, approved and saved)

`tools/create_aerobics_sneakers.py` builds the left shoe and mirrors it (the HUM_F legs mirror to
0.0001 mm median [measured]). The method is the Dorothy boots': a solid upper (the bare leg's
sections + a foot box) sampled in rings and cut at the cupsole's top line, a cupsole swept round
its footprint, and eyestays, eyelets and laces settled on it. Review sheets:
`stage3c-sneakers.png` (12 views), `stage3c-vs-sheet.png` (beside the sheet's crops at the leg
scale) and `stage3c-sneakers-elevated.png` (seen from 18° above, as the sheet's camera sees the
feet). Numbers in `stage3c-sneakers.json`.

| Part | Built [mine unless marked] |
|---|---|
| Upper | collar 0.180 at the back, tongue top 0.200 (§12.2); toe box 7.2 cm high at y 0.14, vamp 9.7 cm at the first eyelet; shaft 5–8 mm off the leg's convex section, its front filled 6 mm below the collar so the lacing line inclines |
| Overlay panel | one 1.5 mm raised panel with its own step wall: toe cap (edge y 0.092 on top, 0.070 at the sides), a 13 mm mudguard band, and a quarter overlay round the heel whose edge runs diagonally from mid-foot to the collar, as the sheet's breakdown panel shows |
| Cupsole | heel 41 mm, ball 30.5 mm, toe 28 mm with a 1.5 cm toe spring; lip 4 mm out from the upper, a groove 10 mm above the ground, a grey outsole band 4 mm up the side; underside flat at z 0 (tread in the NM/BM) |
| Size | 28.2 cm long (toe 1.6 cm and heel 1.7 cm past the bare foot), 11.1 cm across the ball |
| Lacing | 14 mm eyestays, 7 eyelets a side (z 0.102–0.171), flat laces 4.4 × 1.4 mm criss-crossed, a knot under the tongue tag; no bow (hidden under the warmer, §4) |
| Tag | plain, 20 × 10 mm, z 0.188–0.198 on the tongue |

Checks: 0 crossings within and between the five pieces; lowest point z 0.0000; the hidden bare
foot is inside the shoe (0 of 769 vertices outside; 184 under the sole's underside, masked);
30,656 triangles for the pair (upper 11,268, sole 10,164, laces 5,760, eyelets 2,352, eyestays and
tag 1,112), under the 61,544 cap with room for the warmers. `check_garment.py`: the only fail is
the missing armature (stage 4); the warnings are the closed parts' inner faces, the collar lining,
and the sole inside the masked foot.

The sheet's side views are perspective from about chest height, so they show the top of the shoe
and raise its outline: the ortho side view looked lower at the vamp than the sheet, the 18° view
matches it. A toe raised further and made blunter read as a box, so it was rounded back.

Approved ("yes, save it and start the leg warmers", 2026-11-23) and saved into the workbench (backup
`aerobics-pre-3c-save.blend`); the saved run matches the review. The shoe's top is frozen for the warmers
(§5.9): `projects/aerobics-footwear/art/source/sneaker-under-warmers.json`, the left shoe's upper, facings,
laces and eyelets above z 0.125 (3,999 triangles).

### 12.5 Stage 3d, the leg warmers (2026-11-23, approved and saved)

`tools/create_aerobics_legwarmers.py` builds the left warmer over the frozen shoe and mirrors it. It is one
surface: a radial field round the leg's smoothed axis. Each column runs up a turned-in lining, over the
rolled top edge, down the cuff, through the rolls and under the bottom edge to a short lining inside. Review
sheets: `stage3d-warmers.png` (14 views, the whole figure first), `stage3d-vs-sheet.png` (from 18° above,
beside the sheet's leg crops) and `stage3d-roll-depth-choice.png` (A: the rolls as built, B: 0.6× as deep).
Numbers in `stage3d-warmers.json`.

| Part | Built [mine unless marked] |
|---|---|
| Top | z 0.395, 2.4–3.1 cm above the `shins` region's top edge (0.364–0.371 [measured]); Q5 |
| Cuff | 4 cm band (the sheet's [measured]), 7 mm off the calf's smoothed convex section (5.3–7.1 mm off the skin [measured]); top edge rolled over at 4 mm, a 2 cm lining inside (1.8–3.1 mm off the skin) |
| Rolls | 6 (the sheet: 5–6), 8–12 mm deep (§12.2), heights varying ±12%; each crest low with a gentle upper slope and a round turn-under; the creases wave round the leg and fill in over part of it, so rolls merge and part |
| Bulk | the valleys keep to a loose tube, 0.83 of the cuff's section, never closer than 6 mm to the leg or 6 mm to the shoe: the crests make 12.8–13.6 cm across all the way down (the sheet's 13 cm [measured]) |
| Bottom | 0.16 at the back, 0.18 at the front (§12.2), a hem roll turned under at 4 mm with a 12 mm lining; 7.2 mm clear of the shoe at its nearest |

Checks: 0 crossings with itself, the shoes (live) and the visible skin; all 109 `shins` vertices are
covered by the warmer or the shoe seen from outside; 22,080 triangles for the pair, so the footwear item
is 52,736, under the 61,544 cap (§12.2 estimated 40–44k: the sneakers came out at 30.7k).
`check_garment.py`: the only fail is the missing armature (stage 4); its warning, 1,586 faces facing the
skin, is the turned-in linings. The §7 gate's 17-pose foot check and run loop need weights: stage 4.

The first build had even, round rolls: they read as stacked tyres. The sheet's product shot does look like
that, but on her legs the folds are irregular and hang over each other; the waving, filling creases and the
hanging profile came from those views.

**The tongue in front of the warmer (2026-11-23, approved and saved).** You asked for the shoe's tongue to
overlap the warmer's bottom at the front, as the sheet's 0 and 90 views show. Tucking the warmer behind the
shell's own tongue, which is joined to the collar, meant squeezing the 65 mm rolls into the 50 mm collar. It
read as a pinch in all five trials (`stage3d-tongue-trial.png`). What's built instead:

| Part | Built [mine unless marked] |
|---|---|
| Sneaker shell | as approved in §12.4 (regenerated, it matches the approved freeze to 0.0 mm) |
| Tongue's padded top | new piece `AER_SneakerTongue` (region 17, its tag region 10): 50 mm wide, 6 mm thick, round edges; it stands on the collar's front at z 0.1855, flares 12 mm forward by 0.196 and rises to 0.222, a rounded-rectangle top; the tag moves onto it (z 0.204–0.214), off the shell's hidden tongue |
| Warmer | rolls unchanged; behind the padded top it keeps 1.5 mm inside the top's back face (a smooth minimum, widening 0.8 mm per degree round the leg and 0.5 mm per mm up); the hem lifts only where that leaves no room over the shoe: up to 19.8 mm at the front, behind the top |

Checks: 0 crossings within and between all seven pieces and with the visible skin; the warmer comes 1.2 mm
from the padded top at its nearest and 4.0 mm from the shoe; all 109 `shins` vertices covered. Triangles:
the sneakers 33,296 (the padded top adds 2,824; the old tag's 184 go), the warmers 23,040 (80 columns), so the
footwear item is 56,336, under the 61,544 cap. For stage 4: the padded top should take the shin's weights,
as the warmer's hem behind it does, so the two move together when the ankle bends.

Approved 2026-11-23 ("go with A, save it and start stage 4"): rolls A (8–12 mm), the padded tongue top
with its off-white tag. Backed up to `aerobics-pre-3d-save.blend`, then saved: the sneakers (report
`stage3c-sneakers.json`, now with the padded top) and the warmers (`stage3d-warmers.json`), the shoe frozen
again with the padded top under `"flap"`. `check_garment.py`: the armature fail is stage 4's; the padded
top's 35 folded UV triangles are the provisional unwrap, which stage 5 replaces; the inward-facing warnings
are the closed pieces' inner faces and the warmers' linings.


### 12.6 Stage 4, footwear skin (2026-11-23, approved and saved)

`tools/skin_aerobics_footwear.py` weights the seven pieces; `tools/check_aerobics_footwear_poses.py` is the gate
(rest, the seven standard poses, the eight foot bends, crouch, kneel, leg out and back, and the game's HUM_F walk,
run and sprint every 0.1 s: 21, 14 and 13 frames, 68 poses). Review sheet `stage4-footwear-poses.png`; numbers in
`stage4-footwear-skin.json` and `stage4-footwear-poses.json`. The game's loops reach ankle 19° up (run), 40°
pointed (sprint), toes 32° up (sprint) and knee 135° (sprint) [measured]; the walk and sprint were extracted for
this (Models.pak, `reference/game/anims/`).

| Part | Weights [mine unless marked] |
|---|---|
| Upper, sole, padded top, warmer | one function of position: Knee's share by the angle round the ankle joint (side view) from the shin's axis, 1 up to 10° in front and 20° behind, 0 from 85° in front and 110° behind; within 3 cm of the joint's axis it eases to 0.5. The rest is Ankle, with Toes by the angle round the Toes head (Toes to 45° from forward, Ankle from 135°), faded out 10–14 cm from it |
| Result | the warmer's cuff over the visible calf, the collar and the padded top: Knee only or nearly (the warmer 0.85–1.0, the cuff above z 0.36 1.0); cupsole, heel counter, toe box: foot only; the shin's skin under it all is Knee 1.0 [measured] |
| Tag | copies the padded top's weights |
| Eyestays, laces | fitted to the upper over Dorothy's eight foot bends; laces averaged over 6 mm |
| Eyelets | fitted to the eyestays they sit on |

Trials (crossings over the 68 poses):
1. The first angle field (25–70° in front, 30–85° behind) with Dorothy's toe blend: the instep's eyelets and laces
   bunched at 25° up (443 and 596 pairs); the overlay panel folded at the inner ankle in rolls and in the run's
   38–40° pointed foot; the toe box folded at a 40° toe bend.
2. Wider spans (10–85°, 22–95°) and a polar toe blend: the lacing and toe box cleared; the tag slid through the
   padded top in bends (1% Toes weight up there), and the inner ankle still folded past 33° pointed.
3. Behind 20–110°, a constant core, the tag copying the top, a narrower toe fan: all those cleared, but the
   upper grazed the cupsole lip at the ball in toe bends (up to 28 pairs, 2.4 mm).
4. The wider toe fan with a reach falloff: the sole cleared; the eyelets touched the eyestays in toe bends.
5. The eyelets fitted to the eyestays: cleared (the sheet's weights). A front blend from 15° instead of 10°
   spread the eyestay contact below to 31 poses, so 10° stays.

What's left, none of it at rest (rest: 0 crossings within, between and with the visible body):

| Crossing | Poses | Depth | Why it stays |
|---|---|---|---|
| Warmer cuff × back of the thigh | sprint, knee 130–135° (4 frames) | 3–7 mm | the vanilla body's own thigh passes 39–45 mm through its calf there [measured]; the cuff sits 2–7 mm off the calf |
| Right shoe × left warmer | run-0.70 (one frame) | 3.1 mm | the swing foot clears the bare shin by 51 mm; the warmer stands 33 mm off it there and the shoe adds about 2 cm: the bulk the plan chose |
| Eyestay tops × upper | pointed foot 27–40° (8 poses) | 0.4–0.9 mm | the eyestay's top corner rests 0.2 mm off the collar; both are 99% Knee, and a 1% difference moves 0.7 mm at 30°. Just below the padded top |
| Neighbouring eyelets at the instep | 25° up (synthetic, crouch) | touching (0.0 mm) | past the game's 19° |
| Upper × cupsole lip, eyelets × laces | toes 40° up (synthetic) | ≤ 1.3 mm | past the game's 32° |

`check_garment.py` on the joined item: the armature and weight checks pass; the one fail is the padded top's 35
folded UV triangles (provisional unwrap, stage 5).

Approved 2026-11-23 ("yes, save it and start stage 5"). Backed up to `aerobics-pre-4f-save.blend`, then saved
(report `stage4-footwear-skin.json`); the pose check re-run on the saved file matches the review's in every pose.

### 12.7 Stage 5, footwear UVs (2026-11-23, approved and saved)

`tools/uv_aerobics_footwear.py` lays out the seven pieces in one 2048 set (§5.6): each piece's left half is
unwrapped and packed, and the right shoe and warmer copy those UVs. Review: `stage5-footwear-uv-layout.png` (the
islands coloured by group) and `stage5-footwear-uv-checker.png` (64 squares across the map: the same size
everywhere means even density, squares that don't line up mark a seam). Numbers: `stage5-footwear-uv.json`.

| Piece | Seams [mine unless marked] |
|---|---|
| Upper | the collar apart from the quarters and vamp (a separate padded piece on a sneaker); a centre-back seam through the upper, the collar and the overlay panel; the overlay also cut across its 13 mm mudguard band on each side, where a toe overlay meets a heel counter (y 21 mm outside, 53 mm inside: the upper's ring stations cross the foot at a slant). The panel's 141 step-wall quads have their own vertices (the step's hard edge), so each is an island |
| Sole | cupsole and groove one island, apart from the glued-on outsole; the outsole's 4 mm side band apart from its tread; the footbed on its own; the sidewall and side band cut at the heel's back and the toe's tip (Dorothy's sole) |
| Eyestays, eyelets | as they are (walls and tops apart); each eyelet one island |
| Laces | each segment opened along its underside, toward the tongue |
| Padded top | front and back sheets apart at the rim, as a padded tongue is sewn; the tag as it is |
| Warmer | one grid column at the back (0.9 mm from the cuff's back centre [measured]); the turned-in linings apart just inside each fold (1.3 mm inside the top crest, about 1 mm above the hem's bottom), so the visible folds stay whole |

| Group | Density | Texels/m [measured] | Area, one side |
|---|---|---|---|
| Leather (upper, overlay, eyestays, padded top's front, tag), sole sides, laces, warmer's outside | 1.0 | 3,623 | 2,133 cm² |
| Tread | 0.5 | 1,812 | 258 cm² |
| Eyelets | 0.6 | 2,174 | 3 cm² |
| Hidden: the collar under the warmer, the padded top's back, the warmer's linings | 0.3 | 1,087 | 189 cm² |
| Footbed, inside the shoe | 0.1 | 362 | 218 cm² |

3,623 texels/m is 0.28 mm a texel, about the leotard's 3,640 [measured]. §5.6 guessed 4,600 before the warmers
grew bulky: their outside alone is 1,060 cm², half the visible area. The floor is 1,300.

Gate: 0 overlapping cells, 0 zero-area faces, 0 flipped faces or triangles on either side, every loop inside 0–1,
69.4% fill; per group the faces sit within 0.93–1.07 of its density (5th–95th percentile of area).
`check_garment.py` on the joined item: 0 fails (folded UV triangles 0; stage 4's fail was the provisional unwrap);
its warnings are the shared mirrored texels, the masked feet and shins, and the linings and closed pieces' inner
faces. One island leaves 0.6–1.6: the padded top's front sheet, 0.92–1.73. Its rounded rim curls 90° to meet the
back sheet, and no flat layout keeps that even; 0.7% of its area is off 0.8–1.25, all at the rim (z 197–202 mm),
seen edge-on, and it gets more texels there, not fewer. An angle-based unwrap only moved the stretch to the back.

Trials:
1. The overlay whole, cut only at the back, opened into a bow tie with the toe cap in the middle: 49% fill, 3,044
   texels/m. Smart-projected eyelets came out as 86 fragments with two faces folded over each other; one right-side
   face flipped: its left twin exported clean, but the mirrored quad split on the other diagonal.
2. Side cuts on the overlay, eyelets unwrapped, quads unflipped on both diagonals (new uvlib option): 69.5% fill,
   3,625 texels/m, the gate clean.
3–5. The side cuts' place (the band's lowest run, y 5–65 mm on both sides), the warmer's column moved from 9–13 mm
   inside the cuff's centre to 0.9 mm, and a 3-face pocket the bottom lining enclosed joined to it.

Approved 2026-11-23 ("yes, save it and start stage 6"). Backed up to `aerobics-pre-5f-save.blend`; the reviewed
preview copy (`build-aerobics-footwear-uv-preview.blend`) copied over the workbench. `--check` on the saved file
gives the same gate in every number.


### 12.8 Stage 6, footwear textures (2026-11-23, approved and saved)

`tools/texture_aerobics_footwear.py` bakes the left halves' texels (position, normal, piece, group, region,
the part's own coordinates, stitch-line distances, Cycles AO at 2048 with 4 cm rays) and composes BM, NM, PM and
MSK at 2048. Review: `stage6-knit-candidates.png` (the warmers' knit, three ways, beside the sheet's tiles) and
`stage6-footwear-textured.png` (everything with knit B, 128 samples, rendered from the saved maps). Numbers:
`stage6-footwear-texture-report.json`; the candidates' reports are in the cache folder.

| Part | Recipe [mine unless marked] |
|---|---|
| Upper, eyestays, padded top | Poly Haven `leather_white` at its 300 mm tile, 2.4° of grain (Derethee's boots wear 3.0); BM 0.97, roughness 0.55 [§5.1]; four faint flex creases across the vamp and toe cap at the ball; the overlay's edge rounded over its painted step wall (BM 0.90, roughness 0.45), a double stitch row 1.5 and 3.3 mm in, 3 mm pitch; one row 1.6 mm in along the eyestays; the padded top's rim seam with a row 2.5 mm in |
| Tag | woven, off-white (`Leather_Secondary`, your pick), a border row 1.2 mm in; no logo or lettering |
| Cupsole and outsole | `Rubber004` micro-relief and speckle at its 75 mm tile; cupsole BM 0.96, roughness 0.86 [§5.1]; the groove darker (0.80); the grey outsole band and tread BM 0.80, roughness 0.88. The tread: round nubs 2.3 mm across on a 3.4 mm hex grid, a smooth 6 mm border with a groove inside it, fine ribs across the arch (the sheet's bottom view: dots, heel and forefoot zones) |
| Laces | flat cotton: a herringbone of strands at ±45° every 1.6 mm, the edges rolling under; BM 0.96, roughness 0.75 [§5.1] |
| Eyelets | plated metal, `Metal_Primary` silver (Derethee's), roughness 0.32 |
| Warmers | a 1×1 rib knit drawn on the mesh's own grid: the wales follow its 80 columns (a knitted tube keeps its stitch count round the leg, so the ribs stay straight through the rolls) and the rows its arc length down each column; a flat-sewn seam at the back column; BM 0.95 (the leotard's cloth tone) times the knit's shading; roughness 0.73 [§5.1] |

Default colours (MSK channels as §5.4): the warmers wear the leotard's Heartwarder pink, fixed, so the two match.
The whites are solved against Derethee's cream whites, which look right in game; the upper's and the laces' clip at
a pure white dye (1, 1, 1), so their brightness is the BM's (the upper averages 0.85 with its AO). The soles'
off-white is solved on the cupsole and tag. `material.json`: `CHAR_BASE_AlphaTest_2S`, bg3-ag, masks `feet` and
`shins` (§5.5). A 128 px see-through block (0.39%; the builder wants 0.1%) sits in free space at x 1920, y 1808.

Checks: 0 height steps (knit B); NM tilt leather 2.4°, cupsole 1.8°, tread 10.3°, laces 6.0°, tag 6.4°, knit B 11.1°.

Found on the way:
- No 160 px see-through block was found: `Atlas.clear_block` reads what lies beyond the gutter fill, and the
  fill reaches much further than its 24 steps (1.0% of this map against 7.8% that is over 24 texels from an island).
  New `texlib.free_block` measures the real distance (handbook 2026-11-23).
- A round (sqrt) profile for the yarn's legs rises vertically at its rim: 196 height steps. A (1 − q)² profile
  eases out: 0.
- The heel counter showed grey smudges: the leather's 25 mm mottling at 1.5% plus Cycles' denoiser at 48 samples.
  Mottling cut to 0.6%, review renders at 128 samples.
- Each stitch's random yarn thickness first went with the texel's cell and stepped where a neighbouring row's leg
  reached in; it now goes with each leg's own stitch. Chunky's last 3 step texels are the hem's tight under-fold
  (geometry, unseen).

Approved 2026-11-23 ("go with B, save it and start stage 7"): knit B, the worsted rib. Written without `--out`:
`projects/aerobics-footwear/art/textures/{BM,NM,PM,MSK}.png` and `art/material.json`; 0 height steps. The candidates
stay in `reference/game/workbench/build-aerobics-footwear-tex/knit-*`.

### 12.9 Stage 7, footwear export (2026-11-23)

`tools/export_aerobics.py --item footwear` joins the seven pieces (the export list matches `AER_Footwear`) into
`HUM_F_ARM_AerobicsFootwear_Body` and writes `projects/aerobics-footwear/art/mesh/HUM_F.glb`. Every part is a
mirrored pair, so triangles wound against their side are refused, as for Dorothy's boots. The upper's 90 n-gons
are split in UV space.

Gate: 0 folded UV triangles, 0 wound against their side; `check_garment.py` in the export scene, 0 FAIL
(`projects/aerobics-footwear/review/export-check.json`). Its three WARNs are stage 5's: the mirrored halves share
texels; 503 vertices inside the body, all in the masked feet and shins (the same 503); 3,565 faces facing the skin,
the warmers' linings and the closed pieces' inner faces (3,573 before the n-gon split). The GLB reads back at
35,740 vertices for 56,336 triangles (0.63 a triangle, 16-bit indices), under 65,535.

### 12.10 Stage 8 and 9, build and deploy 1.0.0.11 (2026-11-23)

The bundle (`projects/aerobics/bundle.json`) went from 1.0.0.10 to 1.0.0.11 and builds both items into
`dist/AerobicsInstructorOutfit.pak` (13.9 MB). Checks on the build:

- the pak holds the footwear's GR2 (`HUM_F_ARM_AerobicsFootwear_Body`), its four maps and its Materials,
  Textures and Visuals banks beside the leotard's;
- footwear maps at 2048 with 12 mips: BM BC3 sRGB, NM DXT5, PM and MSK DXT1 (`inspect_build.py dds`);
- the Materials bank names `CHAR_BASE_AlphaTest_2S`, binds MSKColor and holds stage 6's dye defaults
  (Leather_Primary, Cloth_Secondary and Metal_Primary 1,1,1; Leather_Secondary 0.9579, 0.9095, 0.817;
  Cloth_Primary Heartwarder 1.0, 0.5205, 0.6246);
- `meta.lsx`: module d85bb5d2-… at 1.0.0.11 (Version64 36028797018963979);
- template UUIDs unchanged: footwear 8e694c4d-…, leotard be4be35f-… (the manifests are untouched since b1f8523).

Deployed with `python outfit.py deploy projects/aerobics`, BG3 closed. `inspect_build.py deployed`: the installed
pak matches the build, one mod-list entry at 1.0.0.11, 21 other entries kept.

**In game (the user, 2026-11-23):** "I checked out the outfit in-game and I think it looks pretty darn good."
The footwear passed on its first build. Not reported separately: each dye channel, sitting and running.

### 12.11 Belt colours keyed to the shoes, 1.0.0.12 (2026-11-23)

The user, after the in-game pass: "change the color of the belt to match the same color as the shoes"; then "color
the belt buckle outer ring and the slider the same white as the shoe sole"; then "make sure these components are
keyed the same so that if a user dyes the top and then the bottom they are consistent in which colors apply".

Each leotard part now shares its dye channel, default colour and BM tone with the footwear part it matches, so one
dye colours both items alike (`tools/texture_aerobics_leotard.py`, BELT and HARDWARE):

| Leotard item | Footwear item | Channel | Default | BM tone |
|---|---|---|---|---|
| leotard | warmers | `Cloth_Primary` | Heartwarder 1.0, 0.5205, 0.6246 | 0.95 |
| belt, and the belt's face in the buckle's opening | upper, eyestays, padded top | `Leather_Primary` | 1, 1, 1 | 0.97 |
| buckle frame, slider | cupsole, tag | `Leather_Secondary` | 0.9579, 0.9095, 0.817 (read from the footwear's `material.json`) | 0.96 |

The laces (`Cloth_Secondary`) and eyelets (`Metal_Primary`) have no partner in the leotard item. Through 1.0.0.11 the
belt, buckle and slider were all `Cloth_Secondary`, Heartwarder's pale pink over tone 0.86; `--belt=heartwarder
--hardware=belt` still makes that. The vinyl keeps its gloss (0.25) and pebble grain.

- Maps: only the belt region's BM and MSK changed (646,348 texels with padding); NM and PM are identical to 1.0.0.11.
  1.0.0.11's maps are in `reference/game/workbench/build-aerobics-tex-1.0.0.11/`, its report in
  `texture-report-1.0.0.11.json`. Height steps 0.
- Check across the items: the same MSK colour for each shared channel, and equal defaults in both Materials banks.
- Review: `belt-shoes-colour.png`, rendered with the footwear's maps on the shoes (`render_aerobics_review.py
  --textured2/--pm2/--pieces2`) under `--light=even` (two suns), so the waist and the feet get the same light.
- Build 1.0.0.12: leotard DDS BC3 sRGB / DXT5 / DXT1 / DXT1, `CHAR_BASE_AlphaTest_2S`, MSKColor bound, module
  version 1.0.0.12, template UUIDs unchanged.
- Deployed 2026-11-23 with BG3 closed: the installed pak matches the build, one mod-list entry at 1.0.0.12, 21
  others kept.
- **In game (the user, 2026-11-23):** "everything looks great", after checking the undyed colours and one dye on
  both items.
