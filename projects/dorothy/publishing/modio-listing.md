# Derethee Outfit: mod.io listing

**Published as 1.0.0.31 on 2026-11-20. The 1.1 update (Body Type 3, female gnomes, halflings,
dwarves and half-orcs) is a draft for the user's review; it waits for githyanki (the user,
2026-11-23).** The model is Bagception's listing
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
- **Tags** (all from mod.io's BG3 tag list, read 2026-11-20; **Gnome** and **Halfling**
  read there 2026-11-22, **Dwarf** 2026-11-23, **Half-Orc** on the race filter 2026-11-24):
  - Type: **Equipment**
  - Equipment: **Armor**
  - Character Customisation: **Body Type 1**, **Body Type 3** (from 1.1)
  - Races: **Human**, **Elf**, **Half-Elf**, **Drow**, **Tiefling**, **Gnome**, **Halfling**,
    **Dwarf**, **Half-Orc** (the last four from 1.1).
    - Female half-orcs, 1.1.0.23: a new female half-orc was checked in game (2026-11-24) after
      two fixes (the race map, 1.1.0.20; the neckline over her painted areola, 1.1.0.22).
      `Half-Orc Female` is one equipment race. She wears the clothes' own fit and the Body Type 3
      boots. Male half-orcs wear the game's standard camp clothes.
    - Female dwarves, 1.1.0.15: a female dwarf was checked in game (2026-11-23), with every
      other fitted race re-checked on the same build. `EquipmentRaces.lsx` has one Dwarf Female
      race and no duergar one [measured], so gold, shield and duergar dwarves wear the same fit
      (inferred until each is seen). Male dwarves wear the game's standard camp clothes.
    - Female halflings, 1.1.0.10: a new female halfling was checked in game (2026-11-22).
      Lightfoot and strongheart halflings share one equipment race, Halfling Female
      [measured: EquipmentRaces.lsx], so both wear the same fit. Male halflings wear the
      game's standard camp clothes.
    - Female gnomes, 1.1.0.6: a new gnome character was checked in game (2026-11-22).
      Forest, deep and rock gnomes share one equipment race, Gnome Female [measured:
      EquipmentRaces.lsx], so every subrace wears the same fit. Male gnomes wear the
      game's standard camp clothes.
    - Body Type 1: female humans, elves and tieflings were checked in game on 1.0.0.26, and a
      female half-elf (Shadowheart) on 1.0.0.28. Drow share the elves' equipment race.
    - Body Type 3, 1.1.0.3: a drow and Karlach (a tiefling) were checked in game. Human,
      elf and half-elf player templates name the same Human Strong Female body directly,
      as the drow's does, so they are inferred until seen (review question 8).
  - Languages: **English**
  - Add the "Patch N Tested" tag only for the patch the release was tested on.

## Module metadata

What the in-game Mod Manager shows, from `meta.lsx`. More Hirelings 2 keeps its
`Description` identical to the mod.io summary. `bundle.json`'s `description` has been
the summary below since 1.0.0.27, names Body Type 3 from 1.1.0.4, female gnomes from
1.1.0.7, female halflings from 1.1.0.11 and female dwarves from 1.1.0.16. From 1.1.0.24 it
names the races it doesn't fit instead. The items' and the bag's tooltips list every fitted
body up to 1.1.0.24, and none from 1.1.0.25 (2026-11-25).

| Field | Value |
| --- | --- |
| `Name` | Derethee Outfit |
| `Author` | djgLXXII |
| `Description` | the short summary below, word for word |

## Short summary

Derethee's camp outfit from The Wizard of Odd's YouTube shorts: satin corset, studded denim, stockings and two pairs of boots. For female characters of every race except githyanki and dragonborn, Body Types 1 and 3. In the Tutorial Chest.

(238 characters; mod.io allows 250.) It names the bodies plainly, in the game's own
terms, with no internal keys (the user, 2026-11-20). `bundle.json`'s `description`, the
Mod Manager text, is the same. The 1.0.0.31 summary on mod.io said "Fitted for Body
Type 1 humans, …"; paste this one with the 1.1 update.

To make room for female gnomes, 1.1.0.7 shortened "studded denim vest and shorts" to
"studded denim" and put the races in brackets [mine]. "Female", not "women", is the
user's word (2026-11-22). For halflings, 1.1.0.11 dropped "a" and "ribboned" (review
question 11) [mine]. For dwarves, 1.1.0.16 dropped "studded" (review question 12) [mine].

