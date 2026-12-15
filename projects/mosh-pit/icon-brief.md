# Mosh Pit Outfit inventory icons: brief for the image model

Three item icons: the **Mosh Pit Crop Top and Cutoffs** (camp clothes), the **Mosh Pit Wraps and Glove** (underwear
slot) and the **Mosh Pit Buckle Boots** (camp shoes). A fourth, for the container that holds them, has its own section
below. The delivery rules are the ones Derethee, Aerobics, Y2K and Sock Hop used, which worked in game.

This time the pictures are made through the image API, at the user's word (2026-11-29: "go ahead and use the API. I'm
curious what the results will be"); earlier outfits' icons were made by the user from the brief. Calls are logged in
`reference/game/mosh-pit/refpack/calls.jsonl`, prompts beside them, against the outfit's $10 cap.

## What to deliver

- **Image:** one PNG per icon, **1024 × 1024**, 8-bit RGBA, sRGB.
- **Background:** real alpha from the API's `background=transparent` (`tools/refpack_call.py --background=transparent`).
  Asked for as flat `#00FF00` in the prompt alone, five of seven pictures came back on a dark glowing backdrop instead.
  Every corner pixel ends at alpha 0.
- **Framing:** the item is centred and fills about 90–95% of the square along its longer side (measured on the pixels
  the build keeps, alpha 16 and up), with a thin even margin. Fitted by script after keying.
- **Consistency:** the same camera and light across the set, from one shared prompt.
- **Not wanted:** text, logos, brand marks, a frame, a slot square, a rarity border, a floor, a cast shadow, a watermark,
  a mannequin, a stand, or any body, skin, hair, arms or legs. The game draws its own slot and frame.
- **Readability:** each is checked at 64 × 64. They must read as different things by **silhouette** first:
  - the top and cutoffs: two stacked shapes, a dark indigo top with a yellow badge over blue denim shorts with a black belt;
  - the wraps and glove: an upright black glove beside an upright black-and-cream striped wrap, cream bands in front;
  - the boots: a tall pair of black boots with rows of buckled straps and thick lugged soles.
