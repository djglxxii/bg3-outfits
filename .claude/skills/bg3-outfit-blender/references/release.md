# Icons, thumbnail and release

The steps and file facts are in `docs/windows-workflow.md`: "Custom inventory icons", "Publish
through the Larian Toolkit" and "Release on mod.io". This guide adds what Derethee's release
and the two after it taught, the judgment calls and the user's standing rules. The worked examples are
`projects/dorothy/icon-brief.md`, `projects/dorothy/thumbnail-brief.md` and
`projects/dorothy/publishing/modio-listing.md`; the Y2K files of the same names are the latest. A listing
starts from `docs/modio-listing-template.md`; `projects/sock-hop/publishing/modio-listing.md` is it filled in (§2).

## 1. Art the user generates from a brief

The user makes icons and the mod.io thumbnail with their own image model. Your part is the
brief: what to deliver, what to attach, a shared prompt, and the checks after generating.

- **What to attach.** Renders of the actual in-game models (`tools/render_dorothy_icon_refs.py` writes each
  project's `review/icon-reference.png`, with the shared `scripts/iconref.py`), or a character sheet rebuilt
  from in-game screenshots (`projects/dorothy/art/promo/Derethee-360-Tpose.png`, local and untracked). Never
  attach the source's photos or video frames: they show a real person and are someone else's work. Never attach
  Larian art.
- **Characters from the source.** Paint them as originals. Derethee's thumbnail brief kept its
  witch clear of the 1939 film's and *Wicked*'s designs, and named neither in the prompt.
- **Item icons.** One PNG per item in `art/icon/`: 1024 × 1024 RGBA, every corner at alpha 0,
  the item filling 90–95% of the square, the same camera and light across the set. No text,
  frame, slot square, floor, shadow or body. Look at each one at 64 px: the items of a set must
  differ by silhouette and colour alone. A set that is all one colour differs by silhouette, and the
  container by colour: the Aerobics items are all pale pink and white, so the brief gave the bag
  pink's complement. Measure the 90–95% fill on the pixels the build keeps, alpha 16 and up (`HAZE` in
  `bg3outfits/icons.py`). Generated art leaves faint haze toward the canvas edge (about 4,000 pixels of alpha 1–15
  in each Sock Hop icon [measured]), so bounds taken above alpha 0 read as a full square. The Sock Hop finals fill
  92–94% (`projects/sock-hop/review/icon-validation.md`).
- **Pieces that sit apart on the body.** An icon reference renders the item in the place it's worn,
  which works for one garment or a pair of shoes. A headband and two wristbands sit 1.2 m apart: the
  render is mostly empty and reads as dots at 64 px. Arrange such a set as it would be shown for
  sale. Copy the rest-pose meshes, move and turn each piece whole (never reshape it), and view from
  higher: the headband levelled (its forehead line rises 12°), the wristbands upright in front
  (`tools/render_aerobics_icon_refs.py`; `projects/aerobics/icon-brief.md`).
