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
- **Later, on request:** Body Type 3, gnome and halfling females, each refitted from the HUM_F
  topology so one texture set serves all, as Derethee did (`other-bodies.md`). The sheet's figure is
  very muscular, nearer Body Type 3 than Body Type 1. The cut lines read the same on either body.
- **Unfitted bodies** show the parent's vanilla camp clothes. A female half-orc would get Body Type 3's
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
2. **Bodies.** *Default:* HUM_F now; Body Type 3, gnome and halfling later on request.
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

## 13. Sweatbands (plan, 2026-11-23)

The user: "let's start on the sweatbands"; "These will probably use the same texture pattern as the leg warmers
unless you disagree". The third item of the bundle: a headband and two wristbands in one Underwear-slot item
(§2, §9).

### 13.1 What the sheet shows [sheet]

- **Headband:** a wide pink band across the forehead at the hairline. In the head views the big hair puffs over it at
  the sides and hides it completely at the back (180°). Its texture panel shows a vertical rib, like the warmers'.
- **Wristbands:** thick, padded tubes with rounded edges, about as tall as they are wide in the breakdown, with the
  same vertical rib and a soft fold or two. On both wrists in every view.
- Colour: the same pink as the leotard and warmers (palette rows "Headband" and "Wristband").

### 13.2 What the game and other mods do [measured]

- **The slot:** two studied mods put camp accessories in the Underwear slot. qmdrss ships `CAMP_QMD_Headwear`
  (`using "ARM_Underwear"`), a headwear for camp; Sugewa ships a camp cloak and a piercing (`"Slot" "Underwear"`).
  Neither would ship them if the slot were hidden under camp clothes, so it very likely draws there. The camp bodies'
  masks (`Underwear_Bra`, `Underwear_Panties`...) hide the vanilla underwear's own pieces, not the slot.
