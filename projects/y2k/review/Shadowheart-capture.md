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

## Required screenshots

The four directional screenshots have not yet been located. The game was closed
when checked. Searched the current project's local files, Windows Pictures and
Videos captures, and Steam's standard screenshot location. No matching front,
left, back and right set was found. Asked the user for their location.

Expected inputs, in generation order:

1. `temp/y2k/screenshots/front.png` — full body and primary face identity.
2. `temp/y2k/screenshots/left.png` — nose facing left.
3. `temp/y2k/screenshots/back.png` — complete rear construction.
4. `temp/y2k/screenshots/right.png` — nose facing right.

Keep the same character, outfit pieces and dyes across all four captures.
Strip metadata after receiving them, inspect all views, then write the exact
outfit invariants and generate the sheet. A portrait and item icons do not
supply the four screenshot views required by the selected workflow.
No turnaround has been generated, and no game, profile, mod or save was changed.
