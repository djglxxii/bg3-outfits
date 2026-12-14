Pieces: 25 parts, 35,754 triangles drawn (54,112 with the proxy). Standard body, so the numbers hold for any HUM_F fit. Hidden body region: Torso only.

Pleated skirt: #20 is 12 pleat units of 1,213 triangles each (14,559). Each unit is a folded panel with its under-fold modelled, so the pleats are real geometry, not a zigzag sheet; they read as knife pleats all one way, with a flat 13 cm centre-front panel #22 (2,427) whose folded sides tuck under the neighbours like an inverted pleat. That is about 10 cm of hip per unit and about 1,200 triangles per pleat. Single layer; thickness share 0.415 is the under-folds behind the face, not a lining. Length 42 cm, waist z 1.22 to hem z 0.80 m. Off the skin 5.9 mm median at the hip, 24 mm p90 toward the hem. It hangs from a separate 5 cm waistband #16 (782, Spine2_M) that overlaps its top. Hem: lace strips #24 (1,078, 10 repeats) cut one per pleat face, alpha scallops. Bones Root_M, Hip_L/R_Twist_01, Spine1_M, max 4. Cloth: LinearStiffness 1, BendingStiffness 1, StretchLimit 1.2, CompressionLimit 0.8, Damping 0.015, AnimDriveSpringForce 100, wind on, virtual particles on, SolverFrequency 30, StiffnessFrequency 100. Proxy: a full copy of the 18,358-triangle Skirt mesh, not drawn.

Top and sleeves: front #13 and back #15 are skin tight (2.3 mm), with a modelled underbust crease and back folds. Sleeves #14 (6,458) are skin tight; cap gathers and elbow creases modelled, finer creases in the normal map. The sleeve is a separate mesh; armhole bindings #11/#12 lie over the join.

Lace choker #01: one band, lace by alpha on a two-sided dither shader. Net: strings are flat ribbon strips (832 triangles in all), gems faceted solids of 20 to 60 triangles (686).

Lessons:
- Model one pleat unit with its under-fold and array it; give cloth a full-copy proxy and AnimDrive 100 so it holds.
- Hide the sleeve join under a separate armhole binding.
- Cord can be a flat strip; only gems need solids.