- **Vanilla underwear** (`reference/game/RootTemplatesDev.lsx`, SharedDev's): 21 templates
  under `BASE_ARMOR_Underwear`, all with one visual slot, `Underwear`, and one visual per race. HUM_F's in
  `Underwear_Humans_A` is `ad2ae2dd-4c29-da82-6dc9-3a55750dbbfe`.
- **qmdrss's headwear template** is parented to the vanilla Circlet (`ARM_Circlet`), whose visual slots are
  `Headwear` and `Hair`, like all 66 vanilla hats and circlets. Circlets show the hair, so the slot list doesn't hide
  it.
- **Two visuals for one race** are common in vanilla (3,151 race entries, e.g. `ARM_Camp_Rich_D_Blue`), so an item
  can draw its own mesh and a vanilla one together.
- **Wearing the sweatbands takes the Underwear slot**, so the character's own underwear comes off. Under the leotard
  nothing changes; without camp clothes there would be no underwear.

### 13.3 Plan, with my defaults

| | Default | Source |
|---|---|---|
| Pieces | headband, left and right wristbands, one item | §2 [agreed] |
| Slot | Underwear: stats `using "ARM_Underwear"`, root parent `Underwear_Humans_A` (d40b567d), visual slot `Underwear`. Bodies not fitted fall back to vanilla underwear, not to a stray circlet | [measured] / [mine] |
| Underwear | keep it: each race lists our visual and its vanilla underwear visual (HUM_F `ad2ae2dd-…`), so taking off the leotard still shows underwear | [mine] |
| Test first | a quick build with crude bands on the head and wrists, before modelling: does the slot draw with the leotard on, does the underwear stay, and what helmets and gloves do in adventure mode | §9 [mine] |
| Bodies | HUM_F (elf, drow, half-elf, tiefling females through `DefaultParent`), like the other two | [agreed] |
| Headband fit | across the forehead at the hairline as in the sheet; round the sides and back it hugs the head the way Larian's HUM_F circlet does (measured at stage 3), so full hair covers it there as in the sheet's back view, and short or tied-back hair shows it all round | [sheet] / [mine] |
| Sizes | headband about 4 cm wide, wristbands about 7–8 cm, 5–6 mm thick with rounded edges; measured from the sheet at stage 3 | [sheet estimate] |
| Texture | the warmers' worsted rib, same stitch size (wales 5.2 mm, rows 3.4 mm), ribs running across the band | the user / [sheet] |
| Dye | `Cloth_Primary`, Heartwarder default, BM tone 0.95: keyed with the leotard and warmers (§12.11) | [agreed rule] |
| Masks | none | [mine] |
| Shader, map | `CHAR_BASE_AlphaTest_2S`; one 2048 set, the wristbands mirrored on shared UVs, about the warmers' 3,600 texels/m | [mine] |
| Skin | headband rigid to the head; wristbands from the forearm and hand weights at the wrist; checked in raised-arm and wrist-bend poses and the game's run | skill [doc] |
| Triangles | as the sheet needs; small items, likely well under 10k | [mine] |
| Name | "Headband and Wristbands", beside "High-Tops and Leg Warmers" | [mine] |

### 13.4 Builder work

- An `underwear` preset (`bg3outfits/model.py`): stats parent `ARM_Underwear`, root parent `Underwear_Humans_A`,
  slot `Underwear`, with unit tests.
- Race maps from `SharedDev` too: `Underwear_Humans_A` is not in `Shared`, where `reference --root-templates` looks.
- If the underwear is kept: an option to list the parent's visual beside ours for each race.
- The project `aerobics-sweatbands` in the bundle and the bag.

### 13.5 Risks

- In adventure mode the item stays drawn under armour, so a helmet may clip the headband and gloves the wristbands.
  The test build shows it.
- Hairstyles vary: fitted like a circlet, the band shows at the forehead on every style and disappears into big hair.

### 13.6 Test build 1.0.0.13 (2026-11-23)

The user: "Proceed" (the §13.3 defaults).

- **Builder:**
  - the `underwear` preset;
  - race maps read Shared + SharedDev (`reference/game/RootTemplatesDev.lsx`; the other nine presets resolve as
    before);
  - `"keep_parent_visuals": true` in `outfit.json` lists the parent's visual after ours on each fitted race;
  - 77 tests pass, and the smoke test passes.
- **Project** `aerobics-sweatbands` ("Headband and Wristbands", module `AerobicsSweatbands`), added to the bundle and
  the bag (its description now names all three items).
- **Fit references** [measured], from the game's GR2s in
  `reference/game/workbench/build-aerobics-sweatbands/vanilla/`. Larian's HUM_F headwear bands are rigid to `Head_M`:
  - `HUM_F_CLT_Headwear_Headband_B` runs over the crown, ear to ear;
  - `HUM_F_CLT_Headwear_Circlet_Leather_A` rings the head: back y 1.700–1.711, sides 1.726–1.740, front 1.741–1.776
    (eyes 1.707–1.732, ear tops 1.728). It is about 5 mm thick and within a few mm of the skull.
- **Crude bands** (`tools/create_aerobics_sweatbands_test.py` → `aerobics-sweatbands-test.blend`; the workbench is not
  saved). All sizes are [mine] for the test:
  - headband: 40 mm wide and 5 mm thick, 2 mm off Head_B and its scalp, on the circlet's line raised at the sides for
    the ears (front 1.748–1.788);
  - wristbands: 75 mm up the forearm from `Wrist_L/R`, 5.5 mm thick, 1.5 mm off the body, weights copied from it;
  - flat maps (512): BM tone 0.95, flat NM, roughness 0.73, `Cloth_Primary` Heartwarder;
  - 9,216 triangles.
  - Export: 0 FAIL. The one WARN is the tubes' inner walls facing the skin, as a closed band's do.
  - Review sheet: `projects/aerobics-sweatbands/review/test-bands.png`.
- **Generated item** (checked in `src/`):
  - stats `using "ARM_Underwear"`, weight 0.1;
  - root parent `Underwear_Humans_A`;
  - HUM_F's visuals: the bands, then the vanilla underwear `ad2ae2dd-…`;
  - 20 races, 10 ParentRace;
  - the visual's slot `Underwear`.
- **To check in game:**
  1. Does the item draw with the leotard on?
  2. Does the underwear stay with the leotard off?
  3. What do helmets and gloves do in adventure mode?
  4. How do a few hairstyles cover the headband?
- **Deployed** 2026-11-23 (the user: "It's closed"); the profile lists 1.0.0.13 among its 39 mods.
- **In game (the user, 2026-11-23):** "the bands show with the leotard on and underwear stays. There is some clipping
  with some hair styles, but it's not possible to be compatible with them all. this is an optional piece so its up to
  the player to decide to wear it. I think it looks good". The test passes: the slot and the circlet fit stand.
  Helmets and gloves in adventure mode weren't reported.

## 14. Sweatbands stage 3: model (2026-11-23)

`tools/create_aerobics_sweatbands.py`. The workbench isn't saved until approval. Review sheet:
`projects/aerobics-sweatbands/review/stage3-bands.png`; numbers in `stage3-bands.json`.

- **Line and sizes:** kept from the test, which the user passed. Headband 40 × 5 mm on the circlet line; wristbands
  75 × 5.5 mm from 3 mm past the wrist joint. The sheet's front view gives the wristband about 64 mm on the torso
  scale [sheet], but its arms are drawn at their own scale, so the tested 75 mm stays.
- **Heads** [measured]: 31 female heads wear the fit (human B–K, elf A–H, half-elf A–G, tiefling A–F,
  `tools/measure_aerobics_heads.py`).
  - All share Head_M.
  - From 75° back to the nape their skulls are the same to 0.1 mm; over the brow and forehead they differ by a few mm.
  - Larian's own leather circlet and headband sink into every one of them (169–461 crossings each). So a band's
    inner face may sit inside the skull; skin must not come out through the outer face.
- **Headband fit:**
  - the inner face sits 1.5 mm off the median head, and further out where the largest head would come within 1.5 mm
    of the outer face (all [mine]);
  - the fields are ray casts against each head, smoothed with their floor re-applied each pass;
  - result: the skull is at least 1.5 mm under the outer face on every head (tiefling and half-elf brows set it), the
    gap is 1.5 mm off the median head, and up to 4.9 mm off the smallest forehead (the rigid-band trade-off);
  - no ear points inside the band on any head (elf and tiefling ears stand outside it).
- **Wristbands:** ray casts from the forearm axis out (the thumb is never hit), 1.5 mm off the skin, 1.16 mm at the
  closest vertex.
- **Gates:** 0 crossings within and between the pieces. Headband 4,992 triangles, wristbands 6,528.
- **Seams, and UVs from the grid** (for stage 5): the headband's u seam is at the back, the wristbands' on the palm
  side, the cross-section's on the inner face. 3,300 texels/m at 2048: the warmers' 3,623 would run the headband's
  strip past the map. Wristbands mirrored onto one block.
- **Approved and saved 2026-11-23.** The user: "Don't care about regular helms. Again this is an optional piece. I
  approve, proceed". Helmets are dropped from the checks. Backup: `aerobics-pre-sweatbands-save.blend`.

## 15. Sweatbands stage 4: skin (2026-11-23)

`tools/skin_aerobics_sweatbands.py`; pose gate `tools/check_aerobics_sweatbands_poses.py`; renders
`tools/render_aerobics_poses.py item=sweatbands`. The workbench isn't saved until approval. Review sheet:
`projects/aerobics-sweatbands/review/stage4-poses.png`; weights in `stage4-skin.json`.

- **Headband: rigid, Head_M 1.0, one influence** [measured]: Larian's HUM_F leather circlet (542 vertices) and
  Headband_B (3,525) are weighted exactly that way. The scalp under the band is Head_M 0.996 on four heads checked.
  The forehead under its front edge carries the brow bones (up to 0.93), so the brows move under the edge in
  expressions, as they do under Larian's. Head and band move together, so the stage-3 fit holds on every head in
  every pose.
- **Wristbands: the forearm's skin under each column.**
  - Each vertex takes the skin's weights where a ray from the forearm's axis through it meets the skin (the rays the
    band was built on). Inner face, outer face and rounded edges of a column share one weight function, so the
    cross-section moves as one.
  - Only Elbow, Elbow_Twist and Wrist are read. The hand edge touches the thumb's skin (ThumbFinger1, at most 0.03,
    dropped).
  - The result: Wrist 0.50–0.72 at the joint, 0.17–0.27 at 2 cm, none from 5 cm; Elbow 0.25–0.32 at the top edge;
    the rest Elbow_Twist.
  - The right band copies the left's weights at its mirror vertex (match distance 0).
