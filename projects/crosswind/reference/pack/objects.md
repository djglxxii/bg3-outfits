# Crosswind piece inventory

[Source turnaround](../source/crosswind-turnaround.png), 1792 × 1008. Left and right are the wearer's. **Seen** means visible in the turnaround. **Inferred** means a join or shape is suggested by the images. **Proposed** means a construction or game implementation choice for review.

**Agreed on 2026-12-17.** The outfit is named Crosswind. Use the recommended intake references and move both belt pouches slightly forward (later the same day, after the loop check: to the back of the hip instead). Hair, including the white forelock, is character styling. Later the same day: our own Crosswind mark (two swept wind strokes crossing in a ring) replaces the source's emblem on the belt plate, chest and temple badge, and a Crosswind Suit Top item is added.

## Proposed camp items

| Item | Slot | Pieces and fit |
| --- | --- | --- |
| Crosswind Jacket and Suit Top | Camp clothes | The open jacket hangs from the shoulders over the skin-tight suit top. The gloves and cuffs travel with this item. The suit top is a high-cut leotard worn under the leggings (the user, 2026-12-17). |
| ~~Crosswind Suit Top~~ | ~~Camp clothes~~ | Dropped later the same day: the jacket is part of the look and always worn (the user, 2026-12-17: "let's make the jacket mandatory"). |
| Crosswind Leggings and Boots | Camp shoes | Fitted leggings, structured boots, and snug knit above the boot tops. The waistband carries the utility belt, pouches, and thigh straps as one assembly. |
| Crosswind Headband | Underwear | A snug wrap with a rigid badge. It can be worn on its own and takes the underwear slot while equipped. |

## Approved references

| Component | Route |
| --- | --- |
| Jacket | Adapt the released Hello Owlie jacket pattern and drape. Start with `tools/hello_owlie_md_jacket_prep.py`, `tools/hello_owlie_md_jacket.py`, and `tools/create_hello_owlie_jacket_mdtest.py`. Redraft the collar, crop, and sleeve ends for the flight jacket. |
| Fitted suit top | Rerun the Harlequin Motley bodysuit recipe with Crosswind's neckline and open waist. Use `tools/create_harlequin_motley.py` and `tools/create_harlequin_motley_details.py`. Larian's Jaheira camp tunic is a secondary reference for the stand collar. |
| Leggings | Cut from Larian's Circus Clothes leggings, `HUM_F_CLT_Circus_Pants_D`. Use the fitted leg shell with Crosswind's panel layout. |
| Boots and knit cuffs | Adapt the Derethee combat boots, `tools/create_dorothy_boots.py`, for a taller shaft and a lower lug sole. Adapt the Sock Hop ankle knit in `tools/create_sock_hop_shoes.py`. |
| Belt and thigh straps | Adapt the Dragon Officer belt and hip-strap construction, `tools/create_dragon_officer_leather.py`, and the Harlequin strap construction, `tools/create_harlequin_straps.py`. Make the round plate and rectangular pouches for Crosswind. |
| Gloves and wrist hardware | Adapt the Mosh Pit fitted glove and wraps, `tools/create_mosh_pit_glove.py` and `tools/create_mosh_pit_wraps.py`. Cut the wide leather cuff from Wyll's padded armour, `HUM_F_ARM_Padded_A_0_Body`, part 11. Make the pictured buckle and gold edging for it. |
| Headband | Adapt the released Aerobics headband fit, `tools/create_aerobics_sweatbands.py`, as a narrow strip with a temple badge. |

## Camp clothes

### Flight jacket

