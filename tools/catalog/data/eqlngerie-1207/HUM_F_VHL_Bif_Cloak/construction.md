# Bif (Bifrost Cloak): construction

**Shoulders.** No fur and no feather cards. Each shoulder is one cast mantle shell (#05, 1,460 triangles per side, measured) with a feathered crest (#02) standing on its outer edge: one alpha-tested sheet per side (676 triangles, 460 open edges, measured), feathers drawn in the colour and normal map, no separate cards. Four copies of one oval cast mount (#01, #03, #04, #06, about 820 triangles each) and four curb-chain swags (#08-#11, 136 each) sit on it. All of Cloak.Shoulder.BD (11,928 triangles) is weighted to Scapula_L/R with one influence (measured): rigid. Those mounts are the reason the cloak costs about 16,000 shoulder triangles; Aur has no such mantle.

**Chest.** A second Cloak.Shoulder.BD (4,316) on Chest_M carries a Vendel-style brooch plate (#14), boss (#07) and scrolled hook loops (#12, #13) where the cape fronts meet the chest (from the pictures).

**Cape.** Cloak.CL drawn meshes: 4,556 (the two panels #15 plus hem pendants #17 and end plates #20), 1,224 (rings #16, #18) and 448 (ring #19). The 3,832-triangle Cloak.CL is the ClothPhysics proxy, not drawn (measured). Two open panels, single surface (thickness share 0.36), z 0.57-1.58 m, about 1 m long, to just above the knee. The top edge tucks under the mantle, which hides it. The pattern is painted on one surface with its own 1024 BM. facts.json records no cloth settings.

Lessons:
1. A rigid one-bone mantle hides the cape's top edge and lets the cloth start below it.
2. A feather crest can be one alpha-tested sheet per side with the feathers in the maps; repeated cast mounts are what cost triangles.
