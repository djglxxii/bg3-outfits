# Harlequin Outfit: mod.io listing

**Draft, 2026-12-01; back to Body Type 1 only on 2026-12-11 (the Body Type 2 version was dropped; its listing is in git history at commit 66de530). Published to mod.io 2026-12-11 as 1.0.0.60, live since that day.** Filled in from `docs/modio-listing-template.md`. The public text was written with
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

A harlequin outfit in purple, black and gold: a split bodysuit with garters, gold heels over thigh-high stockings, a long glove and a choker. For Body Type 1 (humans, elves, half-elves, drow and tieflings). In a pouch in the Tutorial Chest.

(240 characters; mod.io allows 250.)

## Full description

### Half and half

Nothing on this outfit matches its other side. The bodysuit is black with gold pinstripes down one half and purple with white polka dots down the other, and the stockings swap the two colours over. Gold holds it together: piping on every edge, garters and a pair of patent heels. There's one glove, and it goes on the right arm. A choker with a diamond pendant is a separate item, so you can wear it with the glove or without.

### What's in the pouch

- **Harlequin Motley** (camp clothes): a high-cut satin bodysuit with a deep V neck and open sides. Her right half is black with gold pinstripes and her left half purple with white polka dots, with a pinstriped band slanting across the front. Gold piping runs round every edge, thin gold straps cross at the back, and garter straps hang from the hips to a gold ring on each thigh.
- **Harlequin Heels and Stockings** (camp shoes): gold patent ankle boots on a platform and a stiletto heel, with a buckled strap at the ankle. Under them are thigh-high stockings, purple on her right leg and black on her left, each topped with a wide gold band.
- **Harlequin Glove** (Underwear slot): one long fingerless glove in black satin for the right arm, from the middle of the upper arm to the knuckles, with a gold band at the top.
- **Harlequin Choker** (Underwear slot): a stiff, polished choker band with a small diamond pendant hanging from a ring at the front. Look for the natural 20 engraved on the pendant.
- **Harlequin Choker and Glove** (Underwear slot): the choker and the glove as one item. The Underwear slot holds a single item, so this is how you wear both.

All five come in the **Harlequin Pouch**, a drawstring pouch in purple and black diamonds tied with a gold cord, waiting in the **Tutorial Chest**.

### Good to know