From 1.1.0.24 it names the exceptions instead (review question 13) [mine]. Listing half-orcs
took it to 259 characters, and the summary must still fit githyanki (the user, 2026-11-24).
Every female race but githyanki and dragonborn is fitted now, so naming those two is
shorter, and "YouTube" and "studded" come back. After the githyanki fit it ends "of every
race except dragonborn, Body Types 1 and 3" (224 characters).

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
- **Made as a full costume.** The pieces are fitted to each other and meant to be worn together, not mixed with other mods' clothes. Underwear slot items are optional extras.
- **Dye them as you like.** Every piece takes the game's dyes. If none of them is quite the colour you're after, my [Roll a Dye](https://www.nexusmods.com/baldursgate3/mods/27293) lets you mix your own and watch it on the outfit as you go. It needs BG3 Script Extender; the Derethee Outfit doesn't.
- **Fitted for Body Types 1 and 3** humans, elves, half-elves, drow and tieflings, **and for female gnomes, halflings, dwarves and half-orcs**: forest, deep and rock gnomes, lightfoot and strongheart halflings, and gold, shield and duergar dwarves alike. Other races and body types wear the game's standard camp clothes instead.
- **Existing saves work.** The Derethee Bag turns up in the Tutorial Chest of a game already under way, too. For easy access to that chest once you've left the Nautiloid, try my [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out), which keeps a copy of it in your camp's Traveller's Chest. Take the bag out of it, because that chest clears whatever is left inside each time you load. It's optional: the Derethee Outfit doesn't need it.
- **Removing the mod from a campaign in progress** is at your own risk, as the game warns.

### Want another body type?

Every body type needs its own fitting, and doing them all up front is too much work, so this outfit fits the ones listed above. If you'd like another one supported, please post a comment in the **Discussion** area and say which body type and race you play. If enough people are interested, I'll consider adding it.

### Credits

Derethee and her outfit were created by **The Wizard of Odd**: watch the shorts at [youtube.com/@wizzardofodd](https://www.youtube.com/@wizzardofodd). This mod recreates the outfit for Baldur's Gate 3 from those shorts, and all credit for the design goes to them.

The character in the pictures has a head from [Elven Head Pack](https://mod.io/g/baldursgate3/m/elven-head-pack) by ManuliParoni and hair from [Tav's Hair Salon](https://mod.io/g/baldursgate3/m/tavs-hair-salon) by Toarie. Neither is needed for the outfit.

### Requirements

None. The Derethee Outfit uses Larian's own mod system and nothing else: **no Script Extender and no other mods required.**

*Follow me on [Patreon](https://www.patreon.com/c/djgLXXII) (free) to hear about my new mod releases and updates. Tips are welcome on [Ko-fi](https://ko-fi.com/djglxxii).*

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
- **Live gallery, 2026-12-06** (read back from the API): 1. `derethee-items-explained-1920x1.png`,
  2. `derethee-ingame-turnaround.jpg`, the real in-game turnaround (Shadowheart at camp, front, side, back, side;
  `publishing/ingame-test-2026-12-06/gallery/derethee-turnaround.jpg`). It replaced the generated
  `derethee-360-tpose-1920x1080.png` on the user's word (POST /media, then DELETE /media).
  Same day, on the user's word, swapped for `derethee-ingame-lighter.jpg`: the same turnaround with a gamma 0.85
  midtone lift (`tools/ingame_photo/crop.py`), because the camp shots read dark.
- Neither image carries text metadata since 2026-11-20 (review question 7). Check any
  new gallery image the same way before uploading it.

## First release note

For the file's changelog on mod.io:

> First release. Derethee's outfit from The Wizard of Odd's YouTube shorts, as three camp items fitted for Body Type 1 humans, elves, half-elves, drow and tieflings: the Derethee Corset Ensemble, the Derethee Lace-Up Boots and Derethee's Red Boots, in the Derethee Bag in the Tutorial Chest.

## Update note, 1.1

For the 1.1 file's changelog:

> Body Type 3, gnomes, halflings, dwarves and half-orcs. The Derethee Corset Ensemble and both pairs of boots now fit Body Type 3 humans, elves, half-elves, drow and tieflings, and female gnomes, halflings, dwarves and half-orcs, with the same textures and dyes. Body Type 1 is unchanged.

## Release record

| mod.io ID | Version uploaded | Date | Live file | Public |
| --- | --- | --- | --- | --- |
| 6541643 | 1.0.0.31 | 2026-11-20 | not read | not read |

The 1.0.0.31 row comes from the Toolkit's `meta.lsx` and the Mods-folder pak it wrote
(`docs/validation.md`, "Derethee on mod.io, 1.0.0.31"). The live file and visibility
weren't read: the mod.io status call timed out on 2026-11-20.

The mod.io ID is the `PublishHandle` the Toolkit writes into the workspace's `meta.lsx`
when it publishes.

From the 1.1.0.25 build the items and the bag have no rarity and the bag has a dusty pink frame (2026-11-25): no green frame, no
"Uncommon" in the tooltip. Add it to that update's note. Its tooltips say only what each item is (the user,
2026-11-25: no body types or slots); the page keeps both.

The description's "Want another body type?" section is new (2026-11-25, the user's rule for every outfit's page). It isn't on
the live page yet: it goes up with the 1.1 update. It names no bodies, so the githyanki fit needs no change there.

## Review questions

1. **Other bodies.** *Answered 2026-11-20:* "Yes elves, humans, and tiefling (female)
   shows correct. Non compatible body types appear to default to standard camp
   clothes". Then, on 1.0.0.28: "Shadowheart wore it fine and she is a high half-elf".
   Drow share the elves' equipment race. The page and the tags name all five.
   *Body Type 3, 1.1.0.3:* "a dark elf BT2 looks fine", "Karlach looks fine", Lae'zel
   "nothing shows but standard camp clothes", and "A female half-orc shows some severe
   clipping, but not concerned with that". The page names Body Type 3 for the same five
   races and warns about half-orcs; the tags add Body Type 3 and no Half-Orc.
   *Still open:* whether "a dark elf BT2" (1.1.0.3) was the strong feminine body or button 2, the
   masculine one.
   *Female gnomes, 1.1.0.6 (2026-11-22):* on a new gnome character, "I can't find anything
   wrong with what you've created." The page names female gnomes and the tags add Gnome.
   *Female halflings, 1.1.0.10 (2026-11-22):* on a new female halfling, "It all looks
   great." The page names female halflings and the tags add Halfling.
   *Female dwarves, 1.1.0.15 (2026-11-23):* "Dwarf looks great and I checked all other races
   to make sure nothing was broken and they are fine." The page names female dwarves and the
   tags add Dwarf.
   *Female half-orcs, 1.1.0.21 and 1.1.0.23 (2026-11-24):* "this fits now", then, after the
   neckline fix, "that looks perfect now". The page names female half-orcs, drops the warning
   that they clip, and the tags add Half-Orc.
2. **Dyes.** *Answered 2026-11-20:* "Dyes work correctly". The page says every piece
   takes dyes.
3. **Existing saves.** *Answered 2026-11-20:* "existing saves had the bag in the
   tutorial chest". The page says existing saves work.
4. **Mod Manager description.** *Answered 2026-11-20:* "Summary should plainly state
   which bodies it's fitted for, but don't use internal keys." The summary names Body
   Type 1 humans, elves, half-elves, drow and tieflings, and it is `bundle.json`'s
   description from 1.0.0.27. The four tooltips, which said "fitted for HUM_F", name
   the same bodies. From 1.1.0.4 all five say "Body Types 1 and 3: humans, elves,
   half-elves, drow and tieflings". From 1.1.0.7 the tooltips say "fitted for Body Types
   1 and 2 (humans, elves, half-elves, drow and tieflings) and for female gnomes", and the
   summary "For Body Types 1 and 3 (humans, elves, half-elves, drow, tieflings) and female
   gnomes". From 1.1.0.11 both end "female gnomes and halflings", and from 1.1.0.16
   "female gnomes, halflings and dwarves". From 1.1.0.24 the tooltips end "female gnomes,
   halflings, dwarves and half-orcs", and the summary names the races it doesn't fit
   (question 13).
5. **How the art was made.** *Answered 2026-11-20:* the page doesn't say. The user
   objects to advertising it, so no listing text, note or changelog mentions it.
6. **Wording.** The flavour opener and the summary are mine. Change anything you like.
7. **Image metadata.** *Answered 2026-11-20:* stripped. The cover, the items image and
   the bag icon's source lost their PNG text chunks; pixels and colour profiles are
   unchanged. The originals are in `projects/dorothy/dist/art-backups/20261120-143336/`.
8. **Body Type 3 races.** Which race was the Body Type 3 character you tested on 1.1.0.1
   and 1.1.0.3? A drow and Karlach are recorded. If it was a human, elf or half-elf, that
   race is seen too; the others stay inferred, by the same direct mapping the drow uses.
   The page names all five either way, as it did drow for Body Type 1 [mine].
9. **The half-orc line.** Removed in 1.1.0.24: female half-orcs have their own fit (question 1).
10. **"Female gnomes".** *Answered 2026-11-22:* "Instead of 'women' just say 'female'".
    The tooltips, summary, page and update note say "female gnomes", and the half-orc
    line "female half-orcs". The summary lost "vest and shorts" to make room; the full
    description still lists every piece.
11. **Halflings.** Applied in 1.1.0.11 [mine], 247 characters: the summary drops "a" and
    "ribboned" to make room for "female gnomes and halflings". The full description still
    lists the ribbon bows. Change the cut if you'd rather lose something else.
12. **Dwarves.** Applied in 1.1.0.16 [mine], 248 characters: the summary drops "studded" to
    make room for "female gnomes, halflings and dwarves". The full description still says
    studded denim. The other cut I'd consider keeps "studded" and drops "YouTube" ("The
    Wizard of Odd's shorts", 248), but the credit reads better with it.
13. **The summary names the exceptions.** Applied in 1.1.0.24 [mine], 238 characters: "For
    female characters of every race except githyanki and dragonborn, Body Types 1 and 3."
    Listing each race no longer fits: half-orcs took the listed form to 259, and it must still
    take githyanki (the user, 2026-11-24). "Female" stays the user's word. "YouTube" and
    "studded" come back. The tooltips still listed every fitted body then. After the githyanki fit:
    "of every race except dragonborn" (224).
    *The user, 2026-11-24:* "eventually we'll say fitted for every female race instead of naming
    each one"; the release waits for the githyanki fit, so this form stands until then.
14. **Other body types.** The section is the user's request (2026-11-25: "yes, add the message to
    Derethee's and Aerobics' listings"). The wording is mine, as on Y2K's page.
