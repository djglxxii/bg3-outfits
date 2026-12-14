# Chic Dress (Princess Body), Queen's Garments by Skirbie

Measured: 56,334 triangles drawn. Cut for a larger-bust body mod, so off-skin numbers at the bust mean little.

**Collar.** A ribbed stand collar (#01, 848 triangles, ribs in the normal map) sits inside a closed stone ring with two front bars (#05, 2,848). About 40 flat tablets (#02-#04, #06-#13) fan round the ring, overlapping like shingles. Each is a closed bevelled slab of 324, 360 or 564 triangles (measured). Most are on Chest_M only; the shoulder fans add Scapula and Neck (max 4). Off skin 11-33 mm median. Engraved diamonds are normal-map relief on dark inset panels. Nothing joins the tablets to the ring: they only touch it (measured).

**Top.** Bust cups (#16) with a strap up to the collar, an underbust band (#17), cropped shoulder panels (#15) and thin back straps (#14). All are open sheets; edge piping is in the maps. Four closed crossed straps (#20) run from the band to a V at the front waist.

**Sleeves.** The outer sleeve (#18, 2,934 per arm) has ruched folds modelled along the whole arm and three small buttons at a split cuff. #19 is an inner layer, #21 a doubled wrist tube. Creases are spread along the arm, not gathered at the elbow (from the pictures).

**Skirt.** Measured: the cloth mesh is 9,184 triangles: fan pieces #22 (1,088), front wrap #24 (3,664), back/under panel #25 (4,432). Single sheet (thickness share 0.10). The hem is at z 0.07 m. Off skin: #24 median 37 mm, p90 82; #25 median 30, p90 67. Bones: Knee_L, Knee_R, Root_M, hip twists, max 4. No waistband: the top edge dips in a V under #22. The front panel crosses to gathers at her left hip; the slit is over her right leg. From the pictures there are about 6-8 shallow diagonal drape folds, modelled, plus normal-map creases. The ClothPhysics proxy is a same-size copy (9,184 triangles, same box). Settings: stiffness 1/1, Compression 0.8, Stretch 1.2, Damping 0.04, StiffnessFrequency 350, Solver 30, AnimDrive 225/75, no wind.

**Briefs** (#23, 4,664) are a closed shell hidden under the skirt.

Lessons:
1. Tablet collars: closed bevelled slabs of about 360 triangles each, skinned to Chest_M, layered against a hub ring.
2. Model the ruching and drape on a single-sheet skirt, then simulate it with a stiff anim drive (225/75) so it keeps its shape.
3. Normal-map ribs and engravings at twice the colour density keep small detail sharp.
