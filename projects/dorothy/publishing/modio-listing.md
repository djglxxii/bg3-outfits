# Derethee Outfit: mod.io listing

**Draft, 2026-11-20, for the user's review.** The model is Bagception's listing
(`C:\src\Bagception\docs\publishing\modio-description.md`) and More Hirelings 2's
(`C:\src\MoreHirelings\docs\publishing\`). The voice is the same: a light flavour
opener, then plain facts, "Good to know" and "Requirements".

This file is the source of the copy. Run `python tools/build_listing_html.py
projects/dorothy/publishing/modio-listing.md` to write the full description as HTML
for mod.io's description field, in [`modio-description.html`](modio-description.html).
Rerun it after any change below; `--check` fails when the HTML is stale. The steps
are in [the workflow](../../../docs/windows-workflow.md#release-on-modio), and this
listing's open decisions are under "Review questions" at the end.

## Credit

Derethee and her outfit come from **The Wizard of Odd**'s YouTube shorts,
<https://www.youtube.com/@wizzardofodd>. The page credits them in three places: the
short summary, the description's first paragraph, and its own Credits section with
the link. The in-game Mod Manager text (`bundle.json` `description`) credits them too.
Keep all of them in every update.

## Settings

- **Creator:** `djgLXXII`, as for Bagception and More Hirelings.
- **Name:** Derethee Outfit
- **Platform:** Windows PC. Claim nothing else until it is tested.
- **Dependencies:** none. The description suggests the creator's own
  [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out)
  (mod.io ID `6413186`, `C:\src\TutorialChestCampedOut`) for reaching the Tutorial
  Chest in games already in progress. It is optional, so it is not a mod.io
  dependency (`C:\src\MoreHirelings\docs\publishing\mod-linking-etiquette.md`).
  Its warning that the camp copy is cleared on every load is repeated here.
- **Tags** (all from mod.io's BG3 tag list, read 2026-11-20):
  - Type: **Equipment**
  - Equipment: **Armor**
  - Character Customisation: **Body Type 1**
  - Races: **Human**, **Elf**, **Half-Elf**, **Drow**, **Tiefling**. Human, elf and
    tiefling women were checked in game on 1.0.0.26, and a half-elf woman (Shadowheart)
    on 1.0.0.28. Drow share the elves' equipment race.
  - Languages: **English**
  - Add the "Patch N Tested" tag only for the patch the release was tested on.

## Module metadata

What the in-game Mod Manager shows, from `meta.lsx`. More Hirelings 2 keeps its
`Description` identical to the mod.io summary. Today `bundle.json` says "fitted for
HUM_F", which players won't understand; since 1.0.0.27 it is the summary below.
The items' and the bag's tooltips name the same bodies.

| Field | Value |
| --- | --- |
| `Name` | Derethee Outfit |
| `Author` | djgLXXII |
| `Description` | the short summary below, word for word |

## Short summary

Derethee's camp outfit from The Wizard of Odd's YouTube shorts: a satin corset, studded denim vest and shorts, ribboned stockings and two pairs of boots. Fitted for Body Type 1 humans, elves, half-elves, drow and tieflings. In the Tutorial Chest.

(246 characters; mod.io allows 250.) It names the bodies plainly, in the game's own
terms, with no internal keys (the user, 2026-11-20). `bundle.json`'s `description`, the
Mod Manager text, is the same since 1.0.0.27.

## Full description

### Straight out of the shorts

This outfit belongs to **Derethee**, the wide-eyed heroine of **The Wizard of Odd**'s YouTube shorts ([youtube.com/@wizzardofodd](https://www.youtube.com/@wizzardofodd)). She has a talent for strolling down golden roads in her best boots, and an even greater talent for not noticing the witch right behind her.

Now your character can wear the outfit too: the satin corset, the studded denim, the ribbon bows and the red boots, recreated for Baldur's Gate 3 as faithfully as the game allows. The witch is not included. Probably.

### What's in the bag

- **Derethee Corset Ensemble** (camp clothes): a white satin sweetheart corset embroidered with small blue flowers, a cropped, studded denim vest with satin bows on the shoulders whose tails swing as you move, high-waisted button-fly denim shorts with a brown belt and a lace frill, and white thigh-high stockings on garter straps, tied with pale-blue ribbon bows.
- **Derethee Lace-Up Boots** (camp shoes): dark brown leather lace-up ankle boots on a chunky lugged sole, with brass eyelets.
- **Derethee's Red Boots** (camp shoes): glossy cherry-red patent pull-on boots, mid-calf, with a block heel.

All three come in the **Derethee Bag**, a wicker picnic basket waiting in the **Tutorial Chest**.

### Good to know

- **They're camp clothes.** They go in the camp clothing and camp shoes slots and give no Armour Class.
- **Dye them as you like.** Every piece takes the game's dyes.
- **Fitted for Body Type 1** humans, elves, half-elves, drow and tieflings. Other body types wear the game's standard camp clothes instead.
- **Existing saves work.** The Derethee Bag turns up in the Tutorial Chest of a game already under way, too. For easy access to that chest once you've left the Nautiloid, try my [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out), which keeps a copy of it in your camp's Traveller's Chest. Take the bag out of it, because that chest clears whatever is left inside each time you load. It's optional: the Derethee Outfit doesn't need it.
- **Removing the mod from a campaign in progress** is at your own risk, as the game warns.

### Credits

Derethee and her outfit were created by **The Wizard of Odd**: watch the shorts at [youtube.com/@wizzardofodd](https://www.youtube.com/@wizzardofodd). This mod recreates the outfit for Baldur's Gate 3 from those shorts, and all credit for the design goes to them.

### Requirements

None. The Derethee Outfit uses Larian's own mod system and nothing else: **no Script Extender and no other mods required.**

## Images

Each image has two copies, and changing one does not change the other (Bagception and
More Hirelings 2 found this):

- **Mod Manager card:** `Mods/<Folder>/mod_publish_logo.png`, packed into the pak, and
  the Toolkit's `Projects/<Folder>/thumbnail.png`. Both are
  `projects/dorothy/art/modio/Derethee-items-explained-1920x1080.png` (the user's;
  Derethee dressed beside the three items, named), the user's choice on 2026-11-20,
  synced since 1.0.0.29. It reads at 320 × 180
  (`projects/dorothy/review/thumbnail-items-explained-320x180.png`). The zoomed road
  scene it replaced (1.0.0.25–1.0.0.28) is in Git history (a141797) and in
  `art/promo/`.
- **mod.io page logo:** uploaded on the website and stored there. A new package does
  not change it. Upload the same image.
- **Gallery:** `projects/dorothy/art/promo/Derethee-thumbnail-zoomed-1920x1080.png`,
  the road scene with the witch. In-game screenshots would add what the painted
  images can't prove: Derethee at camp from the front and back, the bag open in the
  inventory, and the bow tails moving.
- Neither image carries text metadata since 2026-11-20 (review question 7). Check any
  new gallery image the same way before uploading it.

## First release note

For the file's changelog on mod.io:

> First release. Derethee's outfit from The Wizard of Odd's YouTube shorts, as three camp items fitted for Body Type 1 humans, elves, half-elves, drow and tieflings: the Derethee Corset Ensemble, the Derethee Lace-Up Boots and Derethee's Red Boots, in the Derethee Bag in the Tutorial Chest.

## Release record

| mod.io ID | Version uploaded | Date | Live file | Public |
| --- | --- | --- | --- | --- |
| not yet | | | | |

The mod.io ID is the `PublishHandle` the Toolkit writes into the workspace's `meta.lsx`
when it publishes.

## Review questions

1. **Other bodies.** *Answered 2026-11-20:* "Yes elves, humans, and tiefling (female)
   shows correct. Non compatible body types appear to default to standard camp
   clothes". Then, on 1.0.0.28: "Shadowheart wore it fine and she is a high half-elf".
   Drow share the elves' equipment race. The page and the tags name all five.
2. **Dyes.** *Answered 2026-11-20:* "Dyes work correctly". The page says every piece
   takes dyes.
3. **Existing saves.** *Answered 2026-11-20:* "existing saves had the bag in the
   tutorial chest". The page says existing saves work.
4. **Mod Manager description.** *Answered 2026-11-20:* "Summary should plainly state
   which bodies it's fitted for, but don't use internal keys." The summary names Body
   Type 1 humans, elves, half-elves, drow and tieflings, and it is `bundle.json`'s
   description from 1.0.0.27. The four tooltips, which said "fitted for HUM_F", name
   the same bodies.
5. **How the art was made.** *Answered 2026-11-20:* the page doesn't say. The user
   objects to advertising it, so no listing text, note or changelog mentions it.
6. **Wording.** The flavour opener and the summary are mine. Change anything you like.
7. **Image metadata.** *Answered 2026-11-20:* stripped. The cover, the items image and
   the bag icon's source lost their PNG text chunks; pixels and colour profiles are
   unchanged. The originals are in `projects/dorothy/dist/art-backups/20261120-143336/`.
