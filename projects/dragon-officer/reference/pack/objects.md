# Dragon Officer Outfit: object inventory (2026-12-02)

Read from the source image (`../source/outfit.png`, front only, hands behind the back). Each row is one thing to
construct, the object it is, and how much of it the source shows. "Left" and "right" are the wearer's.

Agreed with the user, 2026-12-02: the name is "Dragon Officer Outfit"; camp clothing ("always assume camp clothing");
two items: the tunic dress with all its gear built in (`dragon-officer-tunic`, camp clothes) and the boots
(`dragon-officer-boots`, camp shoes); the book, the satchel and the potion vial are all built.

The user, 2026-12-02: "the list looks right"; front approved (`front.png`), with three corrections taken from the source
[mine, accepted with it]: the skirt straighter than painted, tan laces, and the painted V hip strap kept as the
hangers' form. Back (the user): "B's dragon with A's unbroken skirt": a large gold dragon between the shoulder blades,
piped princess seams, no slit or vent behind (`back.png`). Side views `left.png`, `right.png` painted, not yet reviewed.

Still [mine], not confirmed: the rows below as a list; the back; which details are painted and which are geometry;
dye channels; masks; the badge's place; item names; no gloves (the source hides the hands); Body Type 1 first.

The dress hangs: held by the shoulders and bust, drawn in at the waist by its cut and the belt, free below the hip.
The pauldrons, buckle, book and vial are rigid. The belt, hanger straps and satchel are leather that holds a shape.

## Item 1: Dragon Officer Tunic (camp clothes, `dragon-officer-tunic`)

| # | Thing | The object | Evidence |
|---|---|---|---|
| 1 | Tunic dress | one fitted tube from the shoulders to a level hem at the upper thigh, shaped by princess seams; red cloth with a tone-on-tone damask | front seen; back invented |
| 2 | Stand collar | a band round the neck, about 5 cm tall, open in a narrow V at the centre front | seen |
| 3 | Cap sleeves | a short tube on each arm cut flat at mid upper arm, with a gold-bordered band at its end | seen |
| 4 | Skirt slits | two front slits on the princess seams from the hip down; the centre panel's hem comes to a shallow point; bare thigh behind | front seen; the back's are a choice |
| 5 | Gold piping | on the princess seams, sleeve seam, slit edges, hem, sleeve ends, collar edge: painted with relief where it lies in the cloth, a real cord at free edges | seen |
| 6 | Embroidery | the scrollwork spine down the chest, a dragon on her left chest, hem-corner scrolls, a key pattern on the sleeve bands, the collar's scrolls: painted | seen |
| 7 | Pauldrons (two) | three stiff leather plates on each shoulder: a tooled top plate by the neck, a rolled middle plate with a gold dome stud, a flared lower plate with a gold edge line; each plate a single-curved shape of its own | seen |
| 8 | Waist belt | a flat strap of one width at the natural waist, made flat and worn | front seen |
| 9 | Buckle | an octagonal gold plate with a faceted centre | seen |
| 10 | Hanger straps | a strap from the belt down to each hip through a gold ring, carrying the hip pieces; closure straps between two points, not bands | partly seen; her left's routing unclear (two straps overlap) |
| 11 | Book | a rigid block on her right hip: tooled cover with a star, gilt page edges, a clasp strap with a small buckle | seen |
| 12 | Satchel | a small leather pouch with a flap and a buckled strap on her left hip | seen |
| 13 | Potion vial | a red glass flask with a gold cap and tip on a short chain from the left ring (the builder's glass material) | seen |
| 14 | Maker's badge | tooled on the back of the belt [mine] | not in the source |

Behind the slits: bare thigh, so the thighs stay unmasked and the underwear question (what shows at the slit) is open.

## Item 2: Dragon Officer Boots (camp shoes, `dragon-officer-boots`)

| # | Thing | The object | Evidence |
|---|---|---|---|
| 15 | Knee boots | a brown leather shell with a boot's own shape, to just under the knee; a low block heel (about 4 cm) and a thin welted sole | front seen; back and inner side invented |
| 16 | Cuff | a turned-down band at the top with a V notch in front, a gold edge and filigree | seen |
| 17 | Lacing | about nine crossed pairs through ring eyelets over a tongue, from the ankle to under the cuff | seen |
| 18 | Toe cap and trim | a tooled gold toe cap, filigree on the vamp, gold-edged ankle panels each side | seen |

## Hip gear settled (the user, 2026-12-02)

The hands pass through every side position in the idle, walk and run (`tools/check_hip_gear_hands.py`). The user:
"let's just keep the vial and that's it. I'd like this to freely move with gravity and motion if possible." So rows 11
(book) and 12 (satchel) are dropped; row 13 (vial) stays, at the front on a short chain, simulated if the game's
cloth can carry it (to be tested). The hip strap and its rings stay.

2026-12-02, after 1.0.0.6 (the rings read as "floating gold clips"): the user: "we could go with two vials, a different
color for each -- like red and blue or some other colors." So a vial hangs from each ring: red on her left (the
source's), blue on her right, opaque gloss on dye channels Custom_1 and Custom_2 [mine]; each ring hangs from the strap in
a riveted leather keeper. Skinned in 1.0.0.7; the swing is still open.

2026-12-02, after the swing test (1.0.0.8): the vials "warp around... let's forget about this"; "drop the blue vial, let's
just go with a single one on her left." So: one red vial on her left ring, skinned; no ring on her right.

Boots (the user): study Queen's Garments' Bifrost Boots, Eternal Heels, Pillar Heels and Royal Knight Boots "for general
structure ... we will probably need to go with a similar lower leg mesh".

Boots, the user, 2026-12-02: "I wouldn't go with a direct copy of Sock Hop or Harlequin. I think we want a pointier toe
for these boots ... We can go with the low block heel." So: a new, gently posed lower leg for a low block heel (about
4 cm [mine]), a pointier toe than the Sock Hop Mary Janes, the boot rigid from the knee over that leg.

## Risks named at intake

- The user, 2026-12-02: "we may have to drop those side accessories if they interfere with the hands". Rows 11-13 are
  conditional on a block-out in the idle and walk loops.

- The pauldrons with the arms raised, and against the collar when the head turns.
- The book, satchel and vial against the idle hands and the arm swing.
- The skirt: skinned or simulated; the slits against the stride; what shows behind them.

## Examples to find before building (not yet done)

- A short fitted tunic or dress with a stand collar among Larian's clothes.
- Larian's leather pauldrons, for how layered shoulder plates are weighted.
- A laced knee boot with a low heel; a belt pouch and a hanging book or flask.
