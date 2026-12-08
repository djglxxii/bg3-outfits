# Dragon Officer Outfit: mod.io listing

**Draft, 2026-12-02; Body Type 3 added 2026-12-03. Published 2026-12-04 as 1.0.0.23 (mod.io 6572306).** Filled in from `docs/modio-listing-template.md`. The public text was written with
the human-prose skill.

This file is the source of the copy. Run `python tools/build_listing_html.py
projects/dragon-officer/publishing/modio-listing.md` to write the full description as HTML for mod.io's
description field, in [`modio-description.html`](modio-description.html). Rerun it after any change
below; `--check` fails when the HTML is stale. The steps are in
[the workflow](../../../docs/windows-workflow.md#release-on-modio), and this listing's open
decisions are under "Review questions" at the end.

## Settings

- **Creator:** `djgLXXII`.
- **Name:** Dragon Officer Outfit
- **Platform:** Windows PC. Claim nothing else until it is tested.
- **Dependencies:** none. The description suggests the creator's own
  [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out)
  (mod.io ID `6413186`) for reaching the Tutorial Chest in games already in progress. It is optional, so it is not a
  mod.io dependency. Its warning that the camp copy is cleared on every load is repeated here.
- **Tags:**
  - Type: **Equipment**
  - Equipment: what the live pages use (**Other** on Derethee's and Aerobics', read 2026-11-25)
  - Character Customisation: **Body Type 1**, **Body Type 3** (from 1.0.0.18)
  - Races: **Human, Elf, Half-Elf, Drow, Tiefling**, each seen in game (review question 1)
  - Languages: **English**
  - "Patch N Tested" only for the patch the release was tested on.

## Module metadata

What the in-game Mod Manager shows, from `meta.lsx`. `bundle.json`'s `description` is the summary below, word for word.

| Field | Value |
| --- | --- |
| `Name` | Dragon Officer Outfit |
| `Author` | djgLXXII |
| `Description` | the short summary below, word for word |

## Short summary

An officer's uniform in crimson, leather and gold: a short tunic dress with shoulder guards, a studded belt and a potion vial, and laced knee boots. For Body Types 1 and 3 (humans, elves, half-elves, drow and tieflings). In the Tutorial Chest.

(243 characters; mod.io allows 250. From 1.0.0.18, with Body Type 3; "in a kit bag" was cut to fit, as on Mosh Pit.)

## Full description

### Dressed to command

A uniform for whoever gives the orders. The tunic is cut short in deep crimson with gold embroidery down the chest and a dragon across the back, and the leather over it does the rest: plated shoulder guards, a studded belt with a heavy gold buckle, and a hip strap with a potion vial close to hand. Laced knee boots finish it.

### What's in the kit bag

- **Dragon Officer Tunic** (camp clothes): a short crimson tunic dress with a stand collar and short sleeves banded in a gold key pattern. Gold embroidery runs down the chest, round the collar and into the corners of the hem, with a small dragon on the chest and a large one on the back. The front of the skirt is slit either side of a pointed centre panel. Over it sit brown leather shoulder guards edged in gold, a studded belt with an octagonal gold buckle, and a slanted hip strap with a red potion vial hanging from a gold ring. Look for the natural 20 pressed into the back of the belt.
- **Dragon Officer Boots** (camp shoes): knee-high brown leather boots with a low heel and a pointed toe, laced up the front through gold eyelets. The turned-down cuffs and the toe caps are tooled in gold.

Both come in the **Dragon Officer Kit Bag**, a brown leather satchel with a gold dragon clasp, waiting in the **Tutorial Chest**.

### Good to know

- **Both are camp clothes.** The tunic goes in the camp clothing slot and the boots in the camp shoes slot. Neither gives any Armour Class.
- **Made as a full costume.** The pieces are fitted to each other and meant to be worn together, not mixed with other mods' clothes. Underwear slot items are optional extras.
- **Want a piece in another slot?** My [Camp Clothes Tailor](https://www.nexusmods.com/baldursgate3/mods/25968) copies a piece's look onto a new item for another slot, so you can wear camp clothes in the armour slot, for example. Or use your favourite transmog mod. The Dragon Officer Outfit needs neither, but the Tailor needs BG3 Script Extender.
- **Dye them as you like.** Every piece takes the game's dyes: the cloth, the leather, the gold and the potion in the vial each have their own colour.
- **Fitted for Body Types 1 and 3** humans, elves, half-elves, drow and tieflings, Karlach included. Other races and body types wear the game's standard camp clothes and camp shoes instead.
- **Existing saves work.** The Dragon Officer Kit Bag turns up in the Tutorial Chest of a game already under way, too. For easy access to that chest once you've left the Nautiloid, try my [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out), which keeps a copy of it in your camp's Traveller's Chest. Take the kit bag out of it, because that chest clears whatever is left inside each time you load. It's optional: the Dragon Officer Outfit doesn't need it.
- **Removing the mod from a campaign in progress** is at your own risk, as the game warns.

### Want another body type?

Every body type needs its own fitting, and doing them all up front is too much work, so this outfit covers Body Types 1 and 3 for now. If you'd like another one supported, please post a comment in the **Discussion** area and say which body type and race you play. If enough people are interested, I'll consider adding it.

### Requirements

None. The Dragon Officer Outfit uses Larian's own mod system and nothing else: **no Script Extender and no other mods required.**

## Images

Each image has two copies, and changing one does not change the other:

- **Mod Manager card:** `Mods/<Folder>/mod_publish_logo.png`, packed into the pak, and the Toolkit's
  `Projects/<Folder>/thumbnail.png`. Both are `projects/dragon-officer/art/modio/<Mod>-items-1920x1080.png`, made from
  `projects/dragon-officer/thumbnail-brief.md` (`docs/modio-thumbnail-template.md`). Strip its metadata; check it at
  320 × 180.
- **mod.io page logo:** uploaded on the website and stored there. A new package does not change it. Upload the same
  image.
- **Gallery:** in-game shots without the game's button prompts, stripped of metadata.

## First release note

For the file's changelog on mod.io:

> First release. An officer's uniform as two items in a kit bag in the Tutorial Chest: the Dragon Officer Tunic and the Dragon Officer Boots. For Body Types 1 and 3.

If the first release goes out before 1.0.0.18 (Body Type 1 only), use the first note without "and 3" and this one for
the update:

> Adds Body Type 3. Humans, elves, half-elves, drow and tieflings of that build, Karlach included, now wear both items. Nothing changes for Body Type 1.

## Release record

| mod.io ID | Version uploaded | Date | Live file | Public |
| --- | --- | --- | --- | --- |
| 6572306 | 1.0.0.23 (Body Types 1 and 3; Publish Local was 1.0.0.22) | 2026-12-04 | 8567877, Windows approved | yes (public when first read, 2026-12-04); Patreon post https://www.patreon.com/posts/dragon-officer-177276654 |

Publish adds one to the build number, as Publish Local does. The mod.io ID will be the `PublishHandle` the Toolkit
writes into the workspace's `meta.lsx`.

## Review questions

1. **Races seen in game.** All five on Body Type 1. Body Type 3 (1.0.0.18), the user, 2026-12-03, after testing
   Karlach, a Body Type 3 human, a half-elf and an elf: "Looks good to me. I can't find anything incorrect." Drow
   on Body Type 3 were not named; they share the elves' body.
   Body Type 1: The user, 2026-12-02, on 1.0.0.5: "I have looked at this on humans, tieflings, and
   elves/drow and it looks good"; and later the same day: "yes I've seen it on half-elf".
2. **Dyes.** The user dyed the outfit in game on 1.0.0.8 (the screenshot of 2026-12-02 shows it in blue). The vial's
   own channel (Custom 1) is said to take dye from the build's maps; whether every dye recolours it was not asked.
3. **Existing saves.** Inferred from the shared treasure table, not seen for this outfit.
4. **The maker's badge.** Pressed into the back of the belt under the studs (the user, 2026-12-02: "I would put the
   studs on top of the badge. That's fine"). Its reading direction has not been confirmed in game.
5. **Credits.** None, so there is no Credits section. No CC0 scans went in, and the cover's character, Maddala
   Deadeye from the `TestTav` save, is all vanilla assets (the user, 2026-12-02: "Maddala's appearance is all Vanilla
   assets").
6. **Wording.** Mine: the opener and its heading ("Dressed to command", the cover's tagline), the two bullets, the dye
   bullet's second half and the release note. The summary names the default colours; the in-game tooltips name none
   (the user, 2026-12-02).

- **Live gallery, 2026-12-06** (read back from the API): 1. `dragonofficeroutfit-items-1920x.png`,
  2. `dragonofficeroutfit-maddaladead.png`, 3. `dragon-officer-bt1-turnaround.jpg` (Shadowheart at camp, Body Type 1),
  4. `dragon-officer-bt3-turnaround.jpg` (Echo Karlach on the same spot, Body Type 3). The two in-game turnarounds
  (front, side, back, side, gamma 0.85 lift; `publishing/ingame-2026-12-06/`) were added on the user's word; nothing
  removed. If none of them is quite the colour you're after, my [Roll a Dye](https://www.nexusmods.com/baldursgate3/mods/27293) lets you mix your own and watch it on the outfit as you go. It needs BG3 Script Extender; the Dragon Officer Outfit doesn't.