- **Poses** [measured]: 27 synthetic poses and 163 frames of the game's HUM_F walk, run, sprint and idle (0.1 s
  apart).
  - The synthetic ones are check_garment's eight, the arm moves, and the new `skinlib.wrist_poses`: flexion to 80°,
    extension to 70°, deviation 20°/30°, forearm twist ±60° and elbow bends to 130° [mine, from the usual ranges of
    motion].
  - The game's loops move the wrist much less: flexion −28° to +10°, deviation −22° to +9°, twist 10° at most
    (Elbow_Twist ±3°), elbow to 109° (sprint).
  - Result: no band vertex inside the body, no crossings with the body or the leotard item, none between or within
    the bands, in all 190 poses.
  - The body's own crossings near the arms are residue: forearm into upper arm at elbow 90–130° (76–122 pairs), and
    the fingers closing into fists in the sprint (up to 962 pairs at the hands).
- **What the renders show:** in deep synthetic flexion and extension (80°, 70°) the band's hand edge curves round
  the bend with the skin, as a soft knit band would. The game's loops never bend the wrist that far.
- check_garment: 0 fail. Four warnings, all expected for this item:
  - the joined check object's name;
  - the mirrored wristband UVs (overlap and winding), as planned;
  - the bands' inner faces, which face the skin.
- **Approved and saved 2026-11-23** (user: "Proceed"). Backup: `aerobics-pre-sweatbands-skin.blend`.

## 16. Sweatbands stage 5: UVs (2026-11-23)

`tools/uv_aerobics_sweatbands.py` (the gate; with `--save` it saves the group tags). The UVs are stage 3's, made
from the bands' own grid, so nothing is unwrapped. Review: `projects/aerobics-sweatbands/review/stage5-uv-checker.png`
(64-square checker on Head_B and the wrist) and `stage5-uv-layout.png` (the atlas by group); numbers in `stage5-uv.json`.

- **Layout:** one 2048 set. The headband is one strip along the top (1,950 × 282 px). The wristbands share one block
  in the bottom left (637 × 515 px): the right band's UVs are the left's, face for face (0 px apart). Margins to the
  map's edges are 41 px and more.
- **Seams:** the headband's ring is cut at the back of the head and the wristbands' on the palm side; each
  cross-section is cut in the middle of its inner face, against the hair or the skin.
- **Gate** [measured]: no overlaps among the laid-out faces, no zero-area, flipped or stretched faces, no UVs off the
  map. Density 3,282 texels/m on the outer faces, 3,399 on the edges and 3,466 on the inner faces (each face within
  0.90–1.13 of its group), against the 1,300 floor.
- **Fill:** 21% of the map. The headband's length sets the scale: in one strip it can't go past about 3,300
  texels/m, and a second cut would put a seam on the forehead or the temples. A smaller map would halve the rib's
  sharpness next to the leg warmers (3,623), so the 2048 stays, as planned.
- **Groups** (face attribute `AER_UVGroup`, for stage 6): outer, edge, inner, tagged by whole grid rows. Headband
  rows: 5 inner, 3 edge, 10 outer, 3 edge, 5 inner. Wristbands: 7, 3, 14, 3, 7.
- **For stage 6:** each ring's seam closes only if a whole number of rib wales fits round it.
  - Headband: 0.591 m round its outer face, so 114 wales of 5.18 mm.
  - Wristbands: 0.193 m, so 37 wales of 5.22 mm.
  - Both are within 0.5% of the warmers' 5.2 mm.
- **Library work:** the atlas drawing (copied in the leotard and footwear UV scripts) is now `scripts/uvdraw.py`; the
  review checker (copied in the Dorothy and Aerobics renderers) is `uvlib.checker_material`. The leotard and
  footwear atlases draw pixel-identical through it, and the Aerobics checker renders as before. Dorothy's renderer
  keeps its own copy.
- **Approved and saved 2026-11-23** (user: "Proceed"). Backup: `aerobics-pre-sweatbands-uv.blend`. The wristbands'
  37 wales became 38 at stage 6 (§17): the rib needs an even count.

## 17. Sweatbands stage 6: textures (2026-11-23)

`tools/texture_aerobics_sweatbands.py` (never saves the workbench). Maps in `projects/aerobics-sweatbands/art/textures/`
and `art/material.json`; numbers in `review/stage6-texture-report.json`; review sheet `review/stage6-textured.png`
(Head_B and the left wrist under the head light rig, the same exposure as the footwear sheet).

