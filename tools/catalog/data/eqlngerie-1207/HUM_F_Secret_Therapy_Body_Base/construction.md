# Secret Therapy, Body_Base (Queen's Garments, Skirbie)

A halter gown: neck band, two gathered cups, a long cowl-draped skirt hanging from the cup points, a big pinned side bow, fine body strands, a thong, arm and thigh bands. 39,226 triangles drawn (measured).

**Halter.** Neck band #01 (197 tris) with a nape tie (#02 loops, #04/#05 tails). Cups #07/#08 are single open sheets (349/323 tris, thickness share 0.06-0.09, measured); gathers are a pinched point plus a 2048 px normal map. The right cup point goes into the bow knot, the left into a leather slider on the strands (from the pictures).

**Bow** (#10, #12, #13, #16, #17, ring #11, pin #14): 10,231 tris, rigid on Spine2_M/Chest_M, not simulated (measured). Loops are two open shells (face #12, back #13); a closed ruched band #10 (1,208) stands in for the knot; the tails are flat single sheets; a two-prong pin (3,832) goes through the knot and carries a 5.5 cm ring (1,008).

**Strands** #03, #15, #18, #20, #21: thin strips, not simulated, 283 to 2,806 tris each (measured). Stone #06: 168 tris, facets as geometry.

## Skirt (measured unless marked)
- Skirt mesh 9,029 tris: #24 sides/back 7,060, #23 front panel 1,933, nape tails 2 x 18.
- Single open sheet (thickness share 0.12 and 0.015). Hangs from the cup points at z 1.27 m; nothing holds it at the hip; the strands lie over it (pictures).
- Cowl: about three deep modelled folds at the back below the waist, small folds at the front top; finer folds in the normal map (pictures).
- Slit at her right front between #23 and #24, thigh band visible (pictures). Floor length, z 0.00-1.27 m, raw hem.
- Off the skin: #24 median 80 mm, p10 13, p90 204; #23 median 61, p90 140. Per-height values not measured.
- Bones: knees, hip twists, Root_M, Spine, Toes_L; max 4.
- Cloth flag; proxy Skirt_Cloth_Mesh 9,029 tris, equal to the drawn mesh. Settings: LinearStiffness 1, BendingStiffness 1, StiffnessMultiplier 1, Compression 0.8, Stretch 1.2, LinearDrag/AngularDrag 0.0001, inertias 0.5, Damping 0.02, CollisionMassScale 1, DragCoefficient 0.4, FluidDensity 0.1, Friction 0.1, Lift 0.01, Tether 1/1, SolverFrequency 30, StiffnessFrequency 200, wind off, self-collision 0, AnimDriveSpringForce 25, AnimDriveDamping 0, AnimInfluenceMultiplier 1.

## Lessons
1. A cowl skirt can hang from two points (the cup ends) and drape freely below; the hardware at those points hides the join.
2. Split a big drape into a front panel and a wrap so the slit is just an open edge between them.
3. Put cost where it reads: the pin's 3,832 tris buy nothing a 300-tri pin would not.
