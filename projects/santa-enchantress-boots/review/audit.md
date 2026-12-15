# Garment review: Santa's Enchantress Boots

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit santa-enchantress-boots --stamp`.

## Design

- What it is, in plain words: a pair of black patent knee boots on a slim stiletto with a thin platform (about 16 mm
  under the toe) and an almond toe, a white fur cuff folded over each rim, a buckled strap round the shaft under the
  cuff, an inner zip; worn over sheer black thigh-high stockings, each with a white fur band at its top, a velvet bow
  on the band's outer front and a small gold bell hung from the bow's knot.
- Its part of the costume: camp shoes (the bottom half's footwear and hose, as Harlequin's boots and stockings).
- Could it be cut and sewn: the boot is a moulded patent upper over a last, a sole and heel, a stitched leather strap
  through a square metal buckle and a carrier, a metal zip; the cuff a fur strip sewn into a ring and stitched over the
  rim; the stocking knitted sheer hose with a knitted-in welt under the fur band, the band a fur strip sewn round the
  welt; the bow a ribbon bow stitched on; the bell a cast cup on a jump ring through a thread loop under the knot.
- Would a garment designer do it this way: yes: the knee boot after Larian-style heeled boots (Harlequin recipe,
  matched to the studied Checkmate boot); the fur cuff and stocking band after the Sock Hop collar fur.
- When she moves, what keeps each piece in place: the boot is rigid on the shin (Knee bone, as Dragon Officer's knee
  boots); the cuff is stitched to the rim; the strap is held by its carrier and buckle; the stocking is held up by its
  welt's grip (the band); the bow is stitched to the band; the bell hangs from its ring.
- Where each piece ends: boot rim 49 cm [pack, front readings], cuff 42.3 to 50.6 cm [pack], strap at 39 cm [pack],
  stocking top 77.5 cm with the band 73.5 to 78.1 cm [pack]. The back of the boot and the zip are inferred (the source
  shows the front).

## Fit

- Which pieces hang and which are skin tight: the stocking is skin tight; the boot shaft stands 3.5 mm off the
  reshaped leg, closing to the leg at the ankle; the bell hangs plumb from the knot.
- Where each hanging piece leaves the body: the bell only: plumb from the knot, clear of the band by 8 mm.
- What each skin-tight piece shows of the form under it: the stocking follows the thigh and knee 2 mm off the skin.
- Ease, length and where the edges fall: shaft girth at the calf 117 x 126 mm across (the leg 115 x 126); the rim
  under the knee's crease; the stocking band mid-thigh.
- Each joint a piece crosses: the ankle (the boot is rigid over it: a stiletto boot keeps the foot pointed, as
  Checkmate's has no ankle bone); the knee (the stocking crosses it on the body's own weights; the cuff's fold over the
  rim follows the stocking). Creases at the knee and ankle are for the texture.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Boot upper | stands off | the foot and shin (last-moulded) | over the stocking from 46 cm down (the stocking 0.8 mm inside it) | 2 layers, about 1.5 mm | rolled rim | 49 cm |
| Sole and heel | rigid | the upper | under the upper, joined at the welt | solid | rounded | the ground |
| Strap and buckle | tight on the shaft | carrier at the back, buckle at the outer side | over the upper, 0.3 mm off it | 2 layers, 1.5 mm | bound edges | round the shaft at 39 cm |
| Zip | on the upper | stitched in | in the upper's inner side | 1 | flush | 2 cm under the strap |
| Fur cuff | tight ring | stitched over the rim | over the rim and the stocking above it; its backing under the rim's top | 2, 18 mm deep pile | rolled | 42.3 to 50.6 cm |
| Stocking | skin tight | its welt's grip at the band | under the boot and the band | 1 (sheer knit) | welt under the band | inside the boot (46 cm) to 77.5 cm |
| Stocking band | tight ring | sewn round the welt | over the stocking top | 2, 10 mm | rolled | 73.5 to 78.1 cm |
| Bow | static | stitched to the band | over the band | 2 layers, 1 mm ribbon | bound | on the band |
| Bell | hangs | jump ring through a thread loop under the knot | in front of the bow's tails | cast cup 1.2 mm wall | rolled rim | about 4 cm under the knot |

## Opening

The boot opens by its inner zip from 2 cm under the strap to the ankle; the strap stays buckled (decorative). The fur
cuff is a closed ring on the rim, so it passes over the foot with the boot. The stocking is pulled on; the band and its
welt stretch over the foot and calf.

## Independent review

### Fresh eyes, pass 1 (build v1, 46 renders), 2026-12-14

Faults: (1) no zip shows (close-zip-inner: no teeth or pull, only a ridge); (2) a stepped ridge runs down the shaft's
side from the cuff over the vamp to the toe, reading as a doubled shell; (3) the cuff's fur roll sits in the crease
behind the knee and stands off the shaft: crushed or clipping when she sits or kneels; (4) the bell shows a second
offset cone on its face (close-up only); (5) the strap and keepers read as thin sheets (close-up only).
Could not judge: shaft ease (needs the boot's girths), the band's height and grip, how the roll is sewn to the shaft,
the strap at the buckle and the prong, a thin line at the heel, the bell and tails in motion.
Sound: the stocking skin tight, the shaft close, nothing in a hollow, the bell plumb, the strap tail and keepers, the
sole and heel.
My notes: (1) the zip close-up shows the outer side (buckle in view), so the camera missed the zip: a render fault;
the zip is painted per the plan. (4) the "second cone" is the bow's tails behind the bell. Waiting on the user.

The user (2026-12-14): "fix 2 and 3, leave the rest".
- (2) The ridge: not on the boot. The side views look 3 degrees off square ((-1, .05, .05)), so the other boot, 19 cm
  away, shows about 9.5 mm forward of this one's outline: the "doubled shell" from the cuff to the toe is the far
  boot's edge; in close-toe-front the stepped edge at the right is the other boot. No change to the mesh.
- (3) The cuff at the back of the knee: the roll is 55% thinner at the back (back_w in
  tools/create_santa_enchantress_boot_fur.py), standing about 8 mm off the shaft at the back against 17.7 at the front;
  the fur cards rebuilt, re-skinned; zero crossings at rest; the loops (human and elf) as before: the sprint's deep knee
  bend still takes the calf through the back of the rim, as any rigid knee boot (for the in-game check). Renders v2.


2026-12-15, stage 7: the export now welds fur-card corners under 0.05 mm apart (3 sliver faces), leans the normals of card corners that had no tangent, and merges GLB vertex twins (Divine refused the GLBs). No piece moved; the garment is as reviewed.


2026-12-15, 1.0.0.2: the user on 1.0.0.1: "the shin skin is clipping through the front of the boots". Cause: the boots
hid feet and shins only, so the body's own knee (region 15, z 0.364-0.542), unreshaped, was drawn inside a shaft built
round the reshaped leg: 565 crossing pairs with the boot and 189 with the stocking at rest (pose check, hide=150,36).
Fix (Dragon Officer's and Sock Hop's route, passed in game): the boots hide the knees too, and a skin mesh SE_Leg_Skin
(the leg form's faces above z 0.480, the body's UVs, on her own skin, pulled 1.2 mm behind the stocking up to z 0.505,
fading to none by 0.525) draws the knee in its place, on the stocking's weight field (Knee_* 1.0 at the top, as the
body's own there). At rest: 0 crossings between all meshes. Loops, human and elf (hide=150,36,15): the leg skin
crosses the thigh only at the back of the knee in bends, 61-86 pairs to 29.8 mm, against the body's own knee there
58-69 pairs to 30.0 mm (baseline, same loops): the body's own fold. The garment pieces are unchanged.

<!-- audited-meshes
HUM_F.glb f2c80dbc19b53dfed2e83a2f4e92edd7219b3e12ad35f1ce0902fb5a8a0e227e
-->
