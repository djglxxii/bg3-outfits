# Y2K Street Outfit: mod.io listing

**Published from the Toolkit by the user, 2026-11-25, as 1.0.0.23 (mod.io ID 6552733).** The model is Aerobics' listing
(`projects/aerobics/publishing/modio-listing.md`), in the same voice: a light flavour opener, then
plain facts, "Good to know" and "Requirements".

This file is the source of the copy. Run `python tools/build_listing_html.py
projects/y2k/publishing/modio-listing.md` to write the full description as HTML for mod.io's
description field, in [`modio-description.html`](modio-description.html). Rerun it after any change
below; `--check` fails when the HTML is stale. The steps are in
[the workflow](../../../docs/windows-workflow.md#release-on-modio), and this listing's open
decisions are under "Review questions" at the end.

## Settings

- **Creator:** `djgLXXII`, as for Derethee, Aerobics, Bagception and More Hirelings.
- **Name:** Y2K Street Outfit
- **Platform:** Windows PC. Claim nothing else until it is tested.
- **Dependencies:** none. The description suggests the creator's own
  [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out)
  (mod.io ID `6413186`) for reaching the Tutorial Chest in games already in progress, as the other
  two pages do. It is optional, so it is not a mod.io dependency. Its warning that the camp copy is
  cleared on every load is repeated here.
- **Tags** (from mod.io's BG3 tag list, as Aerobics'):
  - Type: **Equipment**
  - Equipment: **Armor** (proposed here; the live Derethee and Aerobics pages, read 2026-11-25, have **Other**
    instead, and Aerobics **For Fun** as a second type)
  - Character Customisation: **Body Type 1**, **Body Type 3** (from 1.0.0.28)
  - Races: **Human**, **Elf**, **Half-Elf**, **Drow**, **Tiefling**
    - Read from the 1.0.0.22 pak's race maps (2026-11-25): all three items give their own fit to
      Human, Elf/Drow, Half-Elf and Tiefling Female, and the parent's look to the other races.
    - All five looked at in game by the user (2026-11-25, review question 1).
  - Languages: **English**
  - Add the "Patch N Tested" tag only for the patch the release was tested on: Patch 8 (read off the
    installed game on 2026-11-25: GustavX 4.8, `bg3.exe` 4.1.1.7631656).

## Module metadata

What the in-game Mod Manager shows, from `meta.lsx`. `bundle.json`'s `description` is the summary
below, word for word, since 1.0.0.17.

| Field | Value |
| --- | --- |
| `Name` | Y2K Street Outfit |
| `Author` | djgLXXII |
| `Description` | the short summary below, word for word |

## Short summary

A Y2K street outfit: a fitted white cropped tee, baggy grey cargo jeans stacked over chunky sneakers, oval sunglasses and a gold waist chain. For Body Types 1 and 3 (humans, elves, half-elves, drow and tieflings). In a handbag in the Tutorial Chest.

(249 characters; mod.io allows 250. From 1.0.0.28, with Body Type 3; "and oval sunglasses with a gold waist chain" became "oval sunglasses and a gold waist chain" to fit.)

## Full description

### Dressed for the end of the world

In 1999 people half expected the world to end at midnight, and they met it in baggy cargo jeans and tiny sunglasses. Your party has an actual apocalypse on its hands, so it may as well dress for one: a cropped white tee, washed grey cargo jeans piled over chunky sneakers, narrow brown sunglasses and a thin gold chain round the waist.

### What's in the bag

- **Cropped Lettuce-Hem Tee** (camp clothes): a fitted white cotton crop top with a crew neck, short sleeves and a wavy lettuce hem.
- **Cargo Jeans and Sneakers** (camp shoes): baggy washed grey denim cargo jeans, with a flap pocket on each thigh, stacked over chunky white and taupe sneakers. The badge on the back of the waistband is a natural 20, naturally.
- **Sunglasses and Waist Chain** (Underwear slot): oval sunglasses with brown see-through lenses in a thin wire frame, and a thin gold rope chain.

All three come in the **Y2K Street Handbag**, a fuzzy pink-and-white handbag waiting in the **Tutorial Chest**.

### Good to know

- **The tee and jeans are camp clothes.** The tee goes in the camp clothing slot. The jeans and sneakers are one item, in the camp shoes slot. Neither gives any Armour Class.
- **Made as a full costume.** The pieces are fitted to each other and meant to be worn together, not mixed with other mods' clothes. Underwear slot items are optional extras.
- **The sunglasses and chain take the Underwear slot,** in place of underwear, so they show with camp clothes on. Worn without camp clothes, they're all your character has on.
- **One pair of sunglasses fits every face.** They're shaped to the middle of the game's range, so on some faces they sit a little closer or farther out.
- **Dye them as you like.** Every piece takes the game's dyes except the lenses, which stay brown. If none of them is quite the colour you're after, my [Roll a Dye](https://www.nexusmods.com/baldursgate3/mods/27293) lets you mix your own and watch it on the outfit as you go. It needs BG3 Script Extender; the Y2K Street Outfit doesn't.
- **Fitted for Body Types 1 and 3** humans, elves, half-elves, drow and tieflings. Other races and body types wear the game's standard camp clothes, camp shoes and underwear instead.
- **Karlach's shoulder plates poke through the tee a little.** A darker dye on the tee hides it best.
- **Existing saves work.** The Y2K Street Handbag turns up in the Tutorial Chest of a game already under way, too. For easy access to that chest once you've left the Nautiloid, try my [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out), which keeps a copy of it in your camp's Traveller's Chest. Take the handbag out of it, because that chest clears whatever is left inside each time you load. It's optional: the Y2K Street Outfit doesn't need it.
- **Removing the mod from a campaign in progress** is at your own risk, as the game warns.

### Want another body type?

Every body type needs its own fitting, and doing them all up front is too much work, so this outfit covers Body Types 1 and 3 for now. If you'd like another one supported, please post a comment in the **Discussion** area and say which body type and race you play. If enough people are interested, I'll consider adding it.

### Credits

The denim, leather, suede and rubber textures are built from CC0 scans by [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com).

The character in the pictures has a head from [Elven Head Pack](https://mod.io/g/baldursgate3/m/elven-head-pack) by ManuliParoni and hair from [Tav's Hair Salon](https://mod.io/g/baldursgate3/m/tavs-hair-salon) by Toarie. Neither is needed for the outfit.

### Requirements

None. The Y2K Street Outfit uses Larian's own mod system and nothing else: **no Script Extender and no other mods required.**

*Follow me on [Patreon](https://www.patreon.com/c/djgLXXII) (free) to hear about my new mod releases and updates. Tips are welcome on [Ko-fi](https://ko-fi.com/djglxxii).*

## Images

Each image has two copies, and changing one does not change the other (Bagception and More
Hirelings 2 found this):

- **Mod Manager card:** `Mods/<Folder>/mod_publish_logo.png`, packed into the pak, and the Toolkit's
  `Projects/<Folder>/thumbnail.png`. Both are
  `projects/y2k/art/modio/Y2KStreetOutfit-items-1920x1080.png` (the user's choice, 2026-11-25, from
  `projects/y2k/thumbnail-brief.md`). It reads at 320 × 180, and it carries no metadata.
- **mod.io page logo:** uploaded on the website and stored there. A new package does not change it.
  Upload the same image.
- **Gallery:** none yet. The user's four screenshots (`projects/y2k/reference/`) show the outfit from
  every side, but with the game's button prompts and menu swirls in them. New ones without the
  prompts, at camp, and one of the open handbag would serve better. Strip each one's metadata before
  uploading it.
- **Live gallery, 2026-12-06** (read back from the API): 1. `y2kstreetoutfit-items-1920x1080.png`,
  2. `y2k-ingame-turnaround.jpg`, the real in-game turnaround (Shadowheart at camp, front, side, back, side, gamma
  0.85 lift; `publishing/ingame-2026-12-06/y2k-turnaround.jpg`). It replaced the generated
  `y2k-street-360-tpose-1920x1080.png` on the user's word (POST /media, then DELETE /media).

## First release note

For the file's changelog on mod.io:

> First release. A Y2K street outfit as three items fitted for Body Type 1 humans, elves, half-elves, drow and tieflings: the Cropped Lettuce-Hem Tee, the Cargo Jeans and Sneakers, and the Sunglasses and Waist Chain, in the Y2K Street Handbag in the Tutorial Chest.

## Update note, Body Type 3

For the file's changelog on mod.io:

> Adds Body Type 3. Humans, elves, half-elves, drow and tieflings of that build now wear all three items. Nothing changes for Body Type 1.

## Release record

| mod.io ID | Version uploaded | Date | Live file | Public |
| --- | --- | --- | --- | --- |
| 6552733 | 1.0.0.23 | 2026-11-25 | yes (the user) | not read |

The mod.io ID is the `PublishHandle` the Toolkit writes into the workspace's `meta.lsx` when it
publishes. The row comes from that file and the Mods-folder pak the Toolkit wrote (`docs/validation.md`,
"Y2K Street Outfit on mod.io, 1.0.0.23"). "I have published it live" is the user's report (2026-11-25);
the page, its text and its tags weren't read from mod.io here. The next build must be above 1.0.0.23.

## Review questions

1. **Races seen in game.** Settled (the user, 2026-11-25): "I have looked at elf, half-elf, and drow. I
   need to check tiefling", then "tieflig and human check out find for Y2k". The tags name all five.
2. **Dyes.** Settled (the user, 2026-11-25): asked whether dyes were tried in game and told that the
   page says every piece takes them except the lenses, "yes what you stated about the dyes is correct".
3. **Existing saves.** The page says existing saves work, as the other two do, because Derethee's bag
   turned up in an existing save's Tutorial Chest from the same treasure table. That is inferred for
   this mod, not seen.
4. **Credit for the character.** Answered. The tattoo and jewellery are vanilla (the user, 2026-11-25:
   "the tattoo and jewerly is Vanilla assets"). The head and hair come from two mods, credited under
   Credits on every outfit's page (the user, 2026-11-27: "we should give credit to `elven-head-pack,
   tav's hair salon` mods which I use for the promotional images. Discretely credit these in the
   mod.io public descriptions somewhere"). Authors from each mod's `meta.lsx` and mod.io page.
5. **Wording.** The line about the mind flayer on the handbag is out (the user, 2026-11-25: "keep the
   joke silent"). The opener, the badge line, the note on the sunglasses' fit and the
   "made to be worn together" point are mine. Change anything you like.
6. **Other body types.** The section is the user's request (2026-11-25), and the rule for every outfit's
   page from now on. The wording is mine, and so is asking for the race as well: a dwarf or a gnome
   needs a fit of its own, whatever the body type.
7. **How the art was made.** Settled (Derethee's question 5): no listing text, note or changelog
   mentions it.