- **Where they are saved** (the build turns each into the game's icon files; `docs/windows-workflow.md`, "Custom
  inventory icons"):
  - `projects/mosh-pit-top/art/icon/MoshPitTop.png`
  - `projects/mosh-pit-wraps/art/icon/MoshPitWraps.png`
  - `projects/mosh-pit-boots/art/icon/MoshPitBoots.png`
  - the container: `projects/mosh-pit-top/art/container-icon/MoshPitCrate.png`

## Reference images attached

| Icon | Attached |
|---|---|
| Crop Top and Cutoffs | `projects/mosh-pit-top/review/icon-reference.png` |
| Wraps and Glove | `projects/mosh-pit-wraps/review/icon-reference.png` |
| Buckle Boots | `projects/mosh-pit-boots/review/icon-reference.png` |

These are renders of the in-game models, alone on transparency, with the game's textures and default colours
(`tools/render_mosh_pit_icon_refs.py`; a 64 px copy is beside each). The source illustration is not attached: it shows a
person.

- The top and cutoffs are rendered as worn by an invisible figure, so the two float one above the other. Keep them so.
- The boots stand 20 cm apart on the body; the render shows them side by side as a pair, as boots are shown for sale.
- The wraps sit on both forearms and both thighs, which would render as scattered bits. The render lays them out as a set
  for sale: the glove upright with its forearm strap below it, the striped wrap upright with its bracelets and bangles on
  top, the thigh tapes and the crossed wrap in front. Each group is moved and turned whole, never reshaped.

## Shared prompt (every icon)

> Original semi-realistic painted 3D fantasy game item icon. One isolated clothing item, centred in a square, in a gentle
> three-quarter view from slightly above and in front. Faithful to the attached reference render's design, proportions and
> colours. Tactile, believable materials. Strong silhouette and broad shapes that remain readable at 64 x 64. Soft
> upper-left key light, faint cool rim light, the item's own colours. Genuine transparent background: nothing at all behind
> or around the item, no glow, no vignette, no backdrop, no floor, no shadow. No text, logo, brand marks, frame, slot square, shadow, watermark,
> mannequin, body, skin, or copied game icon.

## Subject lines (one added to the shared prompt)

The colours are the maps' at the default dye: each material's swatch mean, which the texture script uses as that
channel's default (`projects/mosh-pit/review/stage6-texture-*.json`, `colours`). Highlights will paint lighter.

**Mosh Pit Crop Top and Cutoffs:**

> Subject: a punk crop top above a pair of denim cut-off shorts, shown as if worn by an invisible figure (hollow inside,
> no body), the top floating a little above the shorts:
>
> - **Top:** a sleeveless V-neck crop top in thick, worn, dark indigo-purple cloth (`#2C2738`), its armholes, neck and hem
>   raw cut edges with a few short frayed tufts. Five round pin badges: one large yellow badge (`#F2B705`) with a black
>   circled-A on one side of the chest, and on the other side three small pewter buttons and one small multicoloured one.
> - **Shorts:** very short, worn blue denim cut-offs (`#324556`) with pale fades and whisker marks, tan topstitching
>   (`#BF9455`), ragged rips on the front showing cream cloth behind, a frayed pale hem, and the cream pocket bags
>   (`#D3CABE`) hanging below the hem at each side.
> - **Belt:** a wide black leather belt (`#222424`) through denim loops, with a chunky, worn pewter buckle (`#C5BAB0`).

**Mosh Pit Wraps and Glove:**

> Subject: a set of punk arm and leg wraps laid out together as a set for sale, no body:
>
> - **Glove:** one long black leather glove (`#222424`), standing upright with the fingers up, wrinkled along the forearm,
>   and a narrow black leather strap with a small pewter buckle beside its cuff.
> - **Striped wrap:** standing upright beside the glove, a forearm wrap of two strips wound round and round, one black and
>   one cream (`#D3CABE`), making bold stripes; at its top a stack of black leather bracelets and thin brass bangles
>   (`#CEAD70`).
> - **Thigh tapes:** in front, lying low, two plain cream cloth bands and one long cream strip wound into a crossed loop.
>
> Keep the three groups separate and clear. One glove only.

**Mosh Pit Buckle Boots:**

> Subject: a pair of tall black leather boots, shown as if worn by invisible legs (hollow at the top, no legs), standing
> side by side, one slightly behind the other:
>
> - **Boots:** scuffed black leather (`#222424`) to mid-calf, a rounded toe with a toe cap, a padded collar and a tongue.
> - **Straps:** three wide leather straps round each shaft and one closure strap across the ankle, each with a square,
>   worn pewter buckle (`#C5BAB0`) on the outer side.
> - **Soles:** thick black rubber soles with a deep lugged tread.
>
> Both boots show. No laces, no zips, no logos.

## The container

The container is the bag in the Tutorial Chest that holds the three items. Without its own icon the build gives it the
vanilla backpack. The earlier outfits' containers: Derethee a wicker picnic basket, Aerobics a turquoise gym bag, Y2K a
pink fuzzy purse, Sock Hop a mint 1950s handbag. Every container sits in the dusty pink slot frame (`#CE84A2`).

Four options were painted for the user to pick from (`projects/mosh-pit/review/container-options.png`): an army-surplus
satchel, a stickered guitar case, a red tartan backpack and a milk crate with records. The user, 2026-11-29: "Milk crate".

**Container:** a scuffed red plastic milk crate used as a carry-all, a few vinyl records in worn sleeves standing in one
side, and the outfit piled in the other. Red sets it apart from the black, blue and cream items and from the other
outfits' containers. Saved as `projects/mosh-pit-top/art/container-icon/MoshPitCrate.png`; the bag is named
"Mosh Pit Milk Crate" (`projects/mosh-pit-top/loot.json`).

**Subject line** (added to the shared prompt, with "One isolated clothing item" replaced by "One container with its
contents"):

> Subject: a scuffed red plastic milk crate used as a carry-all, a few vinyl records in worn sleeves standing in one side,
> and blue denim shorts, a black boot and cream cloth piled in the other. The container is the larger shape and fills the
> square; the clothes only peek out of its top. It must read at 64 x 64 by its own shape and colour.

**What came back that is not the outfit's:** the boot in the crate is a laced boot, not a buckle boot. At 64 px it reads
as a dark boot; say if it should be repainted.

## After generating

Each picture is keyed, fitted and checked by `tools/fit_icons.py`: size 1024 × 1024 RGBA, every corner at alpha
0, fill 90–95% at alpha 16 and up, metadata stripped, a 64 px copy looked at beside the others.

## The Crop Top and the Cutoffs on their own (2026-12-15)

Two more item icons, for the camp clothes items split from the Crop Top and Cutoffs (1.0.0.19): the **Mosh Pit Crop
Top** and the **Mosh Pit Cutoffs**. Same delivery rules, shared prompt and checks as above.

**Where they are saved:**
- `projects/mosh-pit-crop-top/art/icon/MoshPitCropTop.png`
- `projects/mosh-pit-cutoffs/art/icon/MoshPitCutoffs.png`

**Attach two pictures to each** (`references/release.md`, "When pieces of a set get icons of their own"):

| Icon | Shape and camera | Material and light |
|---|---|---|
| Crop Top | `projects/mosh-pit-crop-top/review/icon-reference.png` | `projects/mosh-pit-top/art/icon/MoshPitTop.png` |
| Cutoffs | `projects/mosh-pit-cutoffs/review/icon-reference.png` | `projects/mosh-pit-top/art/icon/MoshPitTop.png` |

The renders are the in-game meshes alone on transparency, as worn by an invisible figure
(`tools/render_mosh_pit_icon_refs.py -- --item=crop|cutoffs`; a 64 px copy beside each). The shipped set icon is there
so the two match it: the same paint, cloth, wear and light. Paint each piece as it looks in the set icon, only alone
and larger.

**Readability at 64 px**, beside the set icon (two stacked shapes): the crop top is one wide dark shape with the
yellow badge; the cutoffs are one blue shape with the black belt across the top and the cream pocket bags below. The
three must read as different items.

**Subject lines** (each added to the shared prompt; add "Match the paint, materials and lighting of the second attached
image, the same garment in a set"):

**Mosh Pit Crop Top:**

> Subject: a punk crop top alone, shown as if worn by an invisible figure (hollow inside, no body), nothing below it:
> a sleeveless V-neck crop top in thick, worn, dark indigo-purple cloth (`#2C2738`), its armholes, neck and hem raw cut
> edges with a few short frayed tufts. Five round pin badges: one large yellow badge (`#F2B705`) with a black circled-A
> on one side of the chest, and on the other side three small pewter buttons and one small multicoloured one.
> No shorts, no belt.

**Mosh Pit Cutoffs:**

> Subject: a pair of denim cut-off shorts alone, shown as if worn by an invisible figure (hollow at the waist and legs,
> no body), nothing above them: very short, worn blue denim cut-offs (`#324556`) with pale fades and whisker marks, tan
> topstitching (`#BF9455`), ragged rips on the front showing cream cloth behind, a frayed pale hem, and the cream pocket
> bags (`#D3CABE`) hanging below the hem at each side. A wide black leather belt (`#222424`) through denim loops, with a
> chunky, worn pewter buckle (`#C5BAB0`). No top.

**After generating:** `tools/fit_icons.py` as above, then look at all three garment icons at 64 px side by side.