- **The leg warmers' worsted rib** (your call, plan §13.3), from the same code: the warmers' rib moved into
  `texlib.rib_knit`, and `texture_aerobics_footwear.py` now calls it. Its maps came out byte-identical to the
  shipped ones. Numbers are the warmers': wale 5.16 mm, row 3.4 mm, rib share 0.45, Fabric031's fuzz at 0.06, 11° mean
  NM tilt, tone 0.95 with the stitch shading, roughness 0.73 + 0.06 in the valleys [doc].
- **Direction:** the wales run across each band, and the rows run round the ring, as on the sheet's tiles. The rows go
  on over the rounded edges onto the inside.
- **Each ring closes on its seam** [measured]: the 1x1 rib repeats every two wales, so each band gets an even
  number. Headband: 114 wales of 5.18 mm round 591 mm, and 25 rows of 3.42 mm round its 85.5 mm cross-section.
  Wristbands: 38 of 5.08 mm round 193 mm, and 46 rows of 3.39 mm round 156 mm. Stage 5's 37 would have put two
  ribs side by side at the seam.
- **The wristbands' soft folds** [mine, after the sheet's "a soft fold or two"]: two shallow creases round the outer
  face, 38% and 70% of the band's length from the hand edge, 1.3 and 0.75 mm deep, 2.6 mm half-width. Each wanders
  2 mm and fades in and out round the band, and its valley is 6% darker. They are in the maps only; the shell
  stays smooth. They read faintly in the renders, which is the intent: a worn band shows them, it doesn't pleat.
  `--no-fold` drops them.
- **Gate** [measured]: no height steps on either band. NM tilt 10.9° on the headband's outer face, 12.2° on the
  wristbands' (13.3° in the folds); the warmers' is 11°. BM mean 0.85 (the warmers' 0.77 includes AO from their
  rolls; nothing on a band shades another part of it, so there's no AO).
- **Dye:** Cloth_Primary everywhere, fixed to the Faerun Colors Heartwarder pink [1.0, 0.521, 0.625], as on the
  warmers and the leotard, so the three pinks match (§12.11). The cut-out shader's 128 px clear block sits at
  x 1920, y 1504 (0.39% of the map).
- **Approved 2026-11-23** (user: "Go ahead").

## 18. Sweatbands stage 7: export (2026-11-23)

`tools/export_aerobics.py --item sweatbands` joins the headband and the wristbands (the export list matches
`AER_Sweatbands`) into `HUM_F_ARM_AerobicsSweatbands_Body` and writes `projects/aerobics-sweatbands/art/mesh/HUM_F.glb`,
replacing the crude test band's. No n-gons to split.

Gate [measured]: 0 folded UV triangles; `check_garment.py` in the export scene, 0 FAIL
(`projects/aerobics-sweatbands/review/export-check.json`, density 3,387 texels/m). Its three WARNs are planned:
- 37% of the texels are shared: the right wristband uses the left's UVs (stage 5).
- 2,496 triangles wound against their side: the right half of the headband (96 × 26 quads, half of 4,992
  triangles), against the right wristband's mirrored winding. The headband is one ring with unique UVs, so this
  is reported, not refused.
- 1,570 faces facing the skin: the bands' inner faces.

The GLB reads back at 6,049 vertices for 11,520 triangles (16-bit indices), 82 joints, no images.

## 19. Sweatbands stages 8 and 9: build and deploy 1.0.0.14 (2026-11-23)

The user: "Proceed". The bundle went from 1.0.0.13 to 1.0.0.14; `dist/AerobicsInstructorOutfit.pak` is 16.1 MB. Checks on
the build:
- the pak holds `HUM_F_ARM_AerobicsSweatbands_Body.GR2` and its four maps (2048, 12 mips: BM BC3 sRGB, NM DXT5, PM and
  MSK DXT1) beside the leotard's and footwear's;
- the Materials bank names `CHAR_BASE_AlphaTest_2S`, binds MSKColor and holds Cloth_Primary Heartwarder
  (1.0, 0.5205, 0.6246);
- `meta.lsx` at 1.0.0.14 (Version64 36028797018963982); the sweatbands' template `ff69a61b-…` and handles are
  unchanged (`outfit.json` untouched).

Deployed with `python outfit.py deploy projects/aerobics`, BG3 closed. `inspect_build.py deployed`: the installed pak
matches the build, one mod-list entry at 1.0.0.14, 38 other entries kept.

**To check in game:** the rib and its pink beside the leg warmers; the headband's fit on a few heads and hairstyles;
the wristbands while walking, running and in the idle; the wristbands' two soft folds (keep or drop).

**In game (the user, 2026-11-23):** "The bands come off looking like rubber. ... The leg warmers look pretty accurate as
sock-like material." Their maps are the warmers' [measured]: roughness 0.765 on both, rib height scale 0.425 mm against
0.415, mean NM tilt 11° on both. BM 0.85 against 0.77: the warmers' AO from their rolls. What differs is the surface
under the maps: the warmers' six irregular rolls, 8–12 mm deep (§12.5), against an even 5 mm slab with round edges,
the same all the way round. My reading: the rib is NM-only, 0.4 mm deep on 5 mm wales, and it fades into the
coarse mip levels at play distance; the smooth slab and its even sheen are what's left. On this outfit, the warmers'
first, even rolls "read as stacked tyres" (§12.5).

## 20. Sweatbands surface: terry (2026-11-23)

The user: "I feel like the bands should be more of a fuzzy material. so maybe we should look for a different
texture?" Real sweatbands are terry; §9 called these terry before §13.3 took the warmers' knit.

- **Source** [doc]: Poly Haven `terry_cloth` (CC0; "plush looped fibers"), downloaded with the user's yes: 2k diffuse,
  16-bit displacement, roughness and AO (md5 checked) in `reference/cc0/polyhaven_terry_cloth/`. Rejected:
  `polar_fleece` (pilled blanket fleece) and ambientCG Fabric020/021 (tagged towel, but woven and flat).
- **The scan** [measured]: a 367 × 363 mm tile at 0.18 mm a pixel. Loops are 0.7–1.4 mm (autocorrelation), and 95%
  of the height lies at 1.2–10 mm wavelengths: 4–33 of the bands' texels. It tiles cleanly, and its AO follows its
  height (correlation 0.79).
- **Built** (`tools/texture_aerobics_sweatbands.py --material=terry|terry-rib`; `knit` still rebuilds 1.0.0.14's
  maps byte for byte):
  - the scan at real size round each band, each band from its own place in the tile;
  - the tile doesn't divide the rings, so over the last 20 mm before each seam it fades into its copy one ring
    round, contrast kept: no line at the seams on the sheet;
  - tone 0.95 × the scan's relative colour × its AO (BM mean 0.81);
  - roughness 0.85 + half the scan's spread [mine; the knit wears 0.765];
  - the loops' height scaled to a 14° mean NM slope [mine; the knit 11°];
  - `terry-rib` adds a soft, flat-topped rib on the knit's even wale counts, 6° on its own, valleys 8% darker
    [mine]; together 15–16°.
  - The wristbands' two soft folds stay in both.
- **Height steps:** 17 (terry) and 141 (terry-rib). They are single steep loops (mean slope 41–44°), not lines; 1
  and 8 of them lie within 2 mm of a seam.
- **Review:** `projects/aerobics-sweatbands/review/stage6-surface-compare.png`. Rows: A the knit as shipped, B terry,
  C terry over the rib. Views: close, the headband's and wristband's seams, and about play distance (1.9 mm a pixel).
  The renders didn't show the knit's rubber look either, so the game decides.
- **The user picked B, plain terry** ("B looks best in that example"). It is now the script's default. The item's maps
  in `art/textures/` are B's (byte-identical to the candidate), with the report in `stage6-texture-report.json`.
  `stage6-textured.png` still shows the knit. The mesh is unchanged, so stage 7's GLB stands.
- **Build and deploy 1.0.0.15** (2026-11-23; the user: "It's closed, proceed"). The bundle went from 1.0.0.14 to
  1.0.0.15 (Version64 36028797018963983). The pak is 16.6 MB, and the sweatbands' four maps were rebuilt from the
  terry PNGs (2048, 12 mips, the same formats as before). `inspect_build.py deployed`: the installed pak matches
  the build, one mod-list entry at 1.0.0.15, 38 others kept. To check in game: does the terry read as fuzzy cloth
  rather than rubber, close up and at play distance?

## 21. Sweatbands without the vanilla underwear, 1.0.0.16 (2026-11-23)

**In game on 1.0.0.15 (the user):** "The bands look better. Still kind of rubber-like but probably 'good enough'." A
line showed on the leg with the item on, and the vanilla underwear showed with the bands: "I am thinking we need to
remove this entirely? The model would effectively be naked if they just wore the headband/armband item only."

- **Why it was there:** §13.3's default [mine]. `keep_parent_visuals` listed Larian's HUM_F underwear
  (`ad2ae2dd-…`, `HUM_F_CLT_Humans_Underwear_A`, from `Underwear_Humans_A`) after the bands. It is the leg line's
  likely source: the vanilla shorts' leg edge. That is my reading, to be confirmed in game.
- **Change:** `keep_parent_visuals` removed from `projects/aerobics-sweatbands/outfit.json`, so Body Type 1 lists only
  the bands (`71c82e8e-…`). The template no longer names `ad2ae2dd` anywhere. Races the item isn't fitted for still
  draw the parent's vanilla underwear (the builder's rule for unfitted bodies). The bands alone leave the body bare,
  as the user expects.
