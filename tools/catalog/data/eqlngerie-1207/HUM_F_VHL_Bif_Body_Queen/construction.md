# Bif (Bifrost Outfit), Body_Queen: construction

Cut for the larger-bust body: bust numbers are structure only.

**Shoulders.** Three lames per side (#03 top, #04 middle, #06 bottom; 1,248-1,360 triangles per pair, measured), rolled rims, thickness share 0.79-0.84. They step out from the skin: 27, 33, 40 mm median (measured), about 7 mm apart. All three ride the same bones (Shoulder Twist_01 and _02, Scapula; #06 also Shoulder) with up to 4 influences, so they move as one stack and do not slide over each other. Aur's pauldron is rigid on one bone; Bif's lames are skinned.

**Chest.** Gorget #01 (928) as Aur's, taller. The swirls #02 and #08 are one 634-triangle scroll mesh reused at two places: volume modelled, grooves in the normal map. #09 is one open shell (1,356, thickness share 0.03): bust cups, then about nine modelled bead lobes down to a crotch panel, scrolls in the normal map. It replaces Aur's cord fan with a solid spine.

**Hips.** Belt band #10 and thong #14 are thin shells. The back clasp #12 is the same 1,644-triangle cast kit as the cloak mounts. Chains #16, #18, #19 are curb chain strips (about 100 triangles per strand), not braids. #11 is a closed rope-twist ring (384), twist in the normal map. Thigh plates #17 are closed solids in feather form, not feathers.

**Cloth.** Only the front cord is simulated: #20 (96 triangles, braid in the normal map) and its end cap #21 (500) are Cloth meshes driven by an 18-triangle, 20-vertex ClothPhysics strip (measured). #15 is a wrapped binding at the top of it.

Lessons:
1. Lames on the same bones stay a stack; offset them 6-7 mm so they never cross.
2. A tiny proxy strip (18 triangles) is enough to swing a single cord.
