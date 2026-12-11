# Harlequin Outfit: mod.io listing

**Draft, 2026-12-01; back to Body Type 1 only on 2026-12-11 (the Body Type 2 version was dropped; its listing is in git history at commit 66de530). Not published.** Filled in from `docs/modio-listing-template.md`. The public text was written with
the human-prose skill.

This file is the source of the copy. Run `python tools/build_listing_html.py
projects/harlequin/publishing/modio-listing.md` to write the full description as HTML for mod.io's
description field, in [`modio-description.html`](modio-description.html). Rerun it after any change
below; `--check` fails when the HTML is stale. The steps are in
[the workflow](../../../docs/windows-workflow.md#release-on-modio), and this listing's open
decisions are under "Review questions" at the end.

## Settings

- **Creator:** `djgLXXII`.
- **Name:** Harlequin Outfit
- **Platform:** Windows PC. Claim nothing else until it is tested.
- **Dependencies:** none. The description suggests the creator's own
  [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out)
  (mod.io ID `6413186`) for reaching the Tutorial Chest in games already in progress. It is optional, so it is not a
  mod.io dependency. Its warning that the camp copy is cleared on every load is repeated here.
- **Tags:**
  - The same set on every outfit (the user, 2026-12-04): Type **Equipment** and **For Fun**, Equipment **Other**,
    the body types and races below, Language **English**. Nothing else.
  - Type: **Equipment**, **For Fun**
  - Equipment: **Other**
  - Character Customisation: **Body Type 1**
  - Races: **Human, Elf, Half-Elf, Drow, Tiefling**, each seen in game (review question 1)
  - Languages: **English**
  - "Patch N Tested" only for the patch the release was tested on.

## Module metadata

What the in-game Mod Manager shows, from `meta.lsx`. `bundle.json`'s `description` is the summary below, word for word.

| Field | Value |
| --- | --- |
| `Name` | Harlequin Outfit |
| `Author` | djgLXXII |
| `Description` | the short summary below, word for word |

## Short summary

A harlequin outfit in purple, black and gold: a split bodysuit with garters and a choker, gold heels over thigh-high stockings, and one long glove. For Body Type 1 (humans, elves, half-elves, drow and tieflings). In a pouch in the Tutorial Chest.

(246 characters; mod.io allows 250.)

## Full description

### Half and half

Nothing on this outfit matches its other side. The bodysuit is black with gold pinstripes down one half and purple with white polka dots down the other, and the stockings swap the two colours over. Gold holds it together: piping on every edge, garters, a choker and a pair of patent heels. There's one glove, and it goes on the right arm.

### What's in the pouch

- **Harlequin Motley** (camp clothes): a high-cut satin bodysuit with a deep V neck and open sides. Her right half is black with gold pinstripes and her left half purple with white polka dots, with a pinstriped band slanting across the front. Gold piping runs round every edge, thin gold straps cross at the back, and garter straps hang from the hips to a gold ring on each thigh. It comes with a gold choker; look for the natural 20 on its pendant.
- **Harlequin Heels and Stockings** (camp shoes): gold patent ankle boots on a platform and a stiletto heel, with a buckled strap at the ankle. Under them are thigh-high stockings, purple on her right leg and black on her left, each topped with a wide gold band.
- **Harlequin Glove** (Underwear slot): one long fingerless glove in black satin for the right arm, from the middle of the upper arm to the knuckles, with a gold band at the top.

All three come in the **Harlequin Pouch**, a drawstring pouch in purple and black diamonds tied with a gold cord, waiting in the **Tutorial Chest**.

### Good to know

- **Two camp items and a glove.** The motley goes in the camp clothing slot and the heels and stockings in the camp shoes slot. None of the three gives any Armour Class.
- **Made as a full costume.** The pieces are fitted to each other and meant to be worn together, not mixed with other mods' clothes. Underwear slot items are optional extras.
- **The glove takes the Underwear slot,** in place of underwear, so it shows with camp clothes on. Wear it with the motley, or with anything else that leaves the right arm bare. Worn without camp clothes, it's all your character has on.
- **Want a piece in another slot?** My [Camp Clothes Tailor](https://www.nexusmods.com/baldursgate3/mods/25968) copies a piece's look onto a new item for another slot, so you can wear camp clothes in the armour slot, for example. Or use your favourite transmog mod. The Harlequin Outfit needs neither, but the Tailor needs BG3 Script Extender.
- **Dye them as you like.** Every piece takes the game's dyes. If none of them is quite the colour you're after, my [Roll a Dye](https://www.nexusmods.com/baldursgate3/mods/27293) lets you mix your own and watch it on the outfit as you go. It needs BG3 Script Extender; the Harlequin Outfit doesn't.
- **Fitted for Body Type 1** humans, elves, half-elves, drow and tieflings. Other races and body types wear the game's standard camp clothes, camp shoes and underwear instead.
- **Existing saves work.** The Harlequin Pouch turns up in the Tutorial Chest of a game already under way, too. For easy access to that chest once you've left the Nautiloid, try my [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out), which keeps a copy of it in your camp's Traveller's Chest. Take the pouch out of it, because that chest clears whatever is left inside each time you load. It's optional: the Harlequin Outfit doesn't need it.
- **Removing the mod from a campaign in progress** is at your own risk, as the game warns.

### Want another body type?

Every body type needs its own fitting, and doing them all up front is too much work, so this outfit starts with Body Type 1. If you'd like another one supported, please post a comment in the **Discussion** area and say which body type and race you play. If enough people are interested, I'll consider adding it.

### Credits

The character in the pictures has a head from [Elven Head Pack](https://mod.io/g/baldursgate3/m/elven-head-pack) by ManuliParoni and hair from [Tav's Hair Salon](https://mod.io/g/baldursgate3/m/tavs-hair-salon) by Toarie. Neither is needed for the outfit.

### Requirements

None. The Harlequin Outfit uses Larian's own mod system and nothing else: **no Script Extender and no other mods required.**

*Follow me on [Patreon](https://www.patreon.com/c/djgLXXII) (free) to hear about my new mod releases and updates. Tips are welcome on [Ko-fi](https://ko-fi.com/djglxxii).*

## Images

Each image has two copies, and changing one does not change the other:

- **Mod Manager card:** `Mods/<Folder>/mod_publish_logo.png`, packed into the pak, and the Toolkit's
  `Projects/<Folder>/thumbnail.png`. Both are `projects/harlequin/art/modio/<Mod>-items-1920x1080.png`, made from
  `projects/harlequin/thumbnail-brief.md` (`docs/modio-thumbnail-template.md`). Strip its metadata; check it at
  320 × 180.
- **mod.io page logo:** uploaded on the website and stored there. A new package does not change it. Upload the same
  image.
- **Gallery:** the cover, then the plain Body Type 1 turnaround
  `projects/harlequin/publishing/ingame-20261210/harlequin-bt1-turnaround.jpg` (Echo Minthara, the game's own head and
  hair). The `arms-crossed/` sets in that folder are not gallery pictures (the user, 2026-12-10: "the arms-crossed was
  just for the thumbnail pose"), and the `harlequin-bt2-*` shots belong to the dropped Body Type 2 version.

## First release note

For the file's changelog on mod.io:

> First release. A two-tone harlequin outfit as three items in a pouch in the Tutorial Chest: the Harlequin Motley, the Harlequin Heels and Stockings and the Harlequin Glove. For Body Type 1.

## Release record

| mod.io ID | Version uploaded | Date | Live file | Public |
| --- | --- | --- | --- | --- |
| not yet | — | — | — | — |

Publish adds one to the build number, as Publish Local does. The mod.io ID will be the `PublishHandle` the Toolkit
writes into the workspace's `meta.lsx`.

## Review questions

1. **Races seen in game.** All five: the user, 2026-12-01, on Publish Local 1.0.0.15: "I've checked all compatible
   races. they all look fine"; earlier a half-elf (the save's hireling Shadowheart, 1.0.0.4 to 1.0.0.9) and a tiefling
   with the glove ("gloves looks fine on tiefling. no prbolems").
2. **Dyes.** Not confirmed in game on these items. The line is the template's.
3. **Existing saves.** Inferred from the shared treasure table, not seen for this outfit.
4. **The maker's badge.** A d20 engraved on the choker's pendant (the user, 2026-12-01: "a simple d20 on the pendant's
   front and that's it"); the pendant shows it in the user's 1.0.0.4 screenshot. The bullet says "natural 20" as the
   other listings do.
5. **The pouch.** The user picked the drawstring pouch (2026-12-01: "Go with the drawstring pouch"); the container is
   the Harlequin Pouch, in the dusty pink slot frame.
6. **Credits.** Elven Head Pack (ManuliParoni) and Tav's Hair Salon (Toarie), at the user's word (2026-12-01: "for
   credits we are using the Elven Heads mod and tav's hair salon"); the line is the one on the earlier pages, word for
   word. The cover shows TestTav, the user's tiefling from the `TestTav` save, painted from her saved portrait. There is
   no texture line: no CC0 scans went in.
7. **Wording.** Mine: the opener and its heading ("Half and half"), the three bullets, the slot bullets and the
   release note. The names avoid "Harley", "Quinn" and "Joker" throughout (my rule, to keep clear of the character).
