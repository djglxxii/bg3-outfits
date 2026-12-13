# Tangerine Tide Outfit: object inventory

**Status: inventory agreed with the user 2026-12-11** (their answers are at the end). Restarted on a new
[source image](../source/outfit.png) (1008 × 1792, a three-quarter front view, standing, one hand on the hip). The
first intake (green and gold jersey, crimson pleated skirt, belt, strapped boots) is dropped with its donor tests; the
name, the two items and their UUIDs carry over. The reference is a guide (`AGENTS.md`): the design must match, exact
edge positions give way to a sound object.

Evidence words: **seen** in the source, **inferred** from what is seen, **made so** (how such garments are made),
**guess** (the source does not show it).

## Camp Clothes: the tee and the skirt

| # | Piece | The object | Hangs or tight | Evidence |
| --- | --- | --- | --- | --- |
| 1 | Tee body | a close jersey tube from the shoulders to the waist, shaped by side seams, taut across the cleavage and under the bust, cut level at the waist | close-fitting knit: shows the bust and waist, bridges the cleavage | seen (front); back a guess: plain, same stripes |
| 2 | Two short sleeves | a set-in jersey tube on each arm, cut by a plane at mid upper arm, with a plain turned hem (a stitched line 1.5 cm up) | stands a little off the arm | seen; armhole seam seen on her left shoulder |
| 3 | V-neck band | one flat band about 2 cm wide sewn round the neck, mitred at the point of the V; the V ends at the top of the cleavage | lies on the tee | seen |
| 4 | Hem band | a band about 3 cm wide sewn to the tee's bottom edge, meeting the skirt's waistband | part of the tee | seen (front) |
| 5 | Four stripes | drawn in the surface between the underbust and the hem band, level all the way round | in the cloth | four seen in front; all round is inferred |
| 6 | Skirt body | a short straight tube from the waist to the upper thigh: held at the waist, taut over the hips, hanging straight below them. Front panel and back panel joined at the side seams, with one more vertical seam on the front, on her left of centre | hangs from the hips; clear of the thighs below them | seen (front); back a guess: plain, two darts |
| 7 | Skirt waistband | a straight band about 4 cm wide round the natural waist, sewn to the skirt's top edge | tight at the waist | seen |
| 8 | Side slit, her left | the left side seam is left open from the hem up about a third of the skirt's length; the edges are turned and stitched | part of the skirt | seen |
| 9 | Rings on her left | two round metal rings about 5 cm across, one above the other on the left side seam. The lower one bridges the slit; the upper one sits where the slit ends | rigid, sewn to the skirt | seen. How they are held (a cloth loop each side, or through eyelets) is not shown: a guess |
| 10 | Ring(s) on her right | one ring seen edge-on on the right side seam, at the height between the left two | rigid, sewn to the skirt | one seen. A second ring and a slit on that side: not shown |
| 11 | Concealed zip | a zip in the centre back seam, so the skirt goes on | drawn in the surface | made so; not shown |
| 12 | Full briefs | Larian's Human Female Underwear, lower half (`HUM_F_CLT_Humans_Underwear_A`), under the skirt (the user's choice in the first intake, 2026-12-11) | skin tight | not shown; carried over, to confirm |

The tee and the skirt are one item: the tee's hem band and the skirt's waistband meet, and no skin shows between
them. Whether the tee is tucked in or ends at the waistband is not shown; one item makes it the same either way.

## Camp Shoes: the boots

