# Mosh Pit Outfit: stage 1 plan

2026-11-27. Nothing gets modelled until you confirm this plan. The open questions are in §10, each with the
default I'd use.

## Agreed (2026-11-27)

- **Name:** Mosh Pit Outfit (your pick).
- **Split (your call):** three vanity items, none with an armour class.
  - Camp clothes: crop top with its pins, cutoffs, belt.
  - Underwear slot: the arm and thigh pieces.
  - Camp shoes: the boots.
- **Item names (your picks):** Mosh Pit Crop Top and Cutoffs, Mosh Pit Wraps and Glove, Mosh Pit Buckle Boots.
- **Projects:** `projects/mosh-pit` (bundle `MoshPitOutfit`), `mosh-pit-top`, `mosh-pit-wraps`, `mosh-pit-boots`.
  Stage 0 is done.
- **This plan, with every default in §10** (you, 2026-11-27: "I'll go with your recommendations. Proceed"). That means:
  - the badge burned into the belt at the centre back;
  - the boots at their drawn height, with `shins` drawn under them;
  - a faint nipple outline on the crop top;
  - the top item first, then the boots, then the wraps;
  - no rough test build.

  The [mine] numbers stay proposals until each stage's review.

Labels on numbers:
- **[spec]:** from the fitter's `reference/spec.md`. It calls its own targets working estimates.
- **[measured]:** read today from the local HUM_F body or game data.
- **[doc]:** from `docs/` or the skill.
- **[mine]:** my proposal, until you confirm it.

## 1. The reference

The fitter's set is in `projects/mosh-pit/reference/`. It holds `spec.md`, `references.md`, the source picture
(`source/outfit.jpg`) and 21 images. The two fit diagrams are in the ignored `reference/game/mosh-pit/`, because they're
drawn on the game-derived body sheets.

What makes this set different from Y2K's and Sock Hop's:
- **It is drawn on HUM_F itself.** Heights are already on her body at 1 px = 1 mm in the rest pose, so there's no sheet
  scale to solve and no figure to slim (`reference-matching.md`, "Scale a drawn sheet by the body under it").
- **It has an edge table:** every hem, strap and opening comes with a height, width and ease [spec].
- **It has off-body views of every piece** (images 15–21), plus technical flats (05) and swatches (23).

Its views disagree in one place:
- **Boots.** The technical flat (05) puts all four straps on the shaft. The spec, the boots-as-worn sheet (14) and the
  construction sheet (12) run the lowest strap diagonally over the instep. **I follow the spec and 14** [mine].
- Everything else I checked agrees: four buckles per boot on the outer side, the glove and strap on the right, the
  wrap and bracer on the left, the pins and tapes.

The source's haircut, makeup and expression are the character's, not the outfit's (§9).

## 2. Items and slots

| Item | Contents | Slot | Project |
|---|---|---|---|
| Mosh Pit Crop Top and Cutoffs | V-neck crop top, 5 pins, cutoffs (pocket bags, fringe, rips), belt | camp body (`ARM_Camp_Body`, VanityBody), no AC | `mosh-pit-top` |
| Mosh Pit Wraps and Glove | right glove, right forearm strap, left striped wrap, left bracer, 2 narrow thigh tapes, right crossed thigh wrap | Underwear (`ARM_Underwear`), no AC | `mosh-pit-wraps` |
| Mosh Pit Buckle Boots | pair of four-buckle boots | camp shoes (`ARM_Camp_Shoes`, VanityBoots), no AC | `mosh-pit-boots` |

