# Loveless Dress (Princess Body), Queen's Garments by Skirbie

Cut for a larger-bust body mod: bust structure only; off-skin numbers there are against the standard body.

## Gown
- Two drawn meshes of 5,240 triangles each (#08, #09) with the same geometry and weights (measured); both mapped to one 2,982-triangle ClothPhysics proxy that is not drawn. Thickness share 0.08 and 0.01: single sheets, no lining or turned edges (measured). Why it is doubled, the numbers cannot say.
- Size 74.5 x 145.1 x 90.2 cm, floor to 1.45 m; train runs 59 cm behind (measured). Hem roughly 2.6 m round, estimated from the bbox.
- Off skin median 34 mm, p10 8 mm, p90 200 mm (measured): tight from bust to knee, flared below.
- Strapless top stays up by skinning alone: Chest_M 757, Spine2_M 277 vertices, max 4 influences; skin piece of 2,033 triangles fills shoulders and arms (measured).
- Sweetheart gathers are modelled folds, with finer creases and a lace top edge in the normal and colour maps (from the pictures).
- Proxy covers z 0.00-1.10 m only, so the skirt simulates from below the hips. Settings: Linear/Bending stiffness 1, Damping 0.04, StiffnessFrequency 350, Compression 0.8, Stretch 1.2, drag 0.0001, inertia 0.5, SolverFrequency 30, AnimDrive spring 225 / damping 75, no wind, no self-collision (measured).

## Back bow
Seven shells, 2,269 triangles: two wings, a closed knot wrap (188, Spine1_M), two folded loops, two closed tails of 76-77 cm weighted to one hip twist bone each. A 1,360-triangle proxy simulates them with spring 25 / damping 0, Damping 0.02, StiffnessFrequency 200 (measured).

## Lessons
1. Pin the bodice with a proxy that starts below the hips; the top stays skinned.
2. A closed knot wrap hides every cut end of a bow; give the tails a far looser anim drive than the skirt.