- **Description** (English, same handle in the module XML and the LOCA): "A pink terry headband and wristbands. They
  take the Underwear slot, so wear them under camp clothes. Fitted for Body Type 1 (...)". It is provisional; the
  wording is for the text stage.
- **Build 1.0.0.16** (Version64 36028797018963984): 77 tests pass. Deployed 2026-11-23 (the user: "It's closed, deploy
  it"); `inspect_build.py deployed`: the installed pak matches the build, one mod-list entry at 1.0.0.16, 38 others
  kept. To check in game: the leg line gone; the bands alone leave the body bare; the bands still show under the
  leotard.
- **In game (the user, 2026-11-23):** "The line is gone and the bands look good, commit it". The leg line was the
  vanilla underwear's. Wording and icon are left for the text stage.

## 22. Icons (2026-11-23)

The user: "Next we need to create icons for the 3 items and bag ... for the bag icon let's go with a gym bag." The
brief is `projects/aerobics/icon-brief.md`, written on Derethee's model.

- **Reference renders:** `tools/render_aerobics_icon_refs.py` uses Derethee's camera, lights and preview material.
  It writes each project's `review/icon-reference.png` and a 64 px copy. The corners are clear and the subject
  fills 92%.
  - The headband and wristbands sit far apart on the body, so they are arranged as a set: the headband levelled
    (turned whole by the 12° its forehead line rises) and the wristbands upright in front of it.
- **Colours** [measured]: the mid-tones are the BM tone times the default dye, from the texture reports.
  - leotard `#EFB3C2`, warmers `#C4929E`, bands `#CE99A7` (all Heartwarder);
  - belt and uppers `#D8D8D8`;
  - buckle, slider and soles `#DCD7CD`;
  - eyelets `#B0B0B0`.
- **Bag** [mine, apart from the gym bag]: a 1980s turquoise (`#1E9C9C`) nylon barrel duffel with white piping and
  black handles, the outfit spilling from its open zip. Turquoise sets it apart from the all-pink-and-white item
  icons; purple (`#5E3A8C`) is the alternative.
- **Files:**
  - `art/icon/AerobicsLeotard.png`, `HighTopsAndLegWarmers.png`, `HeadbandAndWristbands.png`;
  - the bag: `projects/aerobics-leotard/art/container-icon/AerobicsInstructorBag.png`
    (`Item_LOOT_AerobicsLeotard_Bag`).
- **The user's icons arrived (2026-11-23):** four 1024 × 1024 RGBA PNGs, with no metadata to strip.
  - Every corner is at alpha 0; the objects are at alpha 250–253, as Derethee's are. They fill 92–94% of the
    square along the longer side.
  - Checked against the items: the pale pink leotard has its white belt and buckle; the white high-tops have
    plain tags, laces, off-white soles and rolled warmers; the terry ring stands with two tapered bands; the
    turquoise duffel has the leotard, a high-top with its warmer and the headband spilling out. No logos or
    lettering.
  - At 64 px the four read apart: a body shape, white shoes under pink, a pink ring and tubes, a turquoise bag.
- **Build 1.0.0.17** (Version64 36028797018963985): each template names its own icon (`Item_ARM_AerobicsLeotard`,
  `Item_ARM_AerobicsFootwear`, `Item_ARM_AerobicsSweatbands`, the bag `Item_LOOT_AerobicsLeotard_Bag`). The sheets
  are 64 × 64 DXT5, and the leotard's is 128 × 64 with the bag's cell second. The tooltips are 380 px DXT5 and the
  controller icons 144 px BC7, with their low-res copies. Deployed 2026-11-23 (installed pak matches the build,
  one profile entry at 1.0.0.17, 38 other mods kept).
- **In game (the user, 2026-11-23):** "everything checks out fine in-game": the item icons, the tooltips and the bag
  in the Tutorial Chest.

## 23. Text (2026-11-23)

The user: "correct any out of place text". Four descriptions were written before the look changed. Each is now
changed under its existing handle, with the same text in the module XML and the global LOCA (checked in the
build's `src`). The item names and the footwear's description were already right and stay.

- **Bundle** (the Mod Manager text, 246 of 250 characters). Old: "glossy hot-pink ... with a purple belt", and the
  bands weren't named. New: "A 1980s aerobics instructor's outfit: a pale pink high-cut leotard with a white belt,
  white high-tops with pink leg warmers, and a terry headband and wristbands. For Body Type 1 (humans, elves,
  half-elves, drow, tieflings). In the Tutorial Chest."
  - It has 4 characters to spare, so the next body needs a cut, as Derethee's did: "1980s aerobics outfit" for
    "1980s aerobics instructor's outfit" frees 13.
- **Aerobics Leotard.** Old: "A glossy hot-pink ... and a purple belt". New: "A pale pink 1980s aerobics leotard in
  cotton jersey, cut high at the hips with a deep V front and a scooped back, worn with a glossy white belt. Camp
  clothing fitted for Body Type 1 (...)". The cloth is matte jersey since 1.0.0.7 and the belt glossy (roughness
  0.25) since 1.0.0.6.
- **Headband and Wristbands.** Old (provisional, §21): "A pink terry ... so wear them under camp clothes". New: "A
  pale pink terry headband and wristbands. They go in the Underwear slot in place of underwear, so wear them under
  camp clothes such as the Aerobics Leotard. Fitted for Body Type 1 (...)". Since 1.0.0.16 they replace the
  underwear (§21).
- **Aerobics Instructor Bag.** Old: "... Camp clothing fitted for Body Type 1"; the bands aren't camp clothing. New:
  "... Clothing fitted for Body Type 1 (...)". Its name stays: Derethee's basket is also just "Derethee Bag".
- **Build 1.0.0.18** (Version64 36028797018963986). Deployed 2026-11-23 (installed pak matches the build, one
  mod-list entry at 1.0.0.18, 38 others kept).
- **In game (the user, 2026-11-23):** "The text looks right in game, commit it".

## 24. mod.io thumbnail brief (2026-11-23)

The user: "look at this `Derethee-items-explained-1920x1080.png` image. This will be our standard mod.io thumbnail
style. I want you to create a base instruction guide template that I can hand to an image AI model".

- **Template:** `docs/modio-thumbnail-template.md`. Part 1 is for whoever fills it in: the fields, panel layouts
  for one to six items, what to attach, and the checks. Part 2 is the brief for the image model.
- **Measured from the Derethee image** [measured]:
  - **Frame:** the gold border sits 6 px in from each edge.
  - **Title:** y 15–105, gold #E19F4B–#FEE7B3, over a crimson glow #230505.
  - **Tagline:** y 115–155, in #F3E6BA, with gems #C6131C either side.
  - **Rule:** at y 180.
  - **Panels:** y 205–1020. The tall panel runs x 645–1133; the two on the right x 1195–1810, at y 204–580 and
    591–1019.
  - **Labels:** #F8E9C5, about 40 px tall. The inside of a panel is #1A1008.
- **Filled copy:** `projects/aerobics/thumbnail-brief.md`. It uses Derethee's three-item layout: the leotard tall
  on the left, the high-tops and the bands stacked on the right. Mine: the tagline "Leotard. High-tops.
  Sweatbands.", the leader line from the buckle, and the file name.
- **The icons are the outfit's reference** (the user: "The image model will reference the icons to generate the
  thumbnail"). The model gets the Derethee image for style and the three icons, with no screenshots. So the
  character is described in words. Mine: an original slim, athletic woman with a high ponytail that keeps the
  headband clear. Each brief also says where each item sits on her (`{{WORN}}`).
- **The brief names the files** (the user: "you'll point the image model instructions to where the location of the
  icons exist for that particular outfit"). Nothing is attached. Part 2 lists the style reference's path and each
  item's icon path (`{{ICON_FILES}}`), relative to `C:\src\Outfits`. It ends with a Delivery section: the output
  path (`{{OUTPUT_FILE}}`), drafts in the ignored `temp/<bundle>/thumbnail/`, the spelling and 320 × 180 checks,
  and the metadata strip.
- **The thumbnail arrived (2026-11-23):** `projects/aerobics/art/modio/AerobicsInstructorOutfit-items-1920x1080.png`,
  1920 × 1080 RGB PNG, 2.38 MB, no metadata, the only file in `art/modio/`.
  - **Text:** the title, the tagline and the three labels are spelled exactly.
  - **The character:** she wears each item in its place (headband on the forehead, a band on each wrist, the
    warmers over the high-tops, the belt at the waist) and nothing else. Her hands have five fingers each.
  - **At 320 × 180:** the title reads, and the character and all three items are recognisable.
  - **Small differences, at full size only:**
    - The bands' terry is drawn as an embossed maze pattern, not the icon's fine loops.
    - The panel's buckle has a brass tint; the game's is off-white `#DCD7CD`.
    - The pinks are a little warmer than the icons' (leotard panel median `#DF8898`, icon `#D893A8`).

## 25. mod.io release (2026-11-23)

The user: "now let's create a toolkit mod and package this all together to publish to mod.io". The steps are the
skill's `references/release.md` §3 and `docs/windows-workflow.md`, "Publish through the Larian Toolkit".

- **Toolkit project:** none yet. The `Data/Projects` and `Data/Mods` folders hold no Aerobics folder.
- **Toolkit project created** by the user (2026-11-23): `AerobicsInstructorOutfit_0349b8c4-e561-6a37-99c4-800ad3af9ee5`.
  - The bundle adopted the folder and UUID. Build 1.0.0.19 was synced to the workspace (all 60 files match).
  - The old dist pak moved to `dist/retired/`.
  - Details are in `docs/validation.md`, "Aerobics Instructor Outfit Toolkit identity, 1.0.0.19".
- **Publish Local 1.0.0.20 audited** (2026-11-23):
  - Only the expected differences: no top-level `.loca`, a re-saved `metadata.lsf`, and the Toolkit's `meta.lsx`.
  - The old pak and its profile entry are retired, with backups; the new module is enabled at 1.0.0.20.
  - Next, the in-game test.
- **In game on 1.0.0.20 (the user):** the headband and wristbands don't show on tieflings; the vanilla underwear
  does.
  - **Cause:** the underwear parent lists Tiefling Female with her own underwear.
  - **Fix:** the builder's `SAME_BODY` rule (`docs/windows-workflow.md`, race map) gives her the bands. Built as
    1.0.0.21 and synced; nothing else changes.
  - **Publish Local 1.0.0.22:** audited 2026-11-23 (58 of 61 files identical, plus the expected three; the
    tiefling mapping is in the pak). The profile entry was raised, with a backup (`docs/validation.md`).
  - **In game on 1.0.0.22 (the user, 2026-11-23):** "The bands show on tieflings now".
  - Then: female humans, elves, half-elves and tieflings "all look correct". The listing's race tags are set
    (review question 1 settled).
- **Listing:** `projects/aerobics/publishing/modio-listing.md` (draft), with `modio-description.html` built from
  it. The summary is `bundle.json`'s description, 246 characters. Six review questions.
- **Next:**
  1. ~~The listing's review questions~~: all settled 2026-11-23 ("your defaults are good").
  2. ~~Publish~~: published by the user 2026-11-23 as 1.0.0.23, mod.io ID 6549683. The uploaded pak was
     audited (the tested 1.0.0.22 content), backed up, and the profile entry raised (`docs/validation.md`).
  3. ~~The page on mod.io~~: done by the user 2026-11-23 ("The mod.io page is done"). The release is complete.

## 26. The headband and the wristbands as items of their own (2026-11-29)

The user: "It would be just two new items in the same pak ... that's all we're doing". Players can wear either
piece without the other; the set stays as it is. All three use the Underwear slot, so a character wears one of them:
the headband, the wristbands, or the set.

- **Projects** (`python outfit.py new`, fresh UUIDs and handles): `aerobics-headband` ("Terry Headband",
  `ARM_AerobicsHeadband`) and `aerobics-wristbands` ("Terry Wristbands", `ARM_AerobicsWristbands`). Both: HUM_F,
  `kind` underwear, no `keep_parent_visuals` (as the set since 1.0.0.16, §21), loot `none`. Their material and four
  maps are byte copies of the set's, since the pieces keep the set's UVs. Names [mine], offered and not changed.
- **Text:** "A pale pink terry headband." and "Pale pink terry wristbands." The bag's description adds "with a
  Terry Headband and Terry Wristbands to wear on their own". The bag's loot table draws all five.
- **Export** (`tools/export_aerobics.py`): `headband` and `wristbands` export their piece from `AER_Sweatbands`
  (`PART_OF`). The headband alone is all `Head_M`, which the builder refuses, so vertex 20 (inner face, back of the
  head) takes 2/255 of `Neck_M`: at most 0.9 mm of stray in a 60° head turn (handbook, 2026-11-29). Triangles:
  4,992 and 6,528, the set's 11,520 split. The export checks warn as the set's did (shared mirrored UVs, the tubes'
  inner walls).
- **Build 1.0.0.26** (Version64 36028797018963994): the templates match the set's apart from the icon, tieflings
  included; the headband GR2 is skinned (flags 16, `Neck_M` and `Head_M`). The pak grew from 19.3 to 24.5 MB, the two
  texture copies. Deployed 2026-11-29 with BG3 closed; the installed pak matches the build; the 1.0.0.25 Publish
  Local pak is kept beside it as `.pak.pre-outfits`.
- **Icons:** the items show the vanilla placeholder until the user's arrive. Reference renders are each project's
  `review/icon-reference.png` (`tools/render_aerobics_icon_refs.py --item=headband|wristbands`); the brief's new
  section is `projects/aerobics/icon-brief.md`, "Terry Headband and Terry Wristbands".
- **To check in game:** both items are in a new bag, each draws alone (the headband moves with the head), and on a
  tiefling. Untested: whether a bag already opened in a save gains the two items.
- **In game on 1.0.0.26 (the user, 2026-11-29):** "It looks correct". Whether a bag opened before the update gains the
  two items wasn't reported (listing review question 8).
- **Icons:** the user's `TerryHeadband.png` and `TerryWristbands.png` arrived 2026-11-29: 1024 px RGBA, clear corners,
  93% fill, no metadata; a ring and a pair of tubes in the set icon's style. In the next build.
- **Listing** updated 2026-11-29 (the user: the release text, not the thumbnail): the two items in "What's in the
  bag" and the Underwear-slot bullet, the hairstyle caveat dropped, an update note drafted
  (`publishing/modio-listing.md`, "Next update"). The mod.io update waits for the user's word.

## 27. The maker's badge on the back keeper (2026-11-29)

The user: "let's update the rear of the belt to have the djgLXXII signature brand. We probably need to widen the
plastic buckle thing to accomodate". The badge (`shared/badge`, `badge-natural20.png`) is 57 x 23.5 mm, its
lettering 47 x 14.8; the keeper was 20 mm wide.

- **Stage 3, trial (unsaved):** `tools/create_aerobics_belt.py` builds the keeper 60 mm wide [mine: the badge's 57 and
  a little room], same height (it wraps the 25 mm band), 12 spans across, carried onto the belt's curve (the belt
  falls 1.1 mm behind a straight line at 28 mm from the middle and 2.8 at 40, so a flat plate would stand off it).
  Its outer face over the band is AER_Region 2, the badge's place: 58.8 x 24.3 mm flat. The ends are closed by quads:
  one 30-sided cap fanned into chords through the bend and crossed the leotard 52 times. Belt and buckle unchanged
  to the vertex; 0 crossings; slider-belt 0.22 mm, slider-leotard 0.34 (as before). 1,016 triangles (was 268).
  Review: `stage3b-keeper-badge.png` (workbench tints; region 2 grey), `keeper-badge-finishes.png` (the badge to
  scale on the face: A pressed in and a touch darker, as Sock Hop and Y2K; B printed in the leotard's pink, which
  would follow its dye). The 1.0.0.26 belt report is kept as `stage3b-belt-1.0.0.26.json`.
- **After approval:** save (backup first), re-skin (the keeper follows the belt and leotard per vertex, no change to
  the script), the leotard's UVs with the face at about 10 texels/mm (Sock Hop's `--badge` move), the texture with
  `texlib.decal`, export, build 1.0.0.27 with the new icons, install.