All three come in one bag in the tutorial chest, as before ("Mosh Pit Test Bag" until it's named at the icon stage).

**The wraps take the character's underwear off,** as the Aerobics bands do [doc]. Worn with the top, nothing changes:
the top hides the bra and panties anyway (§5.3). Worn alone, the body is bare apart from the wraps. The listing will
say so.

## 3. Bodies

HUM_F (Body Type 1) only. Each parent's race map, printed today [measured]:
- **Camp body and camp shoes** list only bodies with their own meshes. So human, elf, drow and half-elf women, and
  tieflings, reach the HUM_F fit through `DefaultParent`.
- **Underwear** lists the four tiefling races with their own underwear. The builder already gives them the fit by name
  (`SAME_BODY`; Aerobics 1.0.0.20).
- **Everyone else** wears the slot's vanilla look:
  - all male bodies;
  - Body Type 3 and the half-orc;
  - githyanki, dwarf, halfling, gnome and dragonborn women.

Other bodies come later, on request, as Derethee's did.

**No skin pieces are planned (§5.3), so tieflings need no skin twin.** The cutoffs leave the thighs to the body, so a
tiefling's own skin shows there.

## 4. What the set shows

Heights are above the bare sole, in cm, from the spec unless marked. In game the bare sole is at z −0.0068 [doc].

### 4.1 Crop top and pins

| Part | What the set shows | Mesh / texture |
|---|---|---|
| Body | fitted, sleeveless pull-on, worn indigo-black stretch twill; dry creases, abraded highs; a vertical line on the left front | mesh: a plain shell, as the Y2K tee; creases and wear in NM/BM |
| Shoulders | two broad sections, 6.6 wide, 154.0 at the neck to 153.0 outside | mesh |
| V-neck | deep: 154.0 down to 141.1, 10.5 wide at the top; narrow, slightly ragged facing | mesh: turned edge; raggedness in BM alpha |
| Back | a shallow scoop down to 151.2, two side seams, plain [spec: inferred] | mesh; seams NM/BM |
| Armholes | close, 153.0 to 141.5 | mesh: turned edges |
| Hem | curved crop: 127.0 at the front centre, 124.2 at the sides, 125.2 at the back; doubled edge, a few loose threads | mesh; threads in BM alpha |
| Shaping seams | a pair below the bust, the left one clearer | NM/BM |
| Pins | 5 round pins, rims and domed faces, 0.25 thick: yellow circled-A 7.1 (left chest); on the right, dark pins 2.9, 2.2 and 3.3 with silver rims, and a 3.7 colour pin; centres in the spec | mesh: discs with rims; art in BM |

The circled A is a generic symbol [spec]. The right pins' motifs are painterly and illegible in the source, so I draw
simple pale marks on dark fields, and no logos.

### 4.2 Cutoffs and belt

| Part | What the set shows | Mesh / texture |
|---|---|---|
| Waist | low-rise: 108.2 at the front centre, 112.3 at the sides, 111.0 at the back | mesh |
| Front | two scoop pockets, a coin pocket on the right, a fly with topstitching to 97.3 | mesh steps at the pocket edges; stitches NM/BM |
| Back | yoke (106.8 sides, 104.8 centre), two patch pockets 10 wide, 104.0–97.5 | pockets: mesh steps |
| Loops | five: two at the front, one at the centre back, one at each rear quarter; 1.1 × 5.2 | mesh |
| Leg openings | raw diagonal cut rising to the outer thigh: right 102.0 outer, 94.5 inner; left 101.0, 93.8 | mesh |
| Fringe | free warp and weft ends 0.4–2.0 long, longest at the inner front | alpha-cut cards (BM alpha), as Derethee's scallops |
| Rips | a large layered one on each front (~10 right, ~9 left) with pale weft threads across; small abrasions | holes in BM alpha with threads left standing; the skin shows through [spec] |
| Pocket bags | ivory cotton corners showing 3.5 (right) and 4.1 (left) below the outer front hem | mesh: thin panels |
| Belt | near-black leather, 4.3 wide, 0.35 thick, over the waistband through the loops: 103.6–107.9 at the front | mesh |
| Buckle | aged silver, 6.6 × 5.5, single prong, centre front; the end tucked through a front loop, five holes | mesh |

### 4.3 Wraps and glove

| Part | What the set shows | Mesh / texture |
|---|---|---|
| Right glove | black soft-gloss leather, five full fingers, a looser cuff about halfway up the forearm (129.0); fits the open hand | mesh |
| Right strap | 2.9 wide band at 132.0–133.8, small buckle on the outer forearm, bare skin between it and the cuff | mesh |
| Left wrap | from 140.8 (low upper arm) past the elbow to under the bracer (126.4): two interleaved strips, 8 dark and 7 ivory crossings, 1.6–2.2 each, ragged edges | mesh: overlapping bands; edges in BM alpha |
| Left bracer | glossy black cuff 121.8–127.3, five oblique ridges, four thin brass arcs, six rivets, a 1.6 ring on the outer edge; bare hand | mesh |
| Thigh tapes | right: 1.6 wide, 89.7 outer down to 85.7 inner; left: 1.3 wide, 82.0 outer down to 78.1 inner | mesh: bands round the thigh |
| Right crossed wrap | 4.8 wide strip in two passes forming a shallow X, 64–80, above the knee | mesh: two oblique bands |

### 4.4 Boots

| Part | What the set shows | Mesh / texture |
|---|---|---|
| Shaft | mid-calf: opening at 36.7 front, 35.4 outer, 35.6 back; rolled uneven rim; high tongue | mesh |
| Straps | four, all buckling on the outer side: three across the shaft (centres 32.3, 25.6, 18.9), the lowest diagonal over the instep (11.9); 3.2–3.4 wide; tails 1.2–1.7 | mesh, rigid with the shaft |
| Buckles | rounded rectangles 3.1 × 4.2, single prong, aged silver | mesh |
| Toe | round, broad toe cap with a seam at 6.3 | mesh step; seam stitches NM/BM |
| Sole | 27.8 long, 11.5 at the ball, lugged; heel block 4.8 tall, platform 3.2 at the toe | mesh |
| Leather | black, scuffed soft gloss with pale crackle wear | BM/NM |

## 5. Plan decisions

### 5.1 The boots can't lift her

**A heel can't lift the character** [doc]. The ankle stays where it is, so the sole is built from the floor up
round the fixed foot. The spec measures the boot from a foot lifted 3.2–4.8 cm. In game, the shaft keeps its place
on the leg, at 36.7 cm over the bare sole. The boot therefore stands 36.7 cm from the floor, not 41.5, and the toe box
over the platform is shallower than drawn. Derethee's platform boots work the same way [doc].

The foot inside is hidden (`feet`), so the platform can fill the space the foot would take. **The cost is the floor:** a
boot that moves with the shin sinks its toe into the ground in some poses. In the sneak, the Sock Hop shoe's toe sank
47–64 mm, against 11 for the bare foot [doc]. I'll measure this boot against that shoe and tell you before the build.

**Length:** 27.8 cm against HUM_F's bare foot of 25.1 [spec; doc]. That's in line with Derethee's boots (279–290 mm).

### 5.2 Offsets

The spec's ease is a real garment's (1–2 mm on the top). Game poses need more [doc]. Mine:

| Part | Off the skin | Why |
|---|---|---|
| Crop top | 4 mm, bridging the cleavage | the Y2K tee's, passed in game |
| Waistband, hips, seat | 5–7 mm (7 at the seat) | `trousers.md` §3; the hip crease bends |
| Leg openings | 5 mm | the spec's 2.5–4.5, plus room for the stride |
| Belt over the shorts | 1.5 mm off the waistband at least | `close-fitting.md` §6 |
| Glove | 1.5 mm, weights copied from the hand | it moves as the hand does (§6) |
| Strap, wrap, tapes | 2 mm | bands round a limb |
| Bracer | 4 mm at the wrap end, 3 mm at the hand | sits over the wrap [spec 4–4.5] |
| Boot shaft over the shin | 5–7 mm at the opening | spec 7 |
| Pins and buckles on cloth | 0.25 mm base rings, rigid | [doc] |

### 5.3 Masks

| Item | Region | Covered by |
|---|---|---|
| Top | `Underwear_Bra`, `Nipple Covers` | crop top |
| Top | `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts`, `ModestyLeaf` | cutoffs |
| Boots | `feet` | boots (the region tops out at z 0.095–0.099 [measured]) |
| Wraps | none | — |

What stays drawn, and why [measured on HUM_F's hide regions]:
- **`Torso`** (z 1.087–1.530) stays drawn: the midriff is bare. That's the Y2K tee's setup.
- **`Thighs`** (z 0.52 up to 1.089 in front, 1.13 at the sides) stays drawn: the legs are bare below the cutoffs. The
  cutoffs and belt lie over drawn skin, as Derethee's shorts and the Aerobics leotard do.
- **`shins`** stays drawn under the boots. Its top edge is at z 0.364–0.371, all the way round. The boot opening, at
  z 0.347–0.360, sits 0.5–2.4 cm below that edge, so masking `shins` would cut a strip out of the leg above the rim.
  The shaft stands 5–7 mm off the shin instead (§10, Q2, has the other way).
- **`hands`, `wrists`, `lowerarm`, `upperarm`:** each region covers both arms. The left hand is bare, and the right
  forearm shows skin between the strap and the cuff, so none of them can be masked. The glove copies the hand's own
  weights at 1.5 mm, so it moves with the skin under it. If fingers still come through in game, the fallback is to
  mask `hands` and draw the left hand as a skin piece. The builder already draws skin pieces, tieflings included.

### 5.4 Materials and dyes

One texture set and one set of dye channels per item. The defaults are the spec's palette hexes [spec], to be
measured again on the reference at stage 6. Each material goes on a channel of its own kind where one is free, so
the game's dyes treat it as cloth, leather or metal. On the top, the three cloth channels are taken, so the
topstitching goes on `Leather_Tertiary`.

| Item | Part | Material (CC0 on disk unless said) | Channel | Default |
|---|---|---|---|---|
| Top | crop top | stretch twill: `denim_fabric_06` or `Fabric060`, picked at stage 6 | `Cloth_Primary` | worn indigo-black `#202033` |
| Top | cutoffs | worn denim, Derethee's recipe on `denim_fabric_04` | `Cloth_Secondary` | washed blue `#344963`; fades as BM tone |
| Top | pocket bags, fringe, torn weft | cotton | `Cloth_Tertiary` | warm ivory `#D8CFC0` |
| Top | topstitching | thread | `Leather_Tertiary` | tan `#8A7455` |
| Top | belt | black leather (`Leather014` or `leather039`) | `Leather_Primary` | soot black `#222223` |
| Top | buckle, fly button, pin rims | aged metal | `Metal_Primary` | pewter `#9E9686` |
| Top | yellow pin face, colour pin's yellow | enamel | `Metal_Secondary` | badge gold `#DABB50` |
| Top | dark pin faces, colour pin art | enamel | `Metal_Tertiary` | white, with the art's colours in BM |
| Wraps | glove, strap, bracer | soft-gloss black leather | `Leather_Primary` | soot black `#222223` |
| Wraps | wrap's ivory strip, both tapes, crossed wrap | matte woven cotton | `Cloth_Primary` | warm ivory `#D8CFC0`, the tapes a shade darker in BM (`#C9BEAB`) |
| Wraps | wrap's dark strip | cotton | `Cloth_Secondary` | indigo-black `#202033` |
| Wraps | strap buckle | metal | `Metal_Primary` | pewter `#9E9686` |
| Wraps | bracer arcs, rivets, ring | oxidized brass | `Metal_Secondary` | `#9A835D` |
| Boots | upper | scuffed black leather with pale crackle wear | `Leather_Primary` | soot black `#222223` |
| Boots | straps | the same leather | `Leather_Secondary` | soot black, so they can be dyed apart |
| Boots | buckles | metal | `Metal_Primary` | pewter `#9E9686` |
| Boots | sole | rubber, `Rubber004` | `Cloth_Primary` | charcoal `#292929` |
| Boots | lining, topstitch | cloth | `Cloth_Secondary` | dark |

- **The colour pin is the one place with colour in a BM under dye** [mine]. Five colours on a 3.7 cm pin can't each
  get a channel. A white default leaves the art as drawn, and a dye tints it. Everywhere else, BM stays grey [doc].
- **Shader:** `CHAR_BASE_AlphaTest_2S` on all three items. The fringe, rips, ragged edges and wrap edges need real
  holes, and the openings, armholes, cuff and boot rim are seen from inside [doc].
- **BM reaches the game as linear** (lighter and flatter than the preview) [doc]. Stage 6 compensates, as on Sock Hop.

### 5.5 Atlas and UVs

- **Top: one 4096 set** [mine]. It has about 0.7 m² of surface, so about 4,000 texels/m (the floor is 1,300). The pins
  get about 10 texels/mm for their art (7% of the map).
  - Unique UVs: the front of the top, the shorts' front (each leg has its own rips, the coin pocket, the fly), the
    belt's front and the badge (§5.7).
  - Mirrored: the backs.
- **Wraps: one 2048 set** [mine]. About 0.2 m², so about 3,800 texels/m. Every piece is one-sided, so it's all unique.
- **Boots: one 4096 set**, as Derethee's boots [doc]. Left and right share UVs, mirrored, as vanilla footwear does.

### 5.6 Triangles

No cap [doc, your rule]. Spend them on outlines, hardware and modelled forms. Estimates [mine]:
- **Top:** 60,000–80,000 (fringe cards and pocket edges are most of it).
- **Wraps:** about 35,000 (the glove's fingers, the bracer's arcs, the wrap's overlaps).
- **Boots:** about 45,000 a pair (Derethee's boots: 40,801).

Each item gets distance versions (LODs) after its export. After each model is approved, I'll count which triangles
actually show and tell you what they cost other players.

### 5.7 The maker's badge

The cutoffs have no leather patch, and nothing on the reference is a natural label. My default [mine] is **the badge
burned into the belt at the centre back.** It's flat leather 43 mm wide, and the 57 × 23.5 mm badge fits with room
for a stitch row (`shared/badge/README.md`). On black leather it reads as a faint maker's stamp, as on the Y2K patch.
Alternatives are in §10, Q1.

### 5.8 Details (`garment-details.md`)

| Detail | Where |
|---|---|
| Top: soft folds under the bust and at the sides, faint wrinkles, abraded highs, twill weave | NM/BM |
| Top: turned edges at the V, armholes and hem; doubled hem; loose threads | mesh edges; threads in BM alpha |
| Cutoffs: whiskers at the hips, fades, horizontal abrasions | NM/BM |
| Cutoffs: topstitching, doubled on the fly and pockets; bar tacks | NM/BM |
| Cutoffs: pocket edges, loops, fly placket, yoke, back pockets | mesh steps |
| Fringe, rips with threads across | BM alpha cards and holes |
| Belt: dark edge finish, holes, keeper | mesh; edge in BM |
| Glove: wrinkles at the knuckles and wrist, rubbed gloss on the ridges, finger seams | NM/PM |
| Wrap: weave, ragged edges, raised overlaps | mesh overlaps; weave NM |
| Boots: shaft panels, toe seam, welt stitching, scuffs and crackle | mesh steps; NM/BM |
| AO under the belt, loops, pins, straps, buckles and wrap overlaps | BM |

## 6. How each item gets made

Method from the skill's guides. The worked examples are named for each item.
- **Crop top:** a shell as the Y2K tee's, bridging the cleavage, with a rounded bust and a faint nipple outline if you
  want one (§10, Q3). The outlines (V, armholes, hem) are each drawn as one smooth curve (`close-fitting.md` §4). Turned
  edges.
- **Pins:** discs with a rim and a slight dome (`meshlib` hardware), placed at the spec's centres on the top. Each is
  rigid, with weights averaged from the top under it.
- **Cutoffs:**
  - The hips come from the body's hull plus ease, with a U-shaped crotch seam (`trousers.md` §3).
  - The legs are cut short along the drawn diagonal.
  - Pockets, fly, yoke and loops are panels cut from the shell (`modelling.md`).
  - The fringe is cards along the raw edge, and the pocket bags are thin panels. All of them are skinned, not
    simulated: they hang within a few centimetres of the thigh [doc].
- **Belt:** a band over the shorts through the loops, its buckle on the band, built last on the finished shorts
  (`close-fitting.md` §6).
- **Glove:** fitted to the open hand, finger by finger, 1.5 mm off, with weights copied from the hand. The cuff flares.
  It's built from rings of our own, not from the body's faces, so its GLB can be committed (the Sock Hop bloomers,
  made from body faces, can't).
- **Strap, tapes, crossed wrap:** bands round a limb (`skinning.md`, "Sort every piece into one kind"), with the
  strap's buckle rigid.
- **Striped wrap:** two strips wound round the forearm's axis, each crossing over the last. The strips are 1.2 mm
  thick [spec], and their overlaps are modelled. The ends are tucked.
- **Bracer:** a cuff with raised ridges, the brass arcs as thin tubes (`accessories.md` §3), rivets, and the ring as
  its own rigid part.
- **Boots:** `shoelib` soles and uppers, as Derethee's boots. The straps are laid on the shaft
  (`modelling.md`, "Straps on a surface"). The buckles and tails are rigid with the shaft, and the toe box sits over
  the platform. Weights follow `skinning.md`, "Closed footwear".

## 7. Order and gates

One stage at a time. I show each result and wait.

| Step | Work | Gate |
|---|---|---|
| 0 | projects, bundle, reference | done 2026-11-27 |
| 2 | workbench `reference/game/workbench/mosh-pit.blend` | armature in Pose Position |
| 3a | cutoffs shell, openings, pockets, loops, fringe, bags | 0 crossings; the hips and crotch checked in the game's loops; review sheet |
| 3b | belt and buckle | as 3a |
| 3c | crop top and pins | as 3a |
| 4–8 | top item: weights, UVs, textures, export, build | the skill's gates |
| 9 | top item in game | your check |
| 3–9 | boots, the same way | your check |
| 3–9 | wraps and glove, the same way | your check |
| 10–11 | record, icons, thumbnail, listing, release | your word |

The cutoffs go first, because they carry the most: a low rise over drawn hips, rips, fringe and bags by the moving
thigh. The wraps go last, because nothing else depends on them.

## 8. Risks

- **Skin through the low waistband or the seat** in the sit, the high step and the sprint. The hips stay drawn. Derethee's
  shorts passed the same way [doc], and the pose gate checks the game's loops.
- **Fringe and pocket bags against the thigh** in the run (knee 95–102°) and the sprint (to 135°) [doc]. They're skinned
  to what they hang from. If they cross the thigh in a pose, they get shorter there.
- **The glove's fingers** in a fist, over a hand that stays drawn. It copies the hand's weights. The fallback is §5.3's
  skin piece.
- **The wrap at the elbow:** interleaved strips fold on themselves when the elbow bends. Checked in the arm poses.
- **The boots' toes in the floor** (§5.1).
- **Tieflings' tails through the cutoffs' seat.** Y2K's jeans were fine on tieflings [doc]. To check in game.
- **Pins on a moving bust:** they're rigid, so each one tilts with the cloth under its centre. The big 7.1 cm pin may
  lift at an edge in the arms-raised pose. Checked at stage 4.
- **Worn alone, the wraps leave the body bare** (§2). That's by design, and the listing says it.

## 9. Out of scope

The haircut, makeup and expression (the character's), and any bodies other than HUM_F for now.

## 10. Questions, with my defaults

1. **Where does the maker's badge go?** *Default:* burned into the belt at the centre back.
   - Or: the d20 alone, at the back of each boot's shaft.
   - Or: no badge on this outfit.
2. **The boots and the `shins` region.** *Default:* keep the drawn shaft height (36.7 cm) and leave `shins` drawn under
   the shaft.
   - Or: raise the opening about 2.5 cm so the rim covers the region's edge, and mask `shins`.
3. **A faint nipple outline on the crop top?** *Default:* yes, as faint as the Y2K tee's (1.6 mm over 8 mm, seen only in
   raking light).
4. **Order.** *Default:* the top item first (cutoffs, then belt, then crop top), then the boots, then the wraps.
5. **A crude test build first?** *Default:* no. Every slot and kind of piece here has already worked in game on an
   earlier outfit:
   - the Underwear slot with camp clothes (Aerobics, Y2K);
   - shorts over drawn hips (Derethee);
   - platform boots (Derethee);
   - alpha-cut edges (Derethee, Sock Hop).

   The one new thing, a glove over a hand that stays drawn, gets its first look in game at the wraps' test build.
