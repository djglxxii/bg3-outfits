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
| `Leather_Secondary` | — | cupsole, outsole |
| `Cloth_Tertiary` | — | tongue tag |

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
