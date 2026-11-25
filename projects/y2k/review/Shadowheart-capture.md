# Shadowheart turnaround: source check

2026-11-25. User selected Shadowheart and the most recent saved game for the
[screenshot turnaround workflow](../../../docs/screenshot-turnaround-workflow.md).
The intended destination is `projects/y2k/art/promo/`.

## Latest save and identity

The save tool's ordering and local file timestamps agree on
`Garlorn-4525126131040__AutoSave_0/AutoSave_0.lsv`, saved 2026-11-25 at
08:51 Eastern Standard Time [measured]. Inspection used a copied LSV under
ignored `reference/game/y2k-promo/save-latest/`; the original was not changed.

The fourth active-party entry in `SaveInfo.json` has origin
`MoreHirelingsCompanions_Companion_Shadowheart`, race `MoreHirelings_Shadowheart`,
and position (-649.2048, -0.5439, -177.0040) in CAMP_SUB [saved]. NewAge's creation
name is **Echo Shadowheart**, with entity `a05d08b0-6fbe-fd6b-5562-06ea8ad00ab8`,
owner 133, creation-name row 7, appearance row 8 and portrait row 7 [saved].
Globals confirms the same entity in its creator and character component, with
TreeIndex 133. The creator template is `c548f169-b3af-5cc5-bbf5-4f8e176b3b4c`.
These joins were checked rather than reusing older Serelith row numbers.

Her recovered 300 × 300 saved portrait shows Shadowheart with black hair, blunt
bangs, face-framing strands and a tied braid, pointed ears, fair skin and dark
eye makeup [reviewed]. This portrait establishes a visual identity reference;
it does not show the current outfit or confirm its dyes or back construction.
Do not substitute white-haired Shadowheart or the old Derethee companion render.

Evidence and extraction helpers remain in ignored
`reference/game/y2k-promo/save-latest/`: `capture.json`,
`extracted/SaveInfo.json`, `extracted/Globals.lsx`,
`extracted/appearance-owners.json` and `extracted/owner-133-portrait.webp`.
The save contains Y2K tee, jeans and accessories items; their presence alone
does not prove which copies are equipped or their displayed colours.

## Native game-data rendering

The user clarified and authorized the game-data approach on 2026-11-25. The
four-view presentation follows the screenshot workflow's layout, but its figures
are rendered from native assets in Blender, rather than synthesized from captures.
No screenshots are required for this approach.

Saved colour UUIDs resolve against local character-creation banks to
`HUM_Pallid_-1`, `HAIR_Color_BlackNeutral` and `Elf Green A` [resolved]. The
installed More Hirelings Companions character visual uses the native Shadowheart
head and `HAIR_HUM_F_Shadowheart_Spring` hair. The original companion renderer's
skin, body and eye maps were rebaked with these saved colour presets. The saved
Makeup 09 selection agrees with the installed visual's index 8 and intensity 0.8.

The three current HUM_F outfit GLBs supply the tee, jeans and sneakers, sunglasses
and waist chain, using the matching current dye-mixed texture previews and authored
physical maps. Outfit colours are their authored defaults; saved equipment dyes
were not reconstructed. The HUM_F body hides its covered thigh, knee, shin and foot
regions. Shoulder/elbow rotations straighten both arms horizontally; native head
Neutral_B supplies the face pose. Hair and cloth remain static.

The face preview was displayed beside the save's portrait before rendering the
full-body views. All four views were then reviewed for garment coverage, complete
framing, profile direction and matching scale. Native shoulder, elbow and wrist
heights agree within 0.000003 m [measured]. The user's likeness approval remains
pending; the studio lighting differs from the saved portrait's lighting.

## Delivered artwork

The user subsequently supplied `shadowheart-head.png` and requested a face
correction. The [v2 revision](../art/promo/Y2K-Shadowheart-360-Tpose-v2-edit.md)
uses that screenshot as the face/fringe authority, with a built-in image edit
of the original sheet. Its method and actual resolution are recorded separately;
the original native renders below remain available.

- [Master, 3840 × 1536](../art/promo/Y2K-Shadowheart-360-Tpose.png).
- [1080p copy, 1920 × 1080](../art/promo/Y2K-Shadowheart-360-Tpose-1920x1080.png).
- [Render record](../art/promo/Y2K-Shadowheart-360-Tpose-render.md).

The master orders FRONT, LEFT, BACK, RIGHT on a subtle charcoal background.
Orthographic views share head and sole heights; the profiles have narrower
columns and correctly foreshortened arms. The 1080p copy fits the complete sheet
to 1920 × 768, with 156 px black bars above and below. Both are opaque sRGB PNGs.

Blender 4.5.14 / Cycles HIP, 128 samples with denoising for the final views;
24 samples for previews. Native view renders, local scene, shader configurations,
scripts, input hashes and measurements remain in ignored
`reference/game/y2k-promo/`, including `provenance.json` and `turnaround.blend`.
The 85 repository unit tests passed. Image metadata was stripped, and the final
repository image check reports zero files carrying metadata.

These are Blender reconstructions, not in-game screenshots. Lighting, skin
subsurface scattering, hair and eye shading approximate the game; the views do
not establish in-game fit, animation, cloth behaviour or body coverage. No game,
profile, mod or save was changed; the original save's hash was checked again.