| Piece | Object and construction | Evidence |
| --- | --- | --- |
| Leather shell | Two cropped open fronts and a back with a shoulder yoke and center seam. Sew fronts to the back at the shoulders and sides. The hem hangs clear of the utility belt. | Seen. Panel division under the hair is inferred. |
| Three-quarter sleeves, pair | Set-in leather tubes with elbow ease, gathered at the lower seam into the cuffs. The sleeves end above the wrists and leave a strip of bare forearm. | Seen. The sleeve seams are inferred where the folds cover them. |
| Turned stand collar | A separate shaped leather band sewn to the neckline, open and turned outward at the front. Add a facing on the inside edge. The green suit collar sits inside and below it. | Profile and overlap seen. Separate collar and facing proposed. |
| Lining and front facings | Dark inner cloth behind the leather, visible between the open fronts and the suit at the sides and at the collar. Face the open front edges and finish the inside of the cuffs. | A dark interior is seen. Lining extent is proposed. |
| Jacket zipper | One tape sewn to each front edge and a slider on one tape. Worn open all the way down so the suit remains visible. | Teeth are visible on the front edges. The slider side and the exact attachment of the little rings near the hem are obscured. |
| Hem band | A shallow leather band sewn to the bottom of the shell. It follows the back hem and stops at the two zipper edges. | Seen in back and profile. |
| Sleeve cuffs, pair | Separate finished leather bands sewn to the sleeve ends. A short overlapping tab fastens each cuff with two visible snap heads. The tab spans the cuff opening. Bare forearm is behind it. | Bands, overlaps, and studs seen. Snap construction proposed. |
| Upper-front tabs and fittings, pair | Short leather carriers sewn to the upper jacket fronts, each with two small metal bars and a lower fastener. | Seen on both fronts. Their function is unclear, so treat them as decorative fittings. |
| Small hem rings, pair | Small rings on short leather keepers near the jacket's lower side edges. | Rings appear in profile and back. The keeper attachment is proposed. |
| Leather finish | Panel stitching and edge topstitching in the maps. Keep the sleeve's large folds in the leather drape. | Seen. |

### Fitted suit top

| Piece | Object and construction | Evidence |
| --- | --- | --- |
| Yellow front and back panels | A fitted chest shell over the bust, extending into a tapered yellow center panel in front and behind. The center panels run on down as a high-cut leotard under the leggings (the user, 2026-12-17). The neckline and armholes continue under the jacket. | The front, back waist, and belt overlap are seen. Hidden armholes are inferred. The leotard below the belt is the user's choice. |
| Green side sections and cutout binding | Fitted dark green side sections narrow into edging along the front and rear waist panels. Each open side shows bare skin above the belt. Turn and bind both cutout edges, following the cut of the panels. | Both waist openings and their dark edging are seen. The binding construction is proposed. |
| Green stand collar and neck zip | A snug collar sewn onto the suit neckline. A short zip opens at center front, with a dark inset behind the open V in the worn reference. | Collar, dark inset, and pull are seen. A sewn backing gusset behind the open zip is proposed. |
| Crossing chest lines and small pull | Keep the crossing lines as raised seam or welt detail on the yellow panel. Attach the little green pull at the end of the shorter visible line. | Lines and pull seen. The images leave their purpose open. An applied pull with a closed decorative welt is proposed. |
| Chest badge and pale edge accents | A tone-on-tone Crosswind mark on the left chest. Keep it in the cloth artwork. Add the two pale slivers at the waist edges as surface accents on the green panels. | Chest mark and slivers seen. The slivers' material is uncertain. |

### Gloves and wrist hardware

| Piece | Object and construction | Evidence |
| --- | --- | --- |
| Full-finger gloves, pair | Snug dark leather with separate finger channels and a close wrist extension. Show stitched finger seams and knuckle panels in the leather maps. Each glove pulls on through its wrist opening. | Seen. Glove opening construction inferred. |
| Wide wrist cuffs, pair | A leather wrap over each glove at the wrist. A short closure tongue goes through a rectangular buckle and keeper. The cuff covers the glove underneath, and the upper edge stops below the bare forearm. | Width, placement, and buckles seen. Hidden strap ends inferred. |
| Gold wrist trim, pair | A narrow raised gold strip sewn to the upper edge of each wide cuff, following its curve. | Seen above both buckles. Attachment proposed. |

## Camp shoes

### Leggings and utility harness

