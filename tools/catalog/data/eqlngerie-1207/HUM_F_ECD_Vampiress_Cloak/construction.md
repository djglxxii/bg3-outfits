Pieces: 3 meshes, 13,944 triangles (measured). Wing membranes (#21, Cloak.Wings.B, 5,000 for the pair, 162 x 198 x 64 cm) and 12 feather sprays in Cloak.Feathers.B (4,472) plus Cloak.Feathers.B.backface (4,472, the same cards turned round).

How built: the membrane is a modelled closed shell, holes and tears by alpha (from the pictures). Feathers are curved quad strips, outline by alpha, barbs in the normal map. The shader is the one-sided CHAR_BASE_AlphaTest, so the backface copy is there to draw each card's other side (measured: same counts, same bones).

Held by: skinned Chest_M with Scapula_L/R, 3 influences on every vertex, no cloth flags (measured): the wings move with the shoulder blades and do not flap. Feathers cover the roots at the shoulder blades and spill round the ribs and over the hips (off skin 52-247 mm; membrane 537 mm, measured).

Lesson: a backface copy doubles feather cost (8,944 for feathers); a two-sided shader would halve it.
