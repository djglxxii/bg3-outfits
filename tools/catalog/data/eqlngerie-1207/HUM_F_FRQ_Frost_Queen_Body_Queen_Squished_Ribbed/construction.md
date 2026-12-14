# Frost Queen body (Queen body) - construction

Body.A (5,052 tris, measured) is one single-sheet shell (thickness share 0, measured) shaped like a tank bodysuit from the neck to mid-thigh, with stepped jagged flaps down the thighs to 0.62 m. It is not the garment's outline: the CHAR_BASE_AlphaTest shader and FRQ_A_BMA alpha cut it down to a halter bikini top, a thong brief and thin curving strap lines over the ribs, back and thighs (from the pictures). Every visible edge is an alpha edge; there is no turned hem and no thickness. Off skin: back 7 mm median, front 22 mm (bust-inflated; cut for the larger-bust body, structure only). Hips and crotch weight to Root_M 157 and Hip_*_Twist_01 77/76 (measured). Creases and cup relief are normal map only.

Body.Neck.B is a spiked frost gorget (794 tris, Neck_M 172 / Chest_M 285, off skin 12 mm, measured) plus a 126-tri icicle pendant at the centre front. Body.Waist.A is a sculpted thorned hip girdle with ring bosses (1,460 tris, Root_M 506 / Spine1 349, 15 mm off skin, measured); it also covers the skirt panels' top edge.

Lessons:
- An alpha-tested sheet can carry a strappy bikini cheaply: model a broad, simple shell and draw the straps as alpha. The cost is no thickness and paper edges at close range.
- Put a rigid-looking sculpted piece (collar, girdle) over every join where cloth panels start; it hides the top edges without any sewing.
