Study only; never reuse.

Pieces (measured): knee-length lace cardigan, body and wide sleeves in one sheet (#01, 2,041 triangles, thickness share 0.002); back tie of a string arc (#02, 108), a V string (#03, 160) and a bow of two loops and two tails (#04-#07, 586).

Held by: the shoulders; open front, put on like a robe (from the pictures). Hangs 17 mm off the body (median), 48 mm (p90; measured).

Simulation: the whole mesh is flagged Cloth and also skinned (Chest_M, shoulders, elbows, hips); vertex red is graded cloth paint. A 330-triangle HUM_F_CLT_Blacksmith_Body_Cloth_Mesh typed ClothPhysics is a borrowed Larian physics proxy.

Maps: lace yoke, cuffs and scalloped hem are alpha (AlphaTest_2S_Dither) over a plain surface; the clay hem is straight.

Bow: plain flattened strips, no crease map, Root_M only; the knot is a small lump.

Lessons:
- One sheet + dithered alpha lace is enough for a sheer cardigan.
- Reuse a vanilla cloth proxy rather than simulating the render mesh.