- **Two camp items and three Underwear items.** The motley goes in the camp clothing slot and the heels and stockings in the camp shoes slot. The glove, the choker and the choker and glove all take the Underwear slot. None of the five gives any Armour Class.
- **Made as a full costume.** The pieces are fitted to each other and meant to be worn together, not mixed with other mods' clothes. Underwear slot items are optional extras.
- **The Underwear items replace underwear,** so they show with camp clothes on, and the slot holds one at a time. Pick the glove, the choker, or the choker and glove together. The glove suits the motley or anything else that leaves the right arm bare. Worn without camp clothes, whichever you pick is all your character wears.
- **Want a piece in another slot?** My [Camp Clothes Tailor](https://www.nexusmods.com/baldursgate3/mods/25968) copies a piece's look onto a new item for another slot, so you can wear camp clothes in the armour slot, for example. Or use your favourite transmog mod. The Harlequin Outfit needs neither, but the Tailor needs BG3 Script Extender.
- **Dye them as you like.** Every piece takes the game's dyes. If none of them is quite the colour you're after, my [Roll a Dye](https://www.nexusmods.com/baldursgate3/mods/27293) lets you mix your own and watch it on the outfit as you go. It needs BG3 Script Extender; the Harlequin Outfit doesn't.
- **Fitted for Body Type 1** humans, elves, half-elves, drow and tieflings. Other races and body types wear the game's standard camp clothes, camp shoes and underwear instead.
- **Existing saves work.** The Harlequin Pouch turns up in the Tutorial Chest of a game already under way, too. For easy access to that chest once you've left the Nautiloid, try my [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out), which keeps a copy of it in your camp's Traveller's Chest. Take the pouch out of it, because that chest clears whatever is left inside each time you load. It's optional: the Harlequin Outfit doesn't need it.
- **Removing the mod from a campaign in progress** is at your own risk, as the game warns.

### Want another body type?

Every body type needs its own fitting, and doing them all up front is too much work, so this outfit starts with Body Type 1. If you'd like another one supported, please post a comment in the **Discussion** area and say which body type and race you play. If enough people are interested, I'll consider adding it.

### Credits

The character in the pictures has a face from [Faces of Faerun](https://mod.io/g/baldursgate3/m/faces-of-faerun) by Aloija. It isn't needed for the outfit.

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
- **Gallery:** the cover, then the Body Type 1 turnaround
  `projects/harlequin/publishing/ingame-20261211/harlequin-bt1-turnaround.jpg` (2026-12-11, build 1.0.0.56, on the
  user's character Varanna Sunblossom, a half-elf hireling; she faces the sun at the Act 1 camp spot). The single views
  `harlequin-bt1-000.jpg` ... `-315.jpg` are beside it. A camp companion and a training dummy stand small by the boat
  in the 270 view's background. The 2026-12-10 set (`ingame-20261210/`: Echo Minthara, the arms-crossed sets and the
  dropped Body Type 2 shots) is superseded and not for the gallery.
- **Cover character:** Varanna Sunblossom, painted in one image-model pass from the 2026-12-11 in-game shots
  (`art/promo/thumbnail-hero-varanna.png`; prompt and spend in `projects/harlequin/reference/cover-20261211/`). The
  previous cover (TestTav) is kept in `projects/harlequin/retired/thumbnail-bt1-1210/`.

## First release note

For the file's changelog on mod.io:

> First release. A two-tone harlequin outfit as five items in a pouch in the Tutorial Chest: the Harlequin Motley, the Harlequin Heels and Stockings, and three Underwear items, the Harlequin Glove, the Harlequin Choker and the Harlequin Choker and Glove. For Body Type 1.

## Release record

| mod.io ID | Version uploaded | Date | Live file | Public |
| --- | --- | --- | --- | --- |
| 6586926 | 1.0.0.60 (file 8598415, Toolkit Publish) | 2026-12-11 | 8598415 (1.0.0.60) | yes, 2026-12-11 (set live by the user); Patreon post 177978420, Ko-fi post Harlequin-Outfit-V3N52C96G4 |

Publish adds one to the build number, as Publish Local does. The mod.io ID will be the `PublishHandle` the Toolkit
writes into the workspace's `meta.lsx`.

## Review questions

1. **Races seen in game.** All five: the user, 2026-12-01, on Publish Local 1.0.0.15: "I've checked all compatible
   races. they all look fine"; earlier a half-elf (the save's hireling Shadowheart, 1.0.0.4 to 1.0.0.9) and a tiefling
   with the glove ("gloves looks fine on tiefling. no prbolems").
2. **Dyes.** Not confirmed in game on these items. The line is the template's.
3. **Existing saves.** Inferred from the shared treasure table, not seen for this outfit.
4. **The maker's badge.** A d20 engraved on the choker's pendant (the Choker items; it left the Motley in 1.0.0.57) (the user, 2026-12-01: "a simple d20 on the pendant's
   front and that's it"); the pendant shows it in the user's 1.0.0.4 screenshot. The bullet says "natural 20" as the
   other listings do.
5. **The pouch.** The user picked the drawstring pouch (2026-12-01: "Go with the drawstring pouch"); the container is
   the Harlequin Pouch, in the dusty pink slot frame.
6. **Credits.** The cover and the turnaround show Varanna Sunblossom, the user's half-elf hireling (2026-12-11):
   face from Faces of Faerun (Aloija, mod.io ID 4134411), hair vanilla (the user, 2026-12-11), so only Faces of Faerun
   is credited. There is no texture line: no CC0 scans went in.
7. **Wording.** Mine: the opener and its heading ("Half and half"), the five bullets, the slot bullets and the
   release note. The names avoid "Harley", "Quinn" and "Joker" throughout (my rule, to keep clear of the character).
