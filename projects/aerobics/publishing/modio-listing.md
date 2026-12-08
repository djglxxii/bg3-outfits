# Aerobics Instructor Outfit: mod.io listing

**Approved by the user, 2026-11-23 ("your defaults are good"). Published from the Toolkit the same day as 1.0.0.23 (mod.io ID 6549683).
Updated 2026-11-29 for the Terry Headband and Terry Wristbands and published by the user the same day as 1.0.0.29
("Update 1.0.0.29" below).** The model is Derethee's listing
(`projects/dorothy/publishing/modio-listing.md`), in the same voice: a light flavour opener, then
plain facts, "Good to know" and "Requirements".

This file is the source of the copy. Run `python tools/build_listing_html.py
projects/aerobics/publishing/modio-listing.md` to write the full description as HTML for mod.io's
description field, in [`modio-description.html`](modio-description.html). Rerun it after any change
below; `--check` fails when the HTML is stale. The steps are in
[the workflow](../../../docs/windows-workflow.md#release-on-modio), and this listing's open
decisions are under "Review questions" at the end.

## Settings

- **Creator:** `djgLXXII`, as for Derethee, Bagception and More Hirelings.
- **Name:** Aerobics Instructor Outfit
- **Platform:** Windows PC. Claim nothing else until it is tested.
- **Dependencies:** none. The description suggests the creator's own
  [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out)
  (mod.io ID `6413186`) for reaching the Tutorial Chest in games already in progress, as Derethee's
  does. It is optional, so it is not a mod.io dependency. Its warning that the camp copy is cleared
  on every load is repeated here.
- **Tags** (from mod.io's BG3 tag list, as Derethee's):
  - Type: **Equipment**
  - Equipment: **Other**, as on the live page (read 2026-11-25, `docs/modio-listing-template.md`). This file
    said Armor until 2026-11-29.
  - Character Customisation: **Body Type 1**
  - Races: **Human**, **Elf**, **Half-Elf**, **Drow**, **Tiefling**
    - Body Type 1, 1.0.0.22: female humans, elves, half-elves and tieflings were checked in game
      (the user, 2026-11-23), all three items. Drow share the elves' equipment race (Elf/Drow
      Female, `ad21d837-…`), so they wear the same fit, as Derethee's tags have it.
    - The tieflings' bands needed the builder's `SAME_BODY` rule; they show from 1.0.0.21
      (`docs/validation.md`).
  - Languages: **English**
  - Add the "Patch N Tested" tag only for the patch the release was tested on.

## Module metadata

What the in-game Mod Manager shows, from `meta.lsx`. `bundle.json`'s `description` is the summary
below, word for word, since 1.0.0.18 (plan §23).

| Field | Value |
| --- | --- |
| `Name` | Aerobics Instructor Outfit |
| `Author` | djgLXXII |
| `Description` | the short summary below, word for word |

## Short summary

A 1980s aerobics instructor's outfit: a pale pink high-cut leotard with a white belt, white high-tops with pink leg warmers, and a terry headband and wristbands. For Body Type 1 (humans, elves, half-elves, drow, tieflings). In the Tutorial Chest.

(246 characters; mod.io allows 250.) It names the bodies in the game's own terms. Another body would
need a cut: "1980s aerobics outfit" for "1980s aerobics instructor's outfit" frees 13 characters.

## Full description

### Feel the burn

Every adventuring party needs someone to lead the morning warm-up. Now your character can do it in style, in a high-cut leotard, scrunched leg warmers, white high-tops and a matching terry headband and wristbands, straight out of a 1980s workout tape.

### What's in the bag

- **Aerobics Leotard** (camp clothes): a pale pink cotton-jersey leotard, cut high at the hips, with a deep V front, a scooped back and a glossy white belt. Look for the natural 20 pressed into the back of the belt.
- **High-Tops and Leg Warmers** (camp shoes): white leather high-top sneakers on chunky soles, with pale pink rib-knit leg warmers scrunched over them.
- **Headband and Wristbands** (Underwear slot): a pale pink terry headband and a wristband for each wrist.
- **Terry Headband** (Underwear slot): the set's headband on its own.
- **Terry Wristbands** (Underwear slot): the set's two wristbands on their own.

All five come in the **Aerobics Instructor Bag**, a gym bag waiting in the **Tutorial Chest**.

### Good to know

