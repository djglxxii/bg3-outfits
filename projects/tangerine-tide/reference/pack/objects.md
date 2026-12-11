# Tangerine Tide Outfit

The user approved the name and the Camp Clothes / Camp Shoes split on 2026-12-11. They described the outfit as their variation on Nami's outfit from *One Piece*. The name nods to Nami's association with tangerines and navigation. Use the user's [source image](../source/outfit.png), a 1200 × 1648 front T-pose, as the visual guide. The remaining construction decisions and proposed first body fit are listed below.

The [Tangerine Tide Outfit bundle](../../bundle.json) groups two items.

## Camp Clothes

[Tangerine Tide Jersey and Skirt](../../../tangerine-tide-clothes/outfit.json) covers the jersey, skirt and belt.

On 2026-12-11, the user approved fitting a copy of the skirt mesh `PP_SkirtCovered` from Pop Princess Modest Tee and Skirt, keeping a level hem, widening the visible pleats and fitting the waistband beneath the belt as shown in the front reference. Test whether the donor can fit while preserving that design. If it cannot, draft, sew and drape the skirt in Marvelous Designer. [Modest outfit manifest](../../../pop-princess-covered/outfit.json), [Pop Princess export mapping](../../../../tools/export_pop_princess.py), [Pop Princess skirt validation](../../../../docs/validation.md#pop-princess-outfit-toolkit-identity-10024-built-synced-and-installed-2026-12-03).

| Piece | Object and construction proposal | Front reference |
| --- | --- | --- |
| Green jersey body | Close-fitting knit pullover with a V-neck and an opening that shows skin. Draft, sew and drape the jersey in Marvelous Designer. | Seen. The back cut is unseen. |
| Two short sleeves | One set-in knit tube sewn into each armhole. Bare upper arms emerge at the sleeve ends. | Two short sleeves seen. Set-in construction inferred. |
| Gold neck binding | Separate narrow binding folded over and sewn around the V-neck opening. | Gold edging seen. The separate folded binding is a construction proposal. |
| Two gold sleeve bands | One separate band sewn around each sleeve opening. | Both bands seen. Separate sewn bands are proposed. |
| Red pleated skirt body | Keep the hem level and retain the donor's lining and pleat construction where they fit. Broaden the visible pleats and adjust the length and flare to match the user's front reference. Fit the cloth to hang clear of the thighs, with a stitched above-knee hem. | Broad red front pleats and hem stitching seen. Panel layout and rear pleat count are unseen. |
| Red waistband | Adapt the donor waist to the fitted band that supports the skirt and sits partly beneath the belt. A concealed side closure is proposed. | Fitted front waist seen. Closure and rear hem are unseen. |
| Brown leather belt strap | Separate leather strap worn over the waistband, with adjustment holes and mapped stitching. | Strap and holes seen from the front. |
| Brass buckle frame | Rounded frame attached to the folded strap end. | Front buckle frame seen. Attachment inferred. |
| Buckle prong | Separate metal pin on the frame that engages an adjustment hole. | Prong seen from the front. |
| Leather belt keeper | Narrow leather loop that secures the strap tail. | Front keeper seen. |
| Red skirt belt loops | Red cloth loops stitched to the skirt waistband to guide the separate belt. | At least one visible. Count and spacing around the waist are open. |
| Full briefs | On 2026-12-11, the user chose the lower half of Larian's Human Female Underwear (`HUM_F_CLT_Humans_Underwear_A`) for fitted under-skirt coverage. Retain the full brief cut and refit it to avoid clipping through the skirt. | Coverage under the skirt is unseen. |

Five horizontal gold stripes are visible on the front of the jersey. Draw them into the maps with shallow relief and propose continuing all five around the back. Model the neck and sleeve bindings, the belt strap, buckle, keeper and skirt loops. Represent stitching in the maps.

## Camp Shoes

[Tangerine Tide Boots](../../../tangerine-tide-boots/outfit.json) covers the boots and their straps.

| Piece | Object and construction proposal | Front reference |
| --- | --- | --- |
| Two brown boot shells | Rounded toe and leather shaft on each foot, with bare calf visible above the open shaft. Larian's `HUM_F_ARM_Footwear_Leather_C` [survey render](../../../../reference/game/vanilla/footwear-survey/renders/HUM_F_ARM_Footwear_Leather_C__front_out.png) is a shell donor lead for its rounded toe and buckled instep strap. | Front silhouette and shaft opening seen. Side and rear construction are open. |
| Dark soles and proposed low heels | Shaped sole with a proposed low heel under each shell. | Dark sole visible from the front. Heel profile is unseen. |
| Instep straps | One separate leather strap fitted over the instep of each boot. | Front strap path seen. Attachment at the sides is unresolved. |
| Instep buckles | One separate buckle for each instep strap. | Front hardware seen. |
| Crossed shaft straps | Separate leather straps crossing on each shaft. | The front crossings are visible. Side and rear routing and attachment remain open. |
| Outer cuff tabs | Small leather tabs at the outside of each shaft opening. | Front tips visible. Function and fastening need a side or rear decision. |

## Fit, dyes and decisions still open

- Body Type 1 (`HUM_F`) is the proposed first fit and the sole body listed in the two provisional manifests. Keep the exposed thighs and calves. Confirm body and underwear masks once boot height and skirt coverage are agreed.
- Proposed dye regions are green knit, gold trim and stripes, red skirt, brown leather and brass hardware.
- Confirm the continuation of the stripes, the skirt panel layout and rear pleats, the concealed closure, and the number and spacing of belt loops.
- Confirm how the boots open and how the instep and shaft straps and cuff tabs attach at the sides and back.
- In the human and elf idle, walk, run and sprint loops, check the skirt's hem clearance and coverage, look for briefs clipping through the skirt, and check boot strap clearance during ankle flex.