| # | Piece | The object | Evidence |
| --- | --- | --- | --- |
| 13 | Two boot shafts | a suede tube round the lower calf, cut level at the top a hand's width above the ankle (mid calf); stands a little off the leg, the calf bare above it | seen |
| 14 | Two boot feet | a shell over the foot with a round toe, with curved stitched seams at the ankle (the quarter panels) | seen |
| 15 | Soles | a black lugged sole about 2 cm thick under the forefoot, with a cut tread | seen |
| 16 | Block heels | a black block heel, about 5 to 6 cm at the back, lugged underneath | seen. A heel can't lift the character (`references/footwear.md`): the leg is posed inside the boot |
| 17 | Top strap, each boot | a band all the way round the shaft, 3 cm under its top, with a square buckle on the outer side | seen (her left boot); on her right boot the band is seen without its buckle (it is on the far side) |
| 18 | Ankle strap, each boot | a band round the ankle with a square buckle on the outer side and a small stud near it | seen (her left boot) |
| 19 | Harness ring, each boot | on the inner side the ankle strap passes through a metal ring at the ankle bone, held by a short tab stitched to the boot | seen (her right boot, inner side) |
| 20 | Zip cover strip | a narrow vertical strip stitched down the inner side of the shaft, covering an inner zip | strip seen (her right boot); the zip under it is inferred |
| 21 | How they open | an inner-side zip from the shaft's top to the ankle, under the strip; the top strap unbuckles to clear it | inferred: a close mid-calf shaft cannot pass the heel without an opening (pieces-file inspector, 2026-12-11) |

Counts: 2 buckles a boot, 4 in all; 1 harness ring a boot, 2 in all; skirt rings 3 seen.

## Routes, with the catalogue entries considered

Searched with `python tools/catalog/find.py` on 2026-12-11 ("mini skirt", "pencil skirt", "slit", "o-ring", "t-shirt",
"boot buckle strap", "heel sole lug"; "boot" with `--mod vanilla`). The catalogue is rest-pose evidence, not in game.