- **The leotard and high-tops are camp clothes.** They go in the camp clothing and camp shoes slots and give no Armour Class.
- **Made as a full costume.** The pieces are fitted to each other and meant to be worn together, not mixed with other mods' clothes. Underwear slot items are optional extras.
- **The headband and wristbands take the Underwear slot,** in place of underwear, so they show with camp clothes on. Wear the set for both, or the Terry Headband or Terry Wristbands for just one. Worn without camp clothes, they're all your character has on.
- **Want a piece in another slot?** My [Camp Clothes Tailor](https://www.nexusmods.com/baldursgate3/mods/25968) copies a piece's look onto a new item for another slot, so you can wear camp clothes in the armour slot, for example. Or use your favourite transmog mod. The Aerobics Instructor Outfit needs neither, but the Tailor needs BG3 Script Extender.
- **Dye them as you like.** Every piece takes the game's dyes, and one dye colours the whole outfit alike: all the pinks change together, and the belt matches the shoes. If none of them is quite the colour you're after, my [Roll a Dye](https://www.nexusmods.com/baldursgate3/mods/27293) lets you mix your own and watch it on the outfit as you go. It needs BG3 Script Extender; the Aerobics Instructor Outfit doesn't.
- **Fitted for Body Type 1** humans, elves, half-elves, drow and tieflings. Other races and body types wear the game's standard camp clothes and underwear instead.
- **Existing saves work.** The Aerobics Instructor Bag turns up in the Tutorial Chest of a game already under way, too. For easy access to that chest once you've left the Nautiloid, try my [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out), which keeps a copy of it in your camp's Traveller's Chest. Take the bag out of it, because that chest clears whatever is left inside each time you load. It's optional: the Aerobics Instructor Outfit doesn't need it.
- **Removing the mod from a campaign in progress** is at your own risk, as the game warns.

### Want another body type?

Every body type needs its own fitting, and doing them all up front is too much work, so this outfit starts with Body Type 1. If you'd like another one supported, please post a comment in the **Discussion** area and say which body type and race you play. If enough people are interested, I'll consider adding it.

### Credits

The fabric and leather textures are built from CC0 scans by [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com).

The character in the pictures has a head from [Elven Head Pack](https://mod.io/g/baldursgate3/m/elven-head-pack) by ManuliParoni and hair from [Tav's Hair Salon](https://mod.io/g/baldursgate3/m/tavs-hair-salon) by Toarie. Neither is needed for the outfit.

### Requirements

None. The Aerobics Instructor Outfit uses Larian's own mod system and nothing else: **no Script Extender and no other mods required.**

*Follow me on [Patreon](https://www.patreon.com/c/djgLXXII) (free) to hear about my new mod releases and updates. Tips are welcome on [Ko-fi](https://ko-fi.com/djglxxii).*

## Images

Each image has two copies, and changing one does not change the other (Bagception and More
Hirelings 2 found this):

- **Mod Manager card:** `Mods/<Folder>/mod_publish_logo.png`, packed into the pak, and the Toolkit's
  `Projects/<Folder>/thumbnail.png`. Both are
  `projects/aerobics/art/modio/AerobicsInstructorOutfit-items-1920x1080.png` (the user's, 2026-11-23,
  from `projects/aerobics/thumbnail-brief.md`). It reads at 320 × 180, and it carries no metadata.
- **mod.io page logo:** uploaded on the website and stored there. A new package does not change it.
  Upload the same image.
- **Gallery:** none yet. In-game screenshots would show what the thumbnail can't prove: the outfit
  at camp from the front and back, and the bag open in the inventory. Strip each one's metadata
  before uploading it.
- **Live gallery, 2026-12-06** (read back from the API): 1. `aerobicsinstructoroutfit-items-.png`,
  2. `aerobics-ingame-turnaround.jpg`, the real in-game turnaround (Shadowheart at camp, front, side, back, side, gamma
  0.85 lift; `publishing/ingame-2026-12-06/aerobics-turnaround.jpg`). It replaced the generated
  `aerobics-serelith-360-tpose-192.png` on the user's word (POST /media, then DELETE /media).

## First release note

For the file's changelog on mod.io:

> First release. A 1980s aerobics instructor's outfit as three items fitted for Body Type 1 humans, elves, half-elves, drow and tieflings: the Aerobics Leotard, the High-Tops and Leg Warmers, and the Headband and Wristbands, in the Aerobics Instructor Bag in the Tutorial Chest.

## Release record

| mod.io ID | Version uploaded | Date | Live file | Public |
| --- | --- | --- | --- | --- |
| 6549683 | 1.0.0.23 | 2026-11-23 | yes (the user) | yes (the user) |
| 6549683 | 1.0.0.29 | 2026-11-29 | not read | not read |

The mod.io ID is the `PublishHandle` the Toolkit writes into the workspace's `meta.lsx` when it
publishes. The 1.0.0.23 row comes from that file and the Mods-folder pak the Toolkit wrote
(`docs/validation.md`, "Aerobics Instructor Outfit on mod.io, 1.0.0.23"). The live file and the
visibility were set on mod.io afterwards by the user, who reported "The mod.io page is done"
(2026-11-23); they weren't read from mod.io here.

1.0.0.29 is the Toolkit's Publish of the 1.0.0.27 content, after Publish Local 1.0.0.28 (`docs/validation.md`,
"Aerobics Instructor Outfit on mod.io, 1.0.0.29"). The user: "I have published it live" (2026-11-29). The live file,
the page text and the changelog were set by the user and not read from mod.io here.

## Update 1.0.0.29

Published 2026-11-29 (the user: "I have published it live"). What went up together:

- **Since 1.0.0.24** (2026-11-25): the items and the bag have no rarity (no green frame, no "Uncommon" in the
  tooltip), the bag's icon has a dusty pink frame, and the tooltips say only what each item is (the user: no
  body types or slots; the page keeps both).
- **Since 1.0.0.26** (2026-11-29): two more items, the **Terry Headband** and the **Terry Wristbands**, the set's
  pieces on their own (`projects/aerobics/review/stage1-plan.md` §26). The thumbnail stays as it is (the user,
  2026-11-29: "I'm not going to bother updating the thumbnail to include those two extra items").
- **Since 1.0.0.27** (2026-11-29): the belt's back keeper is 60 mm wide and carries the maker's badge, finish A
  (plan §27); the Terry Headband and Terry Wristbands have their own icons. The leotard's bullet ends with the badge
  line, as the template asks for the item with the badge.
- **The description** has changed since the release: the "Want another body type?" section (2026-11-25, the
  user's rule for every outfit's page), the two new items in "What's in the bag" and the Underwear-slot bullet,
  the "Want a piece in another slot?" bullet (2026-11-29, the template's, pointing to Camp Clothes Tailor), the badge line
  (2026-11-29), and no
  hairstyle bullet (2026-11-29, the template's rule: no caveats for limits accepted in game). Paste the
  whole HTML from `modio-description.html`.
- **The summary** is unchanged: "a terry headband and wristbands" covers the new items, and it has 4 characters
  to spare.

Update note, for the file's changelog on mod.io:

> New: the Terry Headband and the Terry Wristbands, the set's headband and wristbands as items of their own, so you can wear one without the other. Both are in the Aerobics Instructor Bag. The plate at the back of the belt is wider now, with a natural 20 badge pressed into it. The items and the bag no longer show a rarity, the bag's icon has a pink frame, and the item tooltips are shorter.

## Review questions

1. **Races seen in game.** Settled (the user, 2026-11-23): "Ive examined human females, elves and
   half-elves and tieflings and they all look correct". The tags name those four and drow, which
   share the elves' equipment race.
2. **Existing saves.** Settled: the user kept the default. The page says existing saves work, because
   Derethee's bag turned up in an existing save's Tutorial Chest from the same treasure table. That is
   inferred for this mod, not seen.
3. **The Underwear-slot line.** Settled: kept as written.
4. **Credits.** No one else's design is reproduced, so the only credit is a courtesy line for the
   CC0 texture scans, which the licence doesn't require [mine]. The default pink copies the values
   of Faerun Colors' Heartwarder dye preset (`projects/aerobics/review/stage1-plan.md` §12). That is
   a colour, not an asset, so the page doesn't name it. Settled: kept as written.
5. **Wording.** Settled: the opener, the summary and the release note are kept as drafted.
6. **How the art was made.** Settled (Derethee's question 5): no listing text, note or changelog
   mentions it.
7. **Other body types.** The section is the user's request (2026-11-25: "yes, add the message to
   Derethee's and Aerobics' listings"). The wording is mine, as on Y2K's page.
8. **The new items in a save that already has the bag.** Open until the in-game check: whether a bag taken
   before the update holds the Terry Headband and Terry Wristbands, and whether one still in the chest does. If
   not, the update note should say so.
9. **The new items' names and the update note.** "Terry Headband" and "Terry Wristbands" are mine, offered on
   2026-11-29 and not changed. The update note is mine too.