| Piece | Object and construction | Evidence |
| --- | --- | --- |
| Full-length leggings | A fitted pelvis and two leg tubes, from the belt to inside the boots. The top edge sits behind the belt. Front and back center seams follow the trouser construction. | Seen down to the knit. The hidden lower ends and the pull-on waist are inferred. |
| Yellow and green leg panels | Yellow over the pelvis and down the front and back of both legs, ending in angled points at the calves. Deep green runs down the outer legs and around the ankle. Show the color breaks and fine seams in the maps. | Seen on all three views. |
| Pale thigh strips, pair | A narrow vertical trim strip on the front-outside of each upper thigh, below the belt and partly under the strap. Proposed as surface detail. | Seen. Could be a welt or an accent strip. |
| Utility belt | A broad brown leather band at the waist over the join of the fitted pieces. Add the front eyelets and a flat rear keeper. The round plate covers the front fastening. | Band, front eyelets, and rear rectangular fitting seen. A concealed closure under the plate is proposed. |
| Round buckle plate | A rigid disk with a dark rim and a yellow face carrying the Crosswind mark in dark relief. It is positioned just to the wearer's left of center front. | Seen. |
| Utility pouches, pair | Two shallow rectangular pouch bodies with gray grid faces and dark leather edges. Attach them directly to the belt using flat back keepers. Seat them slightly forward of the side seam, as agreed, so the belt carries their weight. A shallow flap and a small gusset are proposed. | The patterned faces are seen at the sides in the source. Crosswind's forward position is approved. The back attachment and depth are proposed. |
| Diagonal thigh straps, pair | Flat leather runs from the belt front down over each front hip, passes outside the upper thigh, and returns upward to the rear belt near center. Each is a two-ended attachment to the belt. The belt carries the strap at both ends. | Front descents, outer runs, and rear V seen. The join behind each hand is inferred. |
| Strap adjusters, four proposed | Small rectangular sliders on the front and rear visible runs, one per side at each view. Each strap doubles back through its slider and the loose end sits under a keeper. | Two front and two rear rectangles seen. Foldbacks and keepers inferred. |

### Knit cuffs and boots

| Piece | Object and construction | Evidence |
| --- | --- | --- |
| Ribbed knit cuffs, pair | Close green knit tubes with a short gathered fold. The bottom tucks inside the boot shafts and the top overlaps the leggings. Legging fabric is behind the cuff. | Ribbing and overlap seen. Pull-on tube construction inferred. |
| Boot uppers, pair | Structured brown leather uppers with rounded toe boxes, vamps, laced front quarters, and mid-calf shafts. Add the shaped heel counters and rear stays. | All main profiles seen. Panel joins on the inside legs are inferred. |
| Tongues, pair | A leather tongue on each upper, anchored at the vamp and rising behind the laces. The tongue backs the lacing gap. | Visible between the laces. Lower attachment inferred. |
| Laces and eyelets, two sets | One lace per boot, crossed through paired eyelets over the tongue. Tuck the tied ends under the top wrap, where the source hides them. Set the exact eyelet count from the front and side at tracing. | Crisscross laces and eyelets seen. Ends and tie proposed. |
| Shaft-top bands, pair | One wrap per boot sits around the leather shaft below the green knit, with a short buckle tongue at the outer side and stitched keepers. The band opens at the buckle. | Wraps, rectangular fittings, and rear vertical details seen. Closure placement and keeper construction inferred. |
| Welt, outsole, and heel, two sets | A narrow welt follows the toe and sides. Low lugged soles and block heels sit below the uppers. Build the step between the heel and forefoot into each sole. | Seen from front, side, and back. |

## Underwear slot

| Piece | Object and construction | Evidence |
| --- | --- | --- |
| Headband | A narrow flat forest-green band across the forehead, over the temples, and under the hair. Propose a closed pull-on loop with a seam at the back. | Front and left side seen. Hair covers the back and any closure. |
| Temple badge | A small silver badge with the Crosswind mark, attached flat to the band at the left temple. | Seen in front and profile. The badge backing is inferred. |

## Review before drafting

- Confirm the proposed three-item split and a first fit on HUM_F (Body Type 1). Agreed; the suit top is a leotard, so each item holds itself.
- Confirm the concealed construction choices as a group, especially the dark collar gusset, decorative chest welt, and the headband's simple closed back. They are the details the illustration leaves open.
- For the first dye plan, keep gold-yellow suit cloth, forest-green cloth and knit, brown leather, dark glove leather, and hardware independently addressable where they share an item. The illustrated yellow, green, and brown are the starting colors.
- Keep bare waist and forearms visible. Review the actual mask boundaries before set-up. Gloves cover the hands, leggings and boot uppers cover the lower body together, and the boot shells cover the feet. Check underwear visibility through the waist openings with the selected parent item.
- Check the forward pouches and the thigh straps against the hands in human and elf movement once the positions are laid out. The intake check used candidate boxes, and the sewn pouch dimensions still need to be tested.