| Garment | Considered | Proposed route |
| --- | --- | --- |
| Tee | Our own Y2K tee (`tools/create_y2k_tee.py`, passed in game; cropped, round neck). Larian's `HUM_F_CLT_Shirt_D`, `_E`, `_J` and `Shirt_Courtesan_A`: loose blouses with long or puffed sleeves, none close-fitting. No close V-neck tee in the nine mods | Cut from our Y2K tee: lengthen it to the waist, recut the neck to a V, add the neck and hem bands. If it does not hold the longer body, draft it in Marvelous Designer |
| Skirt | `HUM_F_Phan_Body#07` (Phantom of Ruins, Obscen1ty): a straight mini with a waistband and two slits, skinned, 2,840 triangles: the closest shape, a mod's mesh, for study. `HUM_F_Queen_Lingerie_Femme_22#16` (Tactical Dress, Skirbie): a pencil skirt with hardware hung at the waist, cloth-simulated, longer. Our Gladiatrix mini (made in MD) is a flared wrap, not this shape | Draft, sew and drape in Marvelous Designer (front, back, waistband; the left side seam sewn only above the slit), studied against the Phantom mini for where its waistband sits and how its slits are finished. Skinned, not simulated: it is short and close |
| Skirt rings | `HUM_F_Queen_Lingerie_Pillar_Body_Base#16` (hip rings, 432 triangles the pair), `HUM_F_CLT_Camp_Minsc_Pants_A#01` (Larian's O-ring held by binding wraps, 426 triangles) | Our own rings (a torus each), made flat at their real size and put on; held as Larian holds Minsc's: a cloth loop wrapped round the ring at each side of the seam [mine] |
| Boots | Our Mosh Pit Buckle Boots (strap bands and a closure strap with buckles, passed in game). `HUM_F_Phan_Boots#05` (Phantom of Ruins platform sole) and Larian's `HUM_F_ARM_Footwear_Leather_C` for the lugged sole and the round toe. Only two vanilla "boot" parts are catalogued (chunk 1 of 13), both trousers | Our own, built with `shoelib` after the Mosh Pit boots' method (shaft, foot shell, bands made flat and put on), with a new block heel and lug sole studied against Phantom's sole |

## Fit, materials, dyes: proposed

- Body Type 1 (`HUM_F`) first, as before. Through it elf, drow, half-elf and tiefling women wear it.
- Materials: cotton jersey (tee), suede or brushed cotton twill (skirt; the source shows a matt nap with a faint
  check), steel (rings), suede (boots), brass (buckles, harness rings), rubber (soles).
- Dye regions: the tee's body; the tee's bands and stripes; the skirt; the boots' suede; the metal.
- Masks, to confirm once the mesh covers them: torso, upper arms to the sleeve ends, hips and upper thighs under the
  skirt, the underwear set; feet and shins for the boots.
- Maker's badge: placed at the very end (the user, 2026-12-11); leave a free block for it in the atlas.
- Textures: to discuss at the texturing stage (image-model swatches and wear), not before.

## Agreed with the user, 2026-12-11

The user: "mirror the left, cloth loops, plain back, keep briefs, heel as drawn, routes are fine".

1. Her right side mirrors the left: a slit and two rings. Four rings in all (rows 8 to 10).
2. Each ring is held by wrapped cloth loops, not eyelets (row 9).
3. The back is plain: stripes level all round, a concealed centre back zip on the skirt (rows 5, 6, 11).
4. The briefs stay: Larian's full brief (row 12).
5. The heel is as drawn: a 5 to 6 cm block on a 2 cm sole (row 16).
6. The routes in the table above.

The construction is written out in [pieces.json](pieces.json). The user, later the same day: "zip is fine, lower ring across the slit, hold off on the badge for now. we will add this at the
very end once everything is close to finalized". So: an inner-side zip on each boot (rows 20, 21), the lower skirt
ring lies across the open slit (row 9), and the badge is placed at the very end.

## Skirt corrected by the user, 2026-12-11 (after the four views)

The user, with a photo of the cut ([skirt-detail.png](../source/skirt-detail.png)): "I think I told you wrong. The skirt
needs to have a bit looser fit, not hug the body so closely. Also the rings are stitched to the side (or however you
want to hold them in place) with a slit which looks more towards the front side of the leg."

This replaces rows 6 and 8 to 10 above and the answers about the slit and the lower ring:
- The skirt is a slight A-line: it skims the hips and stands off the thighs. It hangs; it is not close.
- No slit at the sides. A seam runs down the front of each thigh and its lowest part is open as a short slit at the
  front-outer thigh, both sides alike. Zigzag topstitching beside each seam and round each slit (seen in the photo).
- Two rings a side lie flat on the plain side panel, one above the other, stitched down; no slit under them.
- The user, on the repainted front: "the ring size isn't super important -- just approximately the size whatever looks
  \"right\", cloth loops, keep the zigzag, mirror the slits".
- Was proposed with the repainted front (`reference/game/tangerine-tide/refpack/out/front-skirt2.png`): ring
  size about 7 cm [mine, from the photo], each held by two cloth loops, slit one third of the skirt's length [mine].

`pieces.json` (version 4) and all four views now show this skirt.

## After the block-out, 2026-12-11

The user: "go with your proposal" (the skirt's sides close, looseness at the front and back, because the hands swing
past the side of the hip), and of the rings: "I wouldn't think the rings would stick out that far? They should
basically be close to the side not much off the skirt". The rings are flat, nearly flush with the cloth, on the side
of the hip. Numbers: `audit-sheet.md`, `pieces.json` v5.

## Tee bands painted on, 2026-12-11

The user, during the tee's clay: "be careful with the \"V\" neck and hem bands. I feel like they can be simply painted
on, much like the stripes on the shirt." So rows 3 and 4 are drawn in the tee's texture, not modelled; the tee is one
piece with its own turned V-neck and hem edges. The tee is tucked into the skirt (the waistband over its hem) [mine,
after the fresh-eyes review found the lapped hem band flaring like a peplum].

## Slits and rings set by movement, 2026-12-12

The user: "I don't care about the slit length or the ring size. just adjust them to accommodate the hands and any
sneaking and running movements. that's all that matters." Slit length, ring size and ring position are free numbers,
set from the movement study (`projects/tangerine-tide-clothes/review/skirt-movement.json`).
