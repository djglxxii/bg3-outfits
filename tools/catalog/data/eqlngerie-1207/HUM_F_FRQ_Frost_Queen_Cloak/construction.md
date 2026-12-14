# Frost Queen cloak - construction

Ice crest: all of it is opaque, alpha-tested (CHAR_BASE_AlphaTest), dyed Cloth_Secondary 1.0 and near-black by default (measured); no transparency, refraction or glow. Two methods (measured): Cloak.Gem.B pieces are flat cards under 0.5 cm deep cut to a shard silhouette in geometry (18-74 tris per card), floating about 9 cm behind the upper back; Cloak.Acc.B pieces are faceted shells or closed solids (24-188 tris per shard). The antlers (518 tris each, 46 cm tall) and every shard weight to Chest_M only, max 3 influences: they ride the torso, not the head. The diamonds at head height float 30 cm off the body, held by nothing. Frost is only grain in the normal map.

Back panels: two long cape panels (372 tris each, 127 cm, z 0.25-1.52 m, doubled sheet, thickness share 0.74), gathered folds modelled at the top, cloth-simulated through a 372-tri proxy (StretchLimit 1.2, Damping 0.02, AnimDriveSpringForce 25), weighted Root_M 306 (measured). Top edges sit under the faceted shoulder blocks.

Lessons:
- Flat cards cut in geometry give crisp ice silhouettes for 20-70 triangles each; keep them on one torso bone so they never bend.
- Bury a simulated panel's top edge under a rigid ornament instead of sewing it.
