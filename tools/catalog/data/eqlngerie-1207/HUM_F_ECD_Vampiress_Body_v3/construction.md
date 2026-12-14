Pieces: 8 meshes, 25 parts (measured); 17,958 triangles drawn, 22,487 with the two cloth proxies. Lace choker tube (#01, 538) carrying scroll ornaments (#02, #03, #05), two teardrop plaques (#04, #09), a butterfly brooch (#08), a star brooch (#12, 668), two ring-hung blade drops (#10, #11), snake-head drops (#13) and a crystal on three rings (#14). Flat alpha chains at the neck (#06, #07), back (#17) and left hip (#19). Lace cup frames (#15, 1,646), front vines (#16, 720 closed tubes), back vine with a chain to the hip (#18, 1,216), front filigree tree panel (#20, 3,532). Lace briefs (#21). Gown: centre back panel (#22) and side bat-wing panels (#25) in Body.Skirt.Main.B (4,068), outer front panels (#23, 502, single sheet, two-sided shader), inner front panels with a ragged hem (#24, 740).

Held up by: from the pictures, nothing a tailor would use. There is no waistband; the gown panels start at the cups and the hip, skinned to Root_M, Spine and hip bones, and the hip chains (#19) and vines cover the top edges.

Hangs vs tight: jewellery 5-27 mm off skin (measured), all closed or relief solids on Chest_M, fixed. Gown 62-123 mm median (measured), on cloth physics: proxies Body.zSkirt.Front.All.cloth (461 triangles, drives #23 and #24) and a ClothPhysics copy of Body.Skirt.Main.B (drives #22, #25); LinearStiffness 1, BendingStiffness 1, Damping 0.02, StretchLimit 1.2, AnimDriveSpringForce 25, wind off (measured).

Modelled vs maps: drops, rings, star, butterfly, vines and filigree tree modelled (the tree's 1,016 boundary edges are its cut-outs). Lace outlines on the choker, cups and briefs, and every chain, are alpha cards. Doubled panels (#22, #24, #25, thickness 0.67-0.77); #23 one layer.

Could not exist: the gown hangs from nothing; the drops cannot swing.

Lessons:
- Thin chains as one alpha strip cost 9-80 triangles; save geometry for rings and drops that read in silhouette.
- Drive several drawn panels from one low proxy (461 triangles for two panels).
- A one-sided alpha sheet needs a two-sided shader or a doubled mesh.
