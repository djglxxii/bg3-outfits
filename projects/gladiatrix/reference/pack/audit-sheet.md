# Gladiatrix Outfit: reference pack audit sheet (step 7, 2026-12-10)

**APPROVED by the user, 2026-12-10** ("go with your picks, approved, start the Blender stages"): mini skirt from the
Pop Princess Modest skirt, its close fit, our hem (92.5 sides and back, 88.5 centre front), soft gathers in the mesh.

Picture: `../audit-sheet.png`. Views in this folder (front approved, back B as `back.png`, both sides), body views,
`edges.json`, `targets-*.json` (one per item, read by the modelling scripts), `pieces.json` v4, block-out
`../blockout-clay.png`.

## Edge table (cm above the sole; source = the view that faces the edge)

| Edge | Front | Side | Back | Source |
|---|---|---|---|---|
| Circlet | 177-181 | 180 brow, 174 behind | 174-176, bow tails to 168 | front, back |
| Front plate (under the bust) | 130-136 at the sides, V 129.5, drop 125.5 | | | front |
| Back band | | 132.4-134.0 (left) | 132.6-134.3 | back |
| Sleeve points | 117 | | 119 | front, back |
| Cuffs | wrist (47, 121) to (37, 130), 14 cm long | | same | front |
| Belt | top 110, V bottom 106.5 at the centre | 112 front to 115 behind | 110.5-115.5 | each its own |
| Hip plate points | 100 (edge-on) | 97-99 | 104 (edge-on) | sides |
| Mini hem | 88.5 centre front, 92 at x 10 | 92-93 | 92.5 | each its own |
| Drape points | 26-27 | 26.0 (right) | 26.3 | front, back |
| Drapes' inner edges | x 17.5 | | x 17.5-18 hips, 19 knee | front, back |
| Lacing top ring | 36 | 34-36 | 36.5 | each its own |
| Shin strap (buckle on the outer side) | 17.5 | 14 | 13 | each its own |

Stand-off from the drawn silhouette against the body: mini hem 4-6 cm front and back; drapes 3 cm sideways at the
hip, 7.4 at 80, 15.7 at 60, 17 at 50 and below; 1-5 cm front-to-back.

## Corrected

- Back B repainted (`back.png`): drapes moved to the sides as Larian's Nightsong (inner edges about 17-19 cm from the
  spine), lacing ring and back leaves, embossed pauldron backs, cast bow.
- The "ring halfway up the shin" is the buckled shin strap; the ankle strap and the mid ring are one piece.
- pieces.json: sandal holds reach the foot; pauldron yoke and rosette cords; band drop on a jump ring; left hip
  plate lifts to reach the belt hooks; circlet bow cast with a hidden hook.

## Flagged (views disagree, the facing view kept)

- Drapes' inner back edges: back.png reads 14.5-16 cm from the spine; set at Nightsong's 17-19 (the user: as the
  example garments, against clipping).

- Mini hem dips 4 cm at the centre front in the front view only; kept.
- Left view drape point 7 cm low; ignored.
- Right view back band 1.3 cm low; ignored.
- Side views alone show two small rings on the cords; left out (the user).
- Drapes flare sideways faster than Nightsong mid-thigh; kept as painted (the user), the cloth simulation decides
  the final hang.
- Side views: body drift up to 8 mm (left) and 17 mm (right) at the bare waist; side heights read with that margin.

## Invented (not in any picture)

- Open lacing ring (gap under the front leaf) so it passes the heel; cords anchored under the sole, 2 loops a side.
- Left drape sewn to the belt's back end only, so the belt opens under the left hip plate; placket 10 cm.
- Brief heights: strings at 104, front triangle 11 cm across at 101, back 13 at 103.

- Pauldron leather yoke and the sleeve gathered under it; band's leather backing and the front plate riveted to it.
- Belt hooks (3 pairs) under the left hip plate; the mini skirt's placket there.
- Brief (the user: tiny, like Mulhorandi's), tails about 4 cm hanging.
- Heel: chunky block heel at Eternal's raised height (foot heel about 10 cm up, ball 0.7-1 cm), our own mesh from
  the vanilla leg (the user); the views draw the foot flat.
- Counts by eye: about 16 laurel leaves a side, 3 rivets per pauldron and hip plate.
- Drapes cut from Larian's HUM_F_ARM_Nightsong_A_Body_OLD side drapes.

## Routes

Skirt and drapes: cut from Larian's Nightsong (cloth, swings). Sleeves: Marvelous Designer. Pauldrons: Deva Selune /
Royal Knight as examples. Sandals: our own, Queen's Garments Eternal as the example only ("inspired by" credit).
