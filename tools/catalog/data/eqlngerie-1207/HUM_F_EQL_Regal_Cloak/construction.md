Pieces: 25 parts, 16 distinct, 14,536 triangles drawn. Underwear slot, no hidden regions.

Fur: the mantle is not hair cards. It is about ten layered fur sheets (Cloak.Fur.LG, 3,218 triangles), each 130 to 1,010 triangles with an outline cut into spikes by geometry and alpha (CHAR_BASE_AlphaTest), stacked from a front horseshoe ring #07 out over the shoulders #05/#10/#17/#19 and the back #01/#22, plus small tufts #03. Under them a smooth fur-coloured dome #13 (383) at the back of the neck hides the gaps. The shader draws one side only, so every sheet has a mirrored-normal copy, Cloak.Fur.LG.backface (another 3,218). Rigid on Head_M, Scapula and Shoulder_Twist bones; not simulated. Compared with the Artoria collar (about 2,400 cards of 20 triangles, 48,220 triangles on a 2,088-triangle base roll): about 6,400 triangles against 50,300, an eighth of the cost, with a chunkier, painted look.

Cape #25: 2,374 triangles, split at the back, 131 cm long, gold frogging by colour; cloth with a full-copy proxy Cloak.CL.001 (StretchLimit 1.2, Damping 0.02, AnimDriveSpringForce 25, wind off); the back strap #24 is cloth on the same proxy.

Hardware: chest brooches #12 (896 each), back boss #15 and the interlace clasp #21; two twisted cord swags #09/#16 run between them.

Lessons:
- A fur mantle can be 10 spiky alpha sheets plus a fur-coloured base dome, duplicated for the back face.
- One proxy can drive two cloth meshes (cape and strap).
