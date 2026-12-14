Pieces: 22 parts (measured). Fur collar: neck band #01 (1,000) and horseshoe base roll #05 (1,088) = Cloak.Cape.Fur 2,088; hair cards Cloak.Fur 48,220 = about 2,411 cards of 20 triangles each, split into 13 repeat groups and 5 stray cards. Cape: Cloak.Cape 2,240, two drawn copies #21/#22 plus a ClothPhysics proxy (not drawn).

Held on: from the pictures the cape hangs from the shoulders under the fur roll; no clasp. Fur is skinned to Scapula, Neck and Chest bones, not simulated. Cape is cloth (StretchLimit 1.2, stiffness 1, wind off), 134 cm long, 176 mm median off the body.

Shader CHAR_BASE_AlphaTest with a 1024 fur texture: cards are alpha strands at 6,300-9,400 texels/m; the base roll gives an opaque fur 'skin' under them.

Why 22 parts: every loose card is an island; the splitter groups identical cards by repeat.

Could not exist: cape has no hem and nothing fastening it.

Lessons:
- Fur collar = an opaque fur-textured roll plus 2,000+ alpha cards of 20 triangles.
- Cape: two drawn faces of one sheet plus a ClothPhysics proxy.
