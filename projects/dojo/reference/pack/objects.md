# Dojo Outfit: object inventory (Body Type 1)

Source: `../source/source.jpg` (front and back, one picture; from `grok-image-70f3017d...jpg`, metadata stripped).
Intake with the user 2026-12-16. A homage to a fighting-game character's costume: name no character or game in public
text. Body Type 2 will be a separate design (a karate gi) in the same mod. Evidence words: seen, inferred, made (how such
garments are made), guess, choice, user. Left and right are the wearer's. Sizes marked [read] are read off the picture
against her body and are re-measured on our body before anything is built.

## Items

| Item (slug) | Slot | Holds |
| --- | --- | --- |
| Dojo Dress (`dojo-clothes`) | camp clothes (top half), owns the bag | bodice, obi, front and back panels, shoulder rope; side tail when decided |
| Dojo Boots (`dojo-boots`) | camp shoes (bottom half) | boots with straps and ankle band |
| Dojo Bracers (`dojo-accessories`) | Underwear (optional extra) | the two bracers |

Agreed by the user 2026-12-16 as proposed. Pieces also ship as their own items where they can (the 2026-12-14 rule);
which, decided at the build.

## Objects

| # | Object | What it is (the 3D object) | Evidence | Behind / under | Route (the user's pick) |
| --- | --- | --- | --- | --- | --- |
| 1 | Bodice | Sleeveless kimono-front bodice: two front panels crossing left over right to a deep V, a full back panel, armholes cut deep so the bust's sides show; hangs from the shoulders, taut over the bust, tucked under the obi | seen | the bust sides: the body's bra region is hidden, skin shows | **MD**: drafted, sewn, draped (user 2026-12-16) |
| 2 | Collar band (eri) | White band ~25 mm wide [read] folded over each front edge and round the back neck, one continuous band; cut as its own strip, folded and sewn | seen front; back inferred (hair hides it) | — | with the bodice (MD, folded band) |
| 3 | Obi | Wide band ~110 mm [read] round the natural waist, black with gold embroidery; a level band of one width | seen | bodice and panel tops tucked under it | **ours**: Sock Hop wide belt (`tools/create_sock_hop_belt.py`) rerun wider; embroidery by the image model (user) |
| 4 | Obi cords | Two gold cords round the obi at mid-height; at the front they are tied in a flat knot (front view shows a knot, back two parallel cords) | seen | — | with the obi; real cords or drawn: to decide (code-drawn suggested) |
| 5 | Front panel | One flat cloth panel from under the obi to above the knee [read], straight hem, slit to the obi on both sides; white edge binding down both long sides | seen | thighs; the briefs region shows only in motion | **ours/study**: our own panel after Skirbie's Crimson Monarch front/back panels (#23/#24, study only), shortened (user) |
| 6 | Back panel | The same at the back, hem near the knee [read], white bound edges, slit to the obi on both sides | seen | buttocks and backs of thighs | as 5 |
| 7 | Shoulder rope | White twisted rope, ~35 mm thick [read]: over each shoulder from the front, down the back crossing in an X, one central knot at the X; each end runs under the arm and returns up the front over the shoulder (one closed loop per side, the two loops tied at the back) | seen back and front; the path under the arm inferred | lies on the bodice | **ours**: Y2K rope-chain method (`tools/create_y2k_accessories.py`, accessories.md "4. Chains and ropes") + a new back knot (user) |
| 8 | Side tail | Long strip of the dress cloth with a white reverse, hung from the obi at her left back side to the ankle, its end gathered into a gold-painted red ball with a white tassel below | seen | — | **ON HOLD** (user: decide later) |
| 9 | Boots | Low boots in worn red leather with dark mottling: shaft to the lower calf (~28 cm, measured) with a dark turned top edge, round soft toe, leather sole, low stacked heel (~2 cm [read]) | seen | the feet (hidden) | **cut** from Larian's Bard Shoes `HUM_F_CLT_Bard_Footwear_A` (user): keep foot, sole, toe; slouched cuff cut off flat, straight shaft added |
| 10 | Ankle band | Chunky white braided band round the shaft at ~17 cm, above the ankle bone | seen | — | with the boots (new object) |
| 11 | Boot cords | White round cords per boot: from the ankle band two cords cross on the instep and run down to the welt each side; one cord across the toe from welt to welt | seen | — | with the boots (real objects, grown from the band and the welt) |
| 12 | Bracers | Short fingerless gauntlet per hand: red and black leather cuff from the wrist ~8 cm up the forearm [read], a white wrapped band at the wrist, a back-of-hand piece to the knuckles, open palm and fingers | seen | the wrists and backs of the hands | **ours**: Mosh Pit fitted glove / Harlequin glove (`tools/create_mosh_pit_glove.py`, `tools/create_harlequin_glove.py`) cut short (user) |
| 13 | Hair ribbon | White tie at the top of the ponytail | seen | — | **ON HOLD** (user) |
| 14 | War fan and lanyard | Closed war fan with a big red tassel; a thin red cord with a pearl and a small red tassel hangs from it | seen (the cord read as a hip cord at first; the crops show it hangs from the fan) | — | **ON HOLD** (user) |

## Decisions and the user's words

- New outfit, possibly replacing Kunoichi: "I'd like to start fresh with this one" (2026-12-16). Kunoichi's pieces are
  not reused.
- Body Type 1 only; Body Type 2 a separate karate gi; name "Dojo Outfit" (2026-12-16).
- Wrap dress panels: "a prime candidate would be `HUM_F_Modokawa_Dress_v6_Princess#24`, but we should 'study' and
  shorten it a bit." Bodice in MD ("yes, MD bodice, rope and bracers as proposed").
- Boots: "yes, cut the boots from Bard Shoes". Obi: "do whichever is easiest ... Sock Hop might be easier ... making it
  wider and image model paint the details".
- Tail ball, hair ribbon, fan: "we'll decide later ... skip for now".
- Blender stage: "let's try and use the new `sculta` mcp instead".

- 2026-12-16 answers: "drawn cords, 3 strands, palm loop ok, skip the painted views": the obi cords are drawn in the
  texture; the rope is a 3-strand twist; each bracer has a palm loop; the pack skips the image-model views (the source
  shows front and back) and goes straight to measuring on the body.
- The red cord with a pearl, first read as a hip cord, hangs from the fan: on hold with it.

- 2026-12-16: "painted inner zip, dye channels as suggested": the boots open by a painted inner-side zip (the shaft
  cannot pass the heel closed: heel diagonal 310 mm, ankle 204 mm); dyes 1 dress red, 2 white trim, rope and boot
  cords, 3 obi black, 4 gold.

## Open

- The side tail, ribbon and fan.