- **When pieces of a set get icons of their own, give the brief two references.** The finished set icon
  supplies the material and the lighting; each piece's isolated render supplies its shape and camera. Compare
  all of them at 64 px: the single pieces and the combined set must read as separate items (Aerobics' Terry
  Headband and Terry Wristbands beside the set; `projects/aerobics/review/icon-validation.md`, "Terry Headband
  and Terry Wristbands"; the user's own icons shipped in 1.0.0.27).
- **A long thin piece is coiled.** A waist chain's worn ring (246 mm) beside 156 mm sunglasses makes the
  glasses a third of the picture and the chain one pixel wide at 64 px. Lay its rings of vertices along a
  double loop of the same length, so the links keep their size (`coil` in `tools/render_y2k_icon_refs.py`).
  The brief still asks for the chain and the wire drawn about twice as thick.
- **`scripts/iconref.py`** has the camera, lights and preview material, and what the last outfits needed:
  one item posed (a tee's sleeves hang with `arms-down-20`), see-through lenses, a world light for polished
  metal, the flip for the mirror-handed workbench with the key light still upper left, part of a tall
  subject (`zrange`), and the metadata strip with a 64 px copy. A new outfit's script is arrangement only.
  Before rendering, drop the faces the game culls from outside, such as a lining made of the skirt's faces wound
  inward: Cycles draws both sides, and the first Sock Hop dress reference showed its skirt in white blocks
  (`drop_petticoat` in `tools/render_sock_hop_icon_refs.py`; the pose renders leave it out the same way unless given
  `petticoat=1`, `tools/render_sock_hop_poses.py`). Check every one-sided shader trick before an icon render.
- **Colours in a brief are the maps' at the default dye.** Read them off the item in the icon's own view with
  `iconref.py`'s flat mode: add `--flat --flat-parts=SH_Region --out=<scratchpad>` after the outfit's icon-reference
  script's `--`. It renders the albedo through an emission shader, with no lights and exposure 0, to
  `icon-<item>-flat.png`, and prints each part's median over its light pixels: the darkest quarter is left out [mine],
  since the AO is baked into the albedo. `--flat-key=<image>` splits a part by an image with the albedo's layout: the item's
  `MSK.png` (its path) parted the Sock Hop skirt's dots from its felt, while its `preview_design.png` was older than the
  albedo and put the dots on black felt. The Sock Hop subject lines came from such a render
  (`projects/sock-hop/icon-brief.md`, "Subject lines"; the flat mode gives the dress's within 3 levels); highlights
  will paint lighter. The thumbnail brief takes its colours from the icon brief.
- **Container icon.** A `loot.json` container can have its own icon in `art/container-icon/`,
  with the same rules. Derethee's is a wicker picnic basket with the outfit draped over it.
  **Sketch it before writing its brief.** The user names an object or sends a photo. A five-minute layout
  drawn from shapes, with the 64 px copy under each variant, settled the Y2K purse's colour, emblem and fur in
  one exchange. The sketch then served as the attachment instead of the photo, which showed a brand's
  character (`projects/y2k/review/purse-sketch.png`).
- **A coloured outline round an icon can be the game's rarity frame.** Look in the PNG before editing it: the
  Y2K bag's "green outline" was `rarityFrame_uncommon`, drawn by the inventory. Items and containers are Common
  on every outfit (the user, 2026-11-25; the builder's default), and a container's frame is drawn into its slot
  icon (`docs/windows-workflow.md`, "Container frame"). To show the user choices, composite the built icon in
  the game's own slot frame.
- **Thumbnail format, every outfit** (the user, 2026-11-20). Show an example character wearing
  the outfit, beside each item shown on its own and labelled with its in-game name, under the
  mod's title. The model is `projects/dorothy/art/modio/Derethee-items-explained-1920x1080.png`.
  Write each outfit's brief from `docs/modio-thumbnail-template.md` (the user, 2026-11-23: "This
  will be our standard mod.io thumbnail style"). It has the measured layout, colours and lettering,
  and the panel layouts for one to six items. The image model takes the outfit from the item
  icons. The brief names their paths and the output path, so nothing is attached.
  `projects/aerobics/thumbnail-brief.md` is a filled copy. A painted scene can go in the gallery
  instead. Deliver a 1920 × 1080 PNG. mod.io takes JPG or PNG, at most 8 MB and at least
  512 × 288, preferably 16:9. Look at it at 320 × 180, mod.io's smallest copy.
- **Compare each icon with the current model before a thumbnail brief names it.** The thumbnail takes the outfit
  from the icons, so it inherits whatever they still show. The Y2K jeans were slimmed after their icon was drawn
  (826 to 644 mm round the calf), and in a large panel the two cuts would not have matched. Where the
  model has moved on, name a fresh render from the icon's camera (`tools/render_y2k_icon_refs.py --item=jeans
  --out=...`, 6 seconds) and leave the icon alone.
- **A particular character is one reference file.** The image tool takes five reference paths at most, and a
  three-item thumbnail already names four. Put the user's four screenshots side by side with the face and
  neck enlarged, the game's button prompts covered and the originals untouched
  (`projects/y2k/review/thumbnail-character.png`). Use the screenshots, not a redrawn turnaround sheet: Y2K's sheet
  lost the chain's twist, drew the round button as a diamond and dropped most of the stitching.
  Describe her pose from that file, never from memory: name each direction in the picture's frame and check it
  against the pixels. When the user wants the pose kept, the file decides and the words only point at it, and the
  brief proposes no change to her look (the user, 2026-11-27: "just keep the same pose and face expression"). The
  Sock Hop brief said she looks to the picture's left; the screenshot shows the right, and the prompt followed the
  screenshot (`projects/sock-hop/review/thumbnail-character.png`; the brief is corrected).
- **Check the lettering letter by letter.** Zoom in on every wrapped label and on the title beside its border:
  Y2K's spelling was right, and a "g" ran into the capital on the next line and the title's "f" into the
  border. Such a flaw doesn't need a new image. Move the line over a clean plate of its background, in a copy
  outside `art/modio/`, and let the user choose (`projects/y2k/review/thumbnail-validation.md`).
- **A rendered character instead.** The example character can be a Blender render of a companion
  or the user's own character wearing the actual outfit (the `bg3-character-render` skill; Derethee's
  Shadowheart, Karlach and Serelith in the untracked `projects/dorothy/art/promo/`). It shows the
  real meshes and the texture script's dye mix, so it can't invent pieces the way a generated image
  can; still check the dyes are the defaults the listing describes. It shows Larian characters: use
  it as the image. Attach it to an image-model brief only when the user asks for that route (Mosh Pit, 2026-11-29: one paint
  pass over the render, the cover then assembled by script; `docs/modio-thumbnail-template.md`, "Assembled by script"). Credit any other author's head or
  hair mod it shows, by the name and author in that mod's own files (§2).
- **A cover with no chained edits.** When the image model's repeated edits degrade a cover (the user, 2026-11-29),
  make each part once and assemble by script (`docs/modio-thumbnail-template.md`, "Assembled by script";
  `tools/compose_thumbnail.py`; Mosh Pit's cover, published):
  - The character is one paint pass over a picture of the real thing, with an enlarged crop of the head as a second
    image. The user's in-game screenshot of the outfit worn is the best reference: both variants kept her face, pose
    and every piece. A Blender render of a companion also held the outfit, but the user rejected that cover.
  - The prompt describes the character without naming her, lists each piece with its counts and sides in the picture's
    frame, and says "do not mirror". Say "white" for white hair: "pale warm-white" came back blonde.
  - Ask for the scene to darken toward the panels' side, and pick the variant that does.
  - The frame and ornaments are an earlier cover's own pixels, cleared; the items are the icons; the words are set in a
    font. Paint a cleared title band new: a smoothed fill leaves ghosts of the old letters.
  - A new tagline or character is then a rerun, not a new image.
- **What a thumbnail borrows.** Set the image beside the style reference. The reference gives the frame, panels and
  lettering; anything else in the same place is copied. Sock Hop's first cover took Derethee's tent, lantern and chest
  where Derethee has them, and a second pass confined to the backdrop gave it its own. After any retouch, check every
  depiction of that item: a retouch of the leader line on the character put a second gold pin on the dress panel.
- **Keep retouch passes few, and check the canvas after each.** The user prefers as few image edits as possible,
  because detail degrades across passes. One pass to shorten a leader line came back at 1671 × 941 [measured] for a
  1920 × 1080 picture: resize once to the delivery size, then look at the 320 × 180 copy
  (`projects/sock-hop/review/thumbnail-validation.md`, "Refreshed Shadowheart cover").
- **After generating.** Check the pixels, not the prompt: the generator returned 1254 × 1254 RGBA for a 1024
  request (Y2K's four icons again, and Sock Hop's dress and shoes), and one icon's corners came back at alpha 14
  and 5. Clear alpha below 16, as the icon builder does, and resize on premultiplied alpha. Measure the framing at
  that cutoff, and save the 1024 master as the brief asks (8-bit RGBA, sRGB; the build reads the bytes as sRGB
  either way). Then check every piece against the real outfit, counts included (six buttons, the stocking bows, the
  boot soles). An image of a different outfit misleads the people who download it. Keep only the final PNG in the
  repo; drafts go in the untracked `art/promo/`.
- **Hidden text.** Image-model PNGs can carry their prompt in a text chunk or content credentials
  (C2PA, a `caBX` chunk). Derethee's cover, gallery image and bag-icon source each held a
  `Generation` chunk; three turnaround sheets held C2PA. Strip every image as it arrives, without
  asking (`AGENTS.md`): `python outfit.py strip-metadata <files or folders>` keeps the pixels and
  colour profile byte for byte and checks them. The builder strips the `art/modio` PNG as it
  copies it into the pak, but gallery images and anything uploaded by hand go as they are, so
  strip them first. Icons are converted to DDS, so their PNG chunks don't ship.
  A file's name can say which generator made it, and so can a link to it: rename a source image as it enters
  the repo (`source/outfit.jpg`) and fix any notes that name it. In one reference set, 20 of 22 files
  carried C2PA, EXIF or JPEG XT records (`projects/mosh-pit/reference/`, 2026-11-27).
- **Never say in public text that art was AI-generated**, and don't propose a disclosure line.
  The user objects to advertising it. Leave it out of listings, release notes, credits and Mod
  Manager text.

- **Icons through the image API, when the user asks for that route.** One call per icon with the item's own reference
  render attached and a transparent background (`tools/refpack_call.py --background=transparent`), then
  `tools/fit_icons.py`. A combined item's reference paints each garment's collection with its own previews.
  Four icons passed first time for $0.26 (`projects/hello-owlie/icon-brief.md`).
  - **A colour change is an icon change.** Check the icons whenever an item's default colours move. Re-render the
    reference from the stage-6 previews (dye-mixed, so they show the colours as built) and name the colours in the
    prompt as well ("exactly the colour of the tee in the reference"). To recolour a container icon the user approved,
    send that icon first and the new reference second and ask for "the same design ... recoloured": it kept the shape,
    crest, zip and charm and changed only the colours (Pop Princess 1.0.0.21, three calls, $0.18, all usable first
    time; `tools/render_pop_princess_icon_refs.py`).
  - **The transparent background can come back with solid streaks.** One icon had two grey bars at the canvas edges
    above alpha 16, so the fitter framed the whole canvas. Keep only the subject's connected shape: grow it from a seed
    in its middle through alpha ≥ 16, drop the rest, then fit (`failure-modes.md`, "Icons, the Toolkit and release").
  - A user's own full-colour artwork can go in as a second picture: the model kept its shapes and blurred the lettering,
    as asked.
  - **Show a dark item on mid grey.** The reference is RGBA, and the colour under alpha 0 is black, so a black lace choker
    all but vanished. Composite the reference on grey (150, 150, 155) [mine] before attaching it and say the grey is only
    there to show the item; the call still returns real alpha (Pop Princess choker, first time, $0.054;
    `reference/game/pop-princess/refpack/prompts/icon-choker.txt`).
  - **The icon's proportions come from the item, never from another icon.** Before showing an icon, measure each piece's
    width to height in it against an orthographic front render of the model, and scale it sideways to match. Don't ask
    the model to "fill the square": it closes gaps by widening. The Peekaboo crop tee and mini skirt came back 12-13%
    too wide [measured: tee 1.97 against the model's 1.74, skirt 1.49 against 1.33], because the model draws short pieces
    a full tee's and skirt's width; a comparison with the full-length Modest icon had hidden it. Scaled to 0.89 of its
    width, it passed (`projects/pop-princess/review/icons-v5-peekaboo-squish.png`; `failure-modes.md`).
- **A new item beside items that exist** (Pop Princess Mary Janes, a fourth item): rename an existing item when the new
  one would share its name ("Pop Princess Leg Warmers and Mary Janes"), and add the new item to the bag's `loot.json`
  items and its description. The meshes are in `modelling.md`, "Fork the nearest item that passed in game".
  Every item a bag holds needs its own `loot.json` with `{"delivery": "none"}`, or it lands loose in the chest as well
  (Pop Princess 1.0.0.21); the bundle build now refuses that double (`chest_twice` in `bg3outfits/bundle.py`).
- **Pieces also shipped as items of their own share one texture set.** The split item's `material.json` names the
  item whose textures it reads (`textures_from`), and the bundle keeps one copy of identical DDS files
  (`share_textures` in `bg3outfits/bundle.py`): Tangerine Tide's pak went from 104 MB to 54 MB [measured]. Its own
  `mask_slots` keep the other half of the underwear showing (`docs/windows-workflow.md`, "Paint textures").
- **A piece moved out of an item into its own item** (Harlequin's choker into two Underwear items, 1.0.0.57;
  `tools/split_harlequin_choker.py` is the pattern; handbook 2026-12-11, "Moving a piece out of an item"):
  - Cut it from the built GLB, not the .blend, at every level, so the source item's distance versions carry over.
    Assert the piece's triangle count and that every other body's fit has the same triangles and UVs; make the
    script refuse to run twice. When checking in Blender, keep only the `HUM_F_ARM_*` objects: its glTF import adds
    bone-shape "Icosphere" meshes.
  - Its maps are moved texel for texel (`uv-layout.md`, "Adding a part to a finished item"). A new BM with no clear
    texels fails the cut-out shader's check: give it a clear block (64 px in a corner).
  - Worn with another garment in one item, it is a second material: the piece's meshes with their own `layer_suffix`
    and maps, interleaved with the other's level by level. Assert the two GLBs' joints and inverse bind matrices
    match first.
  - The source item keeps its vertex bytes and its maps; only its triangle indices are renumbered.
  - Listing the new items can push the bundle description past mod.io's 250 characters (the build warns).
  - Review the source item again after the move: fresh eyes found the choker, a rigid closed band with only a back
    clasp, had no way to open round a neck, which earlier reviews missed (`accessories.md` §10).
- **Check an icon's reference render for pieces that left the item.** A reference script that renders an item's
  collection draws whatever the collection still holds: the Motley's reference took in the choker after it became its
  own item, and the old icon showed it floating over the neckline. Leave it out of the render, say "nothing floating
  above the neckline" in the prompt, and check the built DDS (`tools/render_harlequin_icon_refs.py --item=motley`;
  handbook 2026-12-11, "Motley icon without the choker").
- **A new outfit's cover is a spec, not a new script:** `tools/compose_thumbnail.py --spec=<json>` (title,
  tagline, painting, items, leader dot, glow and gem colours; `projects/hello-owlie/thumbnail.json`). Set the leader
  dot per painting: with a new hero painting the spec's old dot (330,470) fell on her crotch; (402,372) landed on the
  belt band (Harlequin, 2026-12-11).
- **What a screenshot hides, the painting invents.** The game's button prompts covered the boot soles and both
  candidates painted a tread the model lacks. Ask for the feet clear of the prompts, or describe the hidden part.
- **Icon previews from the game maps.** An outfit whose maps are written straight as BM/NM/PM/MSK has no stage-6
  previews for `scripts/iconref.py`. Make them from the maps: tone times the default dye of the channel MSK names, the
  normal unpacked from `bg3-ag` (`previews` in `tools/render_mulhorandi_icon_refs.py`).
- **A whole outfit in the A-pose spreads its arm pieces far out:** lower the arms 35° [mine] for the reference. A
  jewellery set stands in a row, each piece turned upright. Six such icons were kept as painted and "look good in game".
- **A save character on the cover without rebuilding her head.** Two pictures in one paint pass: a render of the outfit
  on the fitted body in the game's idle with a placeholder head, and the character's saved portrait enlarged to 1024 px
  (read from a copy of the save; find components by name, their indexes differ between saves). The first candidate was
  usable. The user: "these thumbnails don't have to be accurate." The full reconstruction is the `bg3-character-render`
  skill (`projects/mulhorandi-priestess/thumbnail-brief.md`, `reference/game/mulhorandi-priestess/naeris/`).
- **Gallery pictures and the turnaround are in-game shots** since 2026-12-06: the `bg3-ingame-photos` skill (Photo
  Mode driven by Script Extender, Shadowheart for Body Type 1, Echo Karlach for Body Type 3, the same camp spot for
  every outfit). Generated T-pose turnarounds read as fake to players and were replaced on every live page. The
  render routes below stay for icon references and covers only.
- **A turnaround from renders alone.** Four renders of the dressed body (front, both sides, back) plus the painted cover
  figure as the identity picture gave a clean four-view sheet in one call at 2560 × 1024. Look at which way each side
  render faces before labelling it (`docs/screenshot-turnaround-workflow.md`).
- **Combination items on a cover:** show every worn item, each in its own panel (no three-panel cap, the user
  2026-12-03). A variant of an item shown goes in a note under its label instead of a panel of its own (below). Break
  long item names in the label, and write the spec with `json.dumps`.

- **A title with a letter that hangs below the line** (a q, g, p, y) reached into the tagline at the standard size:
  `tools/compose_thumbnail.py` now lifts such a title 8 px and shrinks it until it clears the tagline by 6 px, and
  narrows the band's feather so the plate's own letters don't ghost at its ends (Harlequin, 2026-12-01).
- **Check whose portrait a save holds.** The character in the user's test screenshots can be a hireling in that save and
  not the save's own character: read the party list as well as the portrait before describing her.
- **A long thin item lies diagonally in its icon.** An upright opera glove was a sliver at 64 px; turned 42 degrees in
  the reference and asked for corner to corner, it read (`projects/harlequin/icon-brief.md`).
- **The figure render for a cover gives skin pieces the skin material.** A `_Skin` mesh carries the body's UVs, so
  with the item's maps it drew the tunic's atlas on her thighs (`reference/game/dragon-officer/maddala/render_hero.py`
  has the fix; Harlequin's copy lacks it).
- **The cover shows only worn items, never the bag** (the user, 2026-12-03: "only render worn items in the mod.io
  thumbnail image"). A two-item outfit gets two tall panels: `tools/compose_thumbnail.py` lays them out when its spec
  lists two items. Dragon Officer's first cover put its Kit Bag in a third panel and was redone.
- **Four items, and a note under a label.** With four items in the spec the composer lays them out 2 × 2, built from the
  plate's own stacked panels. An item's optional fourth field is a note set in italics under its label: Pop Princess's
  Peekaboo panel reads "(also as the Modest Tee and Skirt)" (the user: show the Peekaboo version "and in text below in
  parens say something about "modest" versions also"). Label lines start 8 px tighter than the font's and open, all
  labels alike, until no line's ink comes within 4 px of the next [mine]; at -8 a "g" touched a "J" below it. A new
  layout's faults showed at full size and not at 320 px: look at both (`docs/modio-thumbnail-template.md`, "Panel
  layouts"; `projects/pop-princess/thumbnail-brief.md`).

## 2. Player-facing text

- **Name bodies the way the game does.** Write "Body Type 1 humans, elves, half-elves, drow and
  tieflings", never internal keys like `HUM_F`. Say "female gnomes" and "female halflings", not
  "gnome women" (the user, 2026-11-22); Body Types 1 and 3 stay numbered. That goes for the Mod Manager
  text and the listing.
- **Number the bodies as the character creator does:** 1 feminine (`HUM_F`), 2 masculine (`HUM_M`), 3 strong
  feminine (`HUM_FS`, Karlach's), 4 strong masculine (`HUM_MS`). The creator's `BodyTypeTemplate` buttons carry those
  numbers (`CCLib_k.xaml`), and mod makers don't agree on one: the user, 2026-11-27: "let's refer to the body type as
  the game does". Texts here called `HUM_FS` "Body Type 2" until then and were renumbered; file names and JSON keys
  kept the old 2 (`body-type-2-plan.md`, `review/body-type-2/`, `bt2`), and so do Derethee's paks up to 1.1.0.26.
- **A tooltip says only what the item is:** what it looks like and is made of, briefly. The bodies that can wear
  it and the slot it takes go in the Mod Manager text and the listing. The user, 2026-11-25: "keep the
  description to just what the item is. don't mention body type or which slot it fits in." Derethee's and the
  Aerobics tooltips are cut the same way in source, for their next update. A tooltip is the `description` in
  `outfit.json` or `loot.json`, changed under the existing handles. What it no longer says (an Underwear-slot
  item comes in place of underwear) must be in the listing.
- **Don't explain a joke the art makes.** The user had the line about the mind flayer on the Y2K handbag taken out:
  "keep the joke silent". Name what the item is and leave the rest for players to find.
- **Reread every description against the item as it ships.** Descriptions are written from the plan, and
  the look changes after that: the Aerobics leotard's tooltip still said "glossy hot-pink … purple belt"
  seven builds after the default became pale pink, the cloth matte and the belt white. At the text
  stage check, for each item: the default dye's colour, the material as the last in-game fix left it,
  each piece's colour, and, in the Mod Manager text and the listing, the slot and the list of items in the
  bundle and the bag. The bag called all
  its contents camp clothing after an Underwear-slot item joined them, and the bundle's text left one
  item out. Change the text under the existing handles.
- **Plan the summary's room for the next body.** Each new body needs a cut somewhere in the
  250-character summary: Derethee's reached 247 with Body Type 3 and has been reworded for each body
  since. Write the next body's wording when you write the current one.
- **Which bodies wear a HUM_F mesh.** The builder copies the parent's race map, so these bodies
  reach the HUM_F mesh through `DefaultParent` Human Female:
  - Elf and drow females share one equipment race.
  - Half-elf and tiefling females.

  Human, elf, tiefling and half-elf women (Shadowheart) were seen wearing Derethee. An Underwear-slot
  item is different: its parent lists the tieflings, and the builder has to give them the fit by name
  (`docs/windows-workflow.md`, "Which races a parent lists"). Name only bodies seen in game. Say
  plainly when one is inferred, until someone looks.
- **Bodies with their own mesh.** A body with its own equipment race shows the parent's vanilla look
  until the outfit has a mesh fitted for it. Then that mesh replaces its entry in the race map.
  Subraces share one race: forest, deep and rock gnomes wear `GNO_F`; lightfoot and strongheart
  halflings wear `HFL_F`; dwarves wear `DWR_F`. A half-orc's race has a `DefaultParent`, so its own mesh needs
  a zero `ParentRace` entry, which the builder writes (`docs/windows-workflow.md`, "Race map"). Derethee's
  were seen in game on 1.1.0.6, 1.1.0.10, 1.1.0.15 and 1.1.0.23 (`docs/validation.md`). Still vanilla
  on Derethee: males, and dragonborn and githyanki females. Githyanki is planned next (2026-11-24). The
  summary names the exceptions: "every race except githyanki and dragonborn" (1.1.0.24).
- **Which bodies wear a HUM_FS mesh** (Body Type 3). Camp items' race maps name Human Strong
  Female directly, so a fitted `HUM_FS` replaces that entry.
  - Body Type 3 humans, elves, drow and half-elves name it directly (player templates
    `*_Player_Strong`).
  - Through `DefaultParent`: Tiefling Female Strong, Half-Orc Female (until she has her own mesh), and
    Karlach in two steps.
  - Dragonborn women don't get it: the camp maps give Dragonborn Female its own vanilla visual
    and a `ParentRace` of none.

  In game (Derethee 1.1.0.3), Karlach and a drow wore it well. The user called the drow "a dark elf BT2", this
  repo's name for the strong body at the time, so she was most likely Body Type 3 [mine]; that isn't confirmed
  (`projects/dorothy/publishing/modio-listing.md`, review question 1). A female half-orc reaches
  it through `DefaultParent` too, and it clips badly, because her body isn't Human Strong Female's: leave
  half-orcs out of the listing and tags unless she has her own mesh (Derethee's does, 1.1.0.23). Lae'zel
  (githyanki) keeps the vanilla camp clothes. Lookup tip: in `EquipmentRaces.lsx` a race's id
  attribute is `Guid`, not `UUID`, and
  player root templates carry the `EquipmentRace` they use.
- **Credit the design's creator** in four places: the summary, the description's opening
  paragraph, a Credits section with a link, and the Mod Manager text. Keep the credit in every
  update.
- **Credit other authors' mods from their own files.** When the pictures show another author's head or hair (the
  user's own character), take each mod's name, author and link from the installed mod: the profile's
  `ModuleShortDesc` gives the folder and the mod.io ID (`PublishHandle`), and the pak's own `meta.lsx` gives `Author`
  (`Divine.exe -g bg3 -a extract-package -s <pak> -d <dir> -x "*/meta.lsx"` extracts that file alone). A web search
  found one of Serelith's two mods. mod.io builds its lists by script, so a plain fetch can't read them; the built-in
  browser's search found the other. One line under Credits names both and says neither is needed
  (`projects/y2k/publishing/modio-listing.md`, "Credits" and review question 4). Leave it out when the pictures show
  no such mod: Sock Hop's Shadowheart (the user, 2026-11-27: "drop the credit line for this page").
- **Check which mods the picture's character uses before crediting.** It isn't always the same head mod: Hello Owlie's
  was Faces of Faerun (Aloija), read from the pak's `meta.lsx` at the user's word.
- **Read the summary and tooltips against the item as last built.** A jacket still said "padded" in both after the
  padding went; the summary is the Mod Manager text, so the fix needs a build before the Toolkit sync.
- **The Mod Manager description** is the manifest's `description` (`bundle.json` for a bundle).
  Make it the mod.io summary word for word, at most 250 characters. Count it when you write it. Y2K's had
  251, which showed only after the first sync, so the build and the sync were done twice. A bundle's build
  and sync warn about it since 2026-11-25 (`bundle_warnings` in `bg3outfits/bundle.py`). The short summary in the
  listing file is that same text: Harlequin's five-item summary was the bundle description word for word (240).
- **Ask players for other bodies.** Every description says that players who want another body type can comment in
  the page's Discussion area, with the body type and race they play, and that it will be considered if enough are
  interested (the user, 2026-11-25: "let's always put this in our mod outfit descriptions. It's too much work to
  support all body types out of the box"). A first release fits one body, and demand decides the next. Y2K's section
  is the wording (`docs/windows-workflow.md`, "Release on mod.io", step 1).
- **Companion mods.** A helpful optional mod is mentioned in the text, not listed as a mod.io
  dependency. Derethee points to the user's own Tutorial Chest: Camped Out for games already in
  progress. Repeat that mod's caveats: its chest clears what's left inside on every load. Every listing also points
  to the user's Camp Clothes Tailor (Nexus Mods 25968, needs Script Extender) or a transmog mod for wearing a piece
  in another slot (the user, 2026-11-29; the template's "Want a piece in another slot?" bullet).
- **Tags** claim only what was tested: races seen, and "Patch N Tested" only for the patch the
  release was tested on. The user's live pages carry Equipment **Other**, not Armor, and no "Patch 8 Tested"
  (read 2026-11-25): propose those.
- **Fill in the listing template,** `docs/modio-listing-template.md`. It has the Sock Hop page's format and voice
  (the user, 2026-11-27: "make a note to keep descriptions to this format and style"; "change the voice to the Sock
  Hop page"; "alternatively you can create a template"): a flavour heading and paragraph; "What's in the
  <container>", one bullet per item; where the items come; "Good to know"; "Want another body type?"; Credits;
  Requirements. Part 1 has the fields with Sock Hop's values and the rules for the voice.
- **Describe; don't list caveats.** Leave out minor flaws and fit limits accepted in game: a leg brushing through
  a skirt in a crouch, other clothes that may clip with the shoes, where one piece ends and the next begins. The
  user, 2026-11-27: "Just give a general description and don't call out flaws unless they are glaring issues (which
  we would have probably addressed before releasing)".
- **The listing file.** The template's Part 2 is the whole file: Settings, Module metadata, Short summary, Full
  description, Images, First release note, Release record and Review questions (Derethee's layout, less the Credit
  section for an outfit with no design credit).
  `python tools/build_listing_html.py <listing.md>` writes the description HTML, and `--check`
  reports a stale copy. Put open decisions under Review questions, then record the user's answer
  quoted and dated.
- **In-game tooltips name no colours.** Players dye the items, so a tooltip says "a potion vial", not "a red potion
  vial": materials and shapes only. The Mod Manager text and the listing may name the default colours (the user,
  2026-12-02: "external descriptors can says colors as they are the defaults. just in-game tooltip text should avoid
  it").

## 3. The Toolkit cycle

mod.io takes mods only from Larian's Toolkit. Once a mod has a Toolkit project:

1. **Adopt the Toolkit's identity once.** Copy the Toolkit's folder name and UUID into the
   manifest. After that, `outfit.py deploy` is no longer how the mod is installed: the Toolkit's
   Publish Local pak, which has the same file name, is what gets tested. Retire any older pak of
   the outfit and its profile entry. Dorothy.pak was still installed and enabled beside the new
   module.
2. **For each change:**
   - Raise the manifest's version above the workspace's; each Publish Local adds one to the
     build number. Then rebuild. Raise it before building new work: `outfit.py build` writes
     `dist/`'s pak under the manifest's version, so a build first leaves a pak named like the
     release but holding untested content.
   - Run `python outfit.py toolkit <slug>`, the dry run. Expect every LSF to show as "changed"
     after a rebuild, because Divine's bytes vary. Derethee has 17.
   - Run `--apply` once, with BG3 and `Glasses.exe` (the Toolkit) closed. A second run only
     makes another backup.
   - **Sync with every test build, in the same step as its deploy.** `outfit.py deploy` and the
     workspace drift apart otherwise: the deployed pak holds the new build, the workspace the last
     sync, and Publish Local packs the workspace and writes over the deployed pak of the same name.
     The user ran it after testing Aerobics 1.0.0.27, which had been deployed and never synced, and
     got the 2026-11-25 content back as 1.0.0.26 (`docs/validation.md`, "Aerobics Instructor Outfit
     in game, 1.0.0.26 and 1.0.0.27").
   - **After dropping an item, clear its files out of the workspace.** `--apply` copies new files and never removes
     any. After the Harlequin glove's test item was dropped, its 16 files stayed, listed as EXTRA, and Publish Local
     would have packed them. Run the dry run and move every EXTRA file out (into
     `projects/<slug>/toolkit-backup/<date>-<what>/`) until it reports 0.
3. **The user runs Publish Local. Then audit its pak:**
   - Extract it and our pak with Divine `extract-package`, using absolute paths. Extract to a
     short folder, or compare with `find` and `sha256sum`: Python's `rglob` and `is_file`
     silently skipped icon paths of 260 characters or more and reported a file "missing" that
     was there. `tools/audit_publish_local.py <slug>` does all of this and walks the `\\?\` long-path form
     (since 2026-12-11), so its list is complete; it matched the hand audit of Harlequin 1.0.0.59 file for file.
   - The only allowed differences: no top-level `.loca`, a re-saved `GUI/metadata.lsf`, and
     `meta.lsx`. `meta.lsx` gains the next build number, the pak's MD5, two `Script` entries and
     `PublishHandle`. Its `FileSize` is the previous pak's size, not this one's.
   - Read what's installed from the Mods-folder pak itself (its date and size, or its `meta.lsx`),
     not from the profile. The profile once read 1.1.0.4 while the pak was still 1.1.0.3's Publish
     Local: 1.1.0.4 had been synced but never published locally.
   - Check the logo is byte-identical to `art/modio`, and read the tooltip text.
4. **Raise the profile entry.** In `modsettings.lsx`, set the module's `ModuleShortDesc` to the
   pak's `Version64` and the meta's `MD5`, with BG3 and the Toolkit closed.
   - Back up the file first, to `projects/<slug>/dist/deployment-backups/<timestamp>/`.
   - Write a temporary file and replace the original with it.
   - Confirm every other entry is unchanged. The game rewrites the profile itself, so count the
     entries again each time.
   - Keep the file's own line endings, whatever they are: the game wrote it CRLF before one raise and
     LF before the next, and a check that demanded CRLF refused to write. Check that the raise changes
     only the one entry's three values and that the line count and endings are the same before and
     after (`docs/validation.md`, "Sock Hop Outfit: the thumbnail redone, Publish Local 1.0.0.38").
5. **Test in game** with the Toolkit's pak as the only pak of the module.
6. **Publish** only when the user explicitly asks. They usually press it themselves. Publish
   works like Publish Local: it adds one to the build number, writes the pak to the Mods folder,
   and writes the new `Version64` and the mod.io ID (`PublishHandle`) into the workspace's
   `meta.lsx`. The next sync keeps the handle and takes the version from the build. Then:
   - audit the uploaded pak the same way
   - back up that pak, since the next Publish Local replaces it
   - record the `PublishHandle`, read from the workspace's `meta.lsx`. Don't wait on mod.io's status
     call (`bg3_modio` status once hung for 30 minutes): take the release record from `meta.lsx` and
     the pak, and leave the live file and visibility as "not read" until the user checks the page
   - finish the page with the workflow's steps 8–11

`Version64` is `major << 55 | minor << 47 | revision << 31 | build`; 1.0.0.28 is
36028797018963996. In a built `meta.lsx` the mod's is under `ModuleInfo`: the first one in the file is
GustavX's and decodes to 4.8.x.

**Traps at the identity change and after** (Harlequin, 2026-12-01):
- `outfit.py deploy` retires a pak whose folder was renamed, not one whose UUID changed. After adopting the Toolkit's
  identity the old test pak and its profile entry were both still there, two copies of the outfit. Retire them by hand,
  game and Toolkit closed, with a backup under `dist/deployment-backups/`, and check every other entry is unchanged.
- `outfit.py deploy` fails with WinError 5 while the Toolkit (`Glasses.exe`) is open: it holds the installed pak.
- After a Publish Local the profile entry may already carry the new `Version64` and MD5 (the game or the Toolkit wrote
  them): read it before raising it.
- A member outfit's test build shows nothing new while the Outfit Pack is enabled after it: the pack carries the same
  templates and the later mod wins. Rebuild and install the pack too (`docs/windows-workflow.md`, "Publish through the Larian Toolkit": "The Outfit Pack carries each member outfit's item templates").
- Before adding to a mod that already has a Toolkit project, read the workspace's `Version64`: the pack's was one
  Publish Local behind what the notes expected (the Harlequin addition had been synced and never published locally).

## 4. Who does what

- The user generates art, runs the Toolkit (Publish Local and Publish) and finishes the mod.io
  page.
- You write the briefs and the listing, rebuild, sync, audit each pak, raise the profile entry,
  and record each step in `docs/validation.md`.
- Writes to the game's `Data` folder or the profile happen only with the game and the Toolkit
  closed.
- Commit only when asked.

Past the Toolkit, the mod.io page edits and the Nexus uploads have their own skill, `bg3-mod-publish`
(listing both accounts, the mod.io update-only API routes, Nexus uploads, the browser route for a new Nexus
draft, the per-release checklist, and the Patreon post each new mod gets once it is live).