- **Done, 2026-11-29 (the user: "go with A, save it and build it"):**
  - Saved and re-skinned (backup `aerobics-pre-keeper-save.blend`); the pose check is clean apart from bend-back-24
    (0.2 mm, inside the keeper's thickness) [measured], `stage4-leotard-poses-keeper.json`.
  - UVs: `tools/uv_aerobics_keeper.py` lays out only the keeper, in room the other islands leave, and moves nothing
    else (backup `aerobics-pre-keeper-uv.blend`). The face is one island in a new group "badge" at 10,000 texels/m
    (603 x 249 px); the rest of the keeper is at the vinyl's 3,526. Gate clean: 0 overlaps, 0 flips, fill 45.2%
    (was 41.3%). The 1.0.0.26 report is kept as `stage5-uv-1.0.0.26.json`.
  - Texture: badge A on the face (`BADGE_` in `texture_aerobics_leotard.py`): pressed 0.17 mm, roughness +0.14,
    the face's pebble at 0.15. **Darker 0.40, not Sock Hop's 0.20** [follows from A's preview]: A's preview drew the
    letters at 0.79 of the face, and the game reads BM as linear, so 0.20 showed as 0.90 as built and the letters all
    but vanished on the white; 0.40 shows as 0.79 [measured on the as-built preview albedo]. NM, PM and MSK are
    unchanged on every texel of the leotard, belt and buckle; the BM changed only within 56 mm of the back middle,
    the AO of the wider keeper [measured against the 1.0.0.26 maps, kept in
    `reference/game/workbench/build-aerobics-tex-1.0.0.26/`]. Review: `stage6-keeper-badge.png` (as built, flipped
    left to right as the game shows it).
  - Export: the leotard item 10,759 vertices, 20,604 triangles (was 10,385 and 19,856).
  - **1.0.0.27** built with the Terry Headband and Terry Wristbands icons (the user's art) and installed
    2026-11-29 (pak sha256 `790a5e55…`, profile 1.0.0.27). The user, after the install: "That all looks great"
    (2026-11-29). `docs/validation.md` has the record.
  - Publish Local: a first run packed the unsynced Toolkit workspace (2026-11-25 content, 1.0.0.26, stale); after the
    sync, **Publish Local 1.0.0.28** audited (the 1.0.0.27 content, expected differences only) and the profile raised,
    2026-11-29 (`docs/validation.md`). The mod.io Publish waits for the user.
