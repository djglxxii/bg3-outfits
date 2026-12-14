# HUM_F_Scarlet_Body_Princess (Queen's Garments, Skirbie)

A tailored dress: turned-down collar and lapels over a waistcoat, a pencil skirt to the ankle, a fine necklace, a hip chain. 17,951 tris drawn; Body.A.Main 13,872 carries cloth and the collar, waistcoat and skirt; Body.B.Main 456 holds the lace and bow on a second material.

## Collar and waistcoat

- Under-collar #01: 280-tri mirrored pair, 10 cm tall, 6 mm off the neck (median), thickness share 1.0.
- Collar fall #02: one folded sheet of 1,400 tris (2 intertwined pieces), roll line modelled as a ridge, 17 mm off the neck (p90 37 mm), thickness 0.97. 4 influences on Chest_M, Neck_M, Scapula_L/R. Its points are capped by metal-edged tips #06 (160 tris each).
- Lapels #07: a separate folded layer of 1,009 tris over the fronts, 36 mm off, thickness 0.89, crossing at z 1.29 m. A lace facing #08 (226 tris) lines them.
- Fronts #12 (909) and #14 (1,450) are separate sheets with pointed hems, 20-21 mm off at the waist, thickness 0.46-0.58 (mostly single). Back #15 (798) is a third sheet, 11 mm off. Damask and wrinkles are in the normal map.
- Buttons #13/#19/#20: 94-tri domes, flower only in the normal map, no buttonholes.
- Back strap #16 + #18 butt a 200-tri buckle frame #17 with a modelled bar; the tail hangs free.

## Skirt

#22: single sheet (thickness 0.04), 5,476 tris, z 0.13-1.15 m, 14 / 31 / 71 mm off (p10 / median / p90). Weighted mostly to the knees and hip twists. Simulated through a 2,570-tri proxy (stiffness 1/1, stretch 1.2, compression 0.8, damping 0.04, AnimDrive 225/75, wind off). A long side slit lets the legs move.

Lessons:
1. Build collar, lapels and fronts as separate layered sheets; double only the collar and lapels.
2. Put buttons' relief and cloth wrinkles in the normal map; keep the meshes plain.
3. A narrow skirt needs a slit plus knee-weighted hem and a coarse proxy for simulation.
