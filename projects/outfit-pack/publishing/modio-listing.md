# djgLXXII's Outfit Pack: mod.io listing

**Draft, 2026-12-01; cut to released outfits 2026-12-03. On mod.io as 6572657 since 2026-12-04; the 2K file 1.0.0.29 replaced the 4K 1.0.0.26, page private.** Written from `docs/modio-listing-template.md`, without its flavour paragraph:
the user asked for a no-nonsense summary of what the wardrobe contains, with no cute text. The public text was written
with the human-prose skill.

This file is the source of the copy. Run `python tools/build_listing_html.py
projects/outfit-pack/publishing/modio-listing.md` to write the full description as HTML for mod.io's
description field, in [`modio-description.html`](modio-description.html). Rerun it after any change
below; `--check` fails when the HTML is stale. The steps are in
[the workflow](../../../docs/windows-workflow.md#release-on-modio), and this listing's open
decisions are under "Review questions" at the end. The Nexus page (the pack only goes there) is [`nexus-listing.md`](nexus-listing.md), adapted from this text.

## Settings

- **Creator:** `djgLXXII`.
- **Name:** djgLXXII's Outfit Pack
- **Platform:** Windows PC. Claim nothing else until it is tested.
- **Dependencies:** none. The description suggests the creator's own
  [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out)
  (mod.io ID `6413186`) for reaching the Tutorial Chest in games already in progress. It is optional, so it is not a
  mod.io dependency.
- **Tags:**
  - Type: **Equipment**, **For Fun** (every outfit page's tag set, the user 2026-12-04)
  - Equipment: **Other**, as the single outfits' pages
  - Character Customisation: **Body Type 1, Body Type 2, Body Type 3** (the page says only some outfits fit Body Types 2 and 3; Body Type 2 from the 2026-12-11 update)
  - Races: **Human, Elf, Half-Elf, Drow, Tiefling** (review question 1)
  - Languages: **English**
  - "Patch N Tested" only for the patch the release was tested on.

## Module metadata

What the in-game Mod Manager shows, from `meta.lsx`. `collection.json`'s `description` is the summary below, word for
word.

| Field | Value |
| --- | --- |
| `Name` | djgLXXII's Outfit Pack |
| `Author` | djgLXXII |
| `Description` | the short summary below, word for word |

## Short summary

Every djgLXXII outfit in one mod: Derethee, Aerobics Instructor, Y2K Street, Sock Hop, Mosh Pit, Hello Owlie, Dragon Officer and Harlequin. A wardrobe in the Tutorial Chest holds each outfit in its own bag.

(206 characters; mod.io allows 250. Harlequin added 2026-12-11.)

## Full description

### What it is

All of my outfits in one mod, for anyone who'd rather not add each one separately. You get 26 camp items across eight outfits. They're the same items as in the separate outfit mods, with 2K textures to keep the download small. A new outfit joins the pack once it's out on its own, and when an outfit gets an update, the pack gets it too.

Fitted for Body Type 1. Some outfits also fit Body Type 2 or 3: Hello Owlie fits Body Type 2, and Mosh Pit and Dragon Officer fit Body Type 3.

### What's in the wardrobe

Look in the **Tutorial Chest** for the **djgLXXII Wardrobe**. Inside are eight bags, one per outfit:

- **Derethee Bag** (Derethee Outfit): the **Derethee Corset Ensemble** (camp clothes: satin corset, studded denim vest and shorts, thigh-high stockings), **Derethee Lace-Up Boots** (camp shoes) and **Derethee's Red Boots** (camp shoes).
- **Aerobics Instructor Bag** (Aerobics Instructor Outfit): the **Aerobics Leotard** (camp clothes), **High-Tops and Leg Warmers** (camp shoes), and three underwear-slot accessories: **Headband and Wristbands**, **Terry Headband** and **Terry Wristbands**.
- **Y2K Street Handbag** (Y2K Street Outfit): the **Cropped Lettuce-Hem Tee** (camp clothes), **Cargo Jeans and Sneakers** (camp shoes) and **Sunglasses and Waist Chain** (underwear slot).
- **Sock Hop Poodle Purse** (Sock Hop Outfit): the **Sock Hop Dress** (camp clothes: off-shoulder top, scarf and poodle skirt) and **Sock Hop Mary Janes** (camp shoes, with socks).
- **Mosh Pit Milk Crate** (Mosh Pit Outfit): the **Mosh Pit Crop Top and Cutoffs** (camp clothes), **Mosh Pit Wraps and Glove** (underwear slot) and **Mosh Pit Buckle Boots** (camp shoes).
- **Hello Owlie Gift Bag** (Hello Owlie Outfit): **Hello Owlie Top and Shorts** and **Hello Owlie Top, Shorts and Jacket** (both camp clothes) and **Hello Owlie Boots** (camp shoes).
- **Dragon Officer Kit Bag** (Dragon Officer Outfit): the **Dragon Officer Tunic** (camp clothes) and **Dragon Officer Boots** (camp shoes).
- **Harlequin Pouch** (Harlequin Outfit): the **Harlequin Motley** (camp clothes), **Harlequin Heels and Stockings** (camp shoes), and three underwear-slot items: **Harlequin Glove**, **Harlequin Choker** and **Harlequin Choker and Glove**.

### Good to know

- **Everything is camp wear.** Each item goes in the camp clothing, camp shoes or underwear slot. None gives any Armour Class.
- **Made as a full costume.** The pieces are fitted to each other and meant to be worn together, not mixed with other mods' clothes. Underwear slot items are optional extras.
- **Use this or the separate outfit mods, not both.** They're the same items, so you can switch from one to the other and keep the items you already have. With both installed you'd get every outfit twice, and an older separate mod can override the pack's newer version of that outfit.
- **2K textures.** To keep the download small, the pack's textures are at most 2K. The separate outfit mods keep their full-size textures, up to 4K, if you want every detail up close.
- **Fitted for Body Type 1** humans, elves, half-elves, drow and tieflings. The Hello Owlie outfit also fits Body Type 2, Astarion and Wyll included, and the Mosh Pit and Dragon Officer outfits fit Body Type 3, Karlach included. Other races and body types wear the game's standard camp clothes, camp shoes and underwear instead.
- **Dye them as you like.** Every piece takes the game's dyes. If none of them is quite the colour you're after, my [Roll a Dye](https://www.nexusmods.com/baldursgate3/mods/27293) lets you mix your own and watch it on the outfit as you go. It needs BG3 Script Extender; the pack doesn't.
- **Want a piece in another slot?** My [Camp Clothes Tailor](https://www.nexusmods.com/baldursgate3/mods/25968) copies a piece's look onto a new item for another slot, so you can wear camp clothes in the armour slot, for example. Or use your favourite transmog mod. djgLXXII's Outfit Pack needs neither, but the Tailor needs BG3 Script Extender.
- **Existing saves work.** The wardrobe turns up in the Tutorial Chest of a game already under way, too. To reach that chest after you've left the Nautiloid, try my [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out), which keeps a copy of it in your camp's Traveller's Chest. Take the wardrobe out of it, because that chest clears whatever is left inside each time you load. It's optional: the pack doesn't need it.
- **Removing the mod from a campaign in progress** is at your own risk, as the game warns.

### Want another body type?

Every body type needs its own fitting, and doing them all up front is too much work, so these outfits start with Body Type 1. Hello Owlie adds Body Type 2, and Mosh Pit and Dragon Officer add Body Type 3. If you'd like another one supported, please post a comment in the **Discussion** area and say which outfit, body type and race you play. If enough people ask for it, I'll add it.

### Credits

Derethee and her outfit were created by **The Wizard of Odd**: watch the shorts at [youtube.com/@wizzardofodd](https://www.youtube.com/@wizzardofodd). All credit for that design goes to them.

The fabric, fur, denim, leather, suede and rubber textures are built from CC0 scans by [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com).

Some of the characters in the pictures have heads from [Elven Head Pack](https://www.nexusmods.com/baldursgate3/mods/23654) by ManuliParoni and [Faces of Faerun](https://www.nexusmods.com/baldursgate3/mods/429) by Aloija, and hair from [Tav's Hair Salon](https://www.nexusmods.com/baldursgate3/mods/213) by Toarie. None of them is needed for the pack.

### Requirements

None. djgLXXII's Outfit Pack uses Larian's own mod system and nothing else: **no Script Extender and no other mods required.**

*Follow me on [Patreon](https://www.patreon.com/c/djgLXXII) (free) to hear about my new mod releases and updates. Tips are welcome on [Ko-fi](https://ko-fi.com/djglxxii).*

## Images

- **Mod Manager card:** `Mods/<Folder>/mod_publish_logo.png`, packed into the pak, and the Toolkit's
  `Projects/<Folder>/thumbnail.png`. Both are `projects/outfit-pack/art/modio/OutfitPack-1920x1080.png`: a Faerûn
  costume shop front with the Hello Owlie and Dragon Officer outfits on mannequins in its windows, tagline "Every
  outfit under one roof." (`art/promo/cover-shop-painting.png`, prompt
  `reference/game/outfit-pack/refpack/prompts/thumb-shop.txt`, lettered by `tools/compose_pack_cover.py --y=0`;
  the user's pick and tagline, 2026-12-03). It replaced the trunk scene (the user: "boring"), kept in
  `review/cover-trunk-1920x1080.png`.
- **mod.io page logo:** uploaded on the website and stored there. Upload the same image.
- **Nexus header:** `projects/outfit-pack/art/nexus/OutfitPack-banner-1300x372.png`, matching the cover (2026-12-03):
  the cover painting's shop front, its pixels unchanged, on the right, and a dim street to its left painted to extend
  it (prompt `refpack/prompts/banner-shop.txt`, masked edit), saved as `art/promo/banner-shop-painting.png` and
  lettered by `tools/compose_pack_cover.py --width=1300 --height=372 --y=0 --title_width=0.39`. The trunk banner is
  kept in `review/banner-trunk-1300x372.png`. mod.io has no banner for a mod: its page shows the logo (the cover).
- **Gallery (mod.io):** as on Nexus (the user, 2026-12-04): each outfit's items sheet, then its turnaround, in the
  listing's order, 14 pictures; the files are in `nexus-listing.md`'s gallery table. Uploaded through the API
  2026-12-04 as one `images.zip`, numbered 01-14 to keep the order. The pictures show the user's characters, so
  Credits names the head and hair mods, as on Nexus. When an outfit joins the pack, add its two pictures.
  **2026-12-06, on the user's word:** replaced by 16 pictures, `g01`-`g16`: each outfit's items picture, then its
  in-game turnaround (Shadowheart; Mosh Pit and Dragon Officer also Echo Karlach for Body Type 3), the same set and
  order as the Nexus gallery. The generated T-poses are gone. A new outfit adds its items picture and in-game turnaround.

## First release note

For the file's changelog on mod.io:

> First release. Seven outfits, 21 camp items: Derethee, Aerobics Instructor, Y2K Street, Sock Hop, Mosh Pit, Hello Owlie and Dragon Officer, in the djgLXXII Wardrobe in the Tutorial Chest. All fit Body Type 1; the Mosh Pit and Dragon Officer outfits also fit Body Type 3. Textures are 2K to keep the download small; the separate outfit mods have the full-size ones.

## 1.0.0.29 release note (2K)

For the 2K file's changelog on mod.io (replacing 1.0.0.26, which had 4K textures and was public only briefly):

> Textures are now 2K, so the download is less than half the size. The outfits and items are unchanged. For full-size textures (up to 4K), use the separate outfit mods.

## Update note, Harlequin and Hello Owlie on Body Type 2 (2026-12-11)

For the file's changelog on mod.io and Nexus [mine]:

> Adds the Harlequin Outfit, the eighth in the wardrobe: a bodysuit, heels and stockings, a glove and a choker for Body Type 1. Hello Owlie now fits Body Type 2 (humans, elves, half-elves, drow and tieflings), and its jacket is new for everyone.

The two sections below were applied to this listing and the Nexus text on 2026-12-11 (Harlequin as released: Body
Type 1 only, five items with the choker items).

## Pending: Hello Owlie on Body Type 2 (Friday release, drafted 2026-12-08; applied 2026-12-11)

Apply after Hello Owlie's own update is live (order: outfit live, `outfit.py pack-release`, pack publish). The pack
then has a Body Type 2 outfit for the first time. Text changes, here and in `nexus-description.bbcode` /
`nexus-listing.md` alike [wording mine, for the user's look]:

- Fit line (What it is; bbcode line 6): "Fitted for Body Type 1. Some outfits also fit Body Type 2 or 3: Hello Owlie
  fits Body Type 2, Mosh Pit and Dragon Officer fit Body Type 3."
- Good to know bullet: "...humans, elves, half-elves, drow and tieflings. The Hello Owlie outfit also fits Body Type 2,
  Astarion and Wyll included, and the Mosh Pit and Dragon Officer outfits fit Body Type 3, Karlach included. Other
  races and body types..."
- Want another body type: "...so these outfits start with Body Type 1. Hello Owlie adds Body Type 2, and Mosh Pit and
  Dragon Officer add Body Type 3. If you'd like..."
- Nexus summary: "Body Type 1; Body Types 2 and 3 for some."
- Tags: add Body Type 2 on both sites (the page says only some outfits fit it, as for Body Type 3).
- Update note: "Hello Owlie now fits Body Type 2 (humans, elves, half-elves, drow and tieflings), and its jacket is
  new for everyone."
- One Patreon and Ko-fi post covers this and the outfit's update (`docs/patreon-posts.md`, 6a).

## Release record

| mod.io ID | Version uploaded | Date | Live file | Public |
| --- | --- | --- | --- | --- |
| [6572657](https://mod.io/g/baldursgate3/m/djglxxiis-outfit-pack) | 1.0.0.26 (file 8568636) | 2026-12-04 | 1.0.0.26, scan clean | yes, made public by the user 2026-12-04 |
| 6572657 | 1.0.0.29 (file 8568751, 2K, 153.6 MB zip) | 2026-12-04 | 1.0.0.29; 1.0.0.26 deleted by the user | yes, set public by the user 2026-12-04; checked the same day; Patreon post 177293474, Ko-fi post U3J82BUHE0 |
| 6572657 | 1.0.0.33 (file 8598508, 197.0 MB zip; Harlequin 1.0.0.60 + Hello Owlie 1.0.0.37) | 2026-12-11 | set live by the user | yes (page already public); description, Body Type 2 tag, changelog and 19-picture gallery by API (`docs/validation.md`, "djgLXXII's Outfit Pack 1.0.0.31") |

Published from the Toolkit by the user on 2026-12-04 and kept hidden. The uploaded pak passed
`tools/audit_publish_local.py outfit-pack` (Version64 1.0.0.26, PublishHandle 6572657) and is backed up in
`dist/published/OutfitPack-1.0.0.26-modio-6572657.pak`. Through the API the same day: the description (read back
exact), the eleven tags above, and the file's changelog (the first release note below), with the file set as the
live one. The Toolkit had set the summary and the logo (the cover). Going public is the user's step. Minutes later the
tags were gone and the description's list indentation stripped (text unchanged), the mark of a web-editor save over an
older form; the tags were added again and the seven-image gallery uploaded, both read back.

Publish Local 1.0.0.12 (with Mosh Pit's Body Type 3, the same items as Mosh Pit 1.0.0.17) was audited on 2026-12-01
(`docs/validation.md`, "Mosh Pit Outfit on Body Type 3"). Not published live.

From 1.0.0.19 (2026-12-03) the pack holds released outfits only (the user: pack updates follow each release).
Mulhorandi Priestess and Harlequin left it until they are released. From 1.0.0.20 each outfit comes from its
released pak, as recorded in `collection.json` `released`: Derethee 1.0.0.31, Aerobics Instructor 1.0.0.29,
Y2K Street 1.0.0.23, Sock Hop 1.0.0.36, Mosh Pit 1.0.0.18, Hello Owlie 1.0.0.25 and Dragon Officer 1.0.0.22 (its
Publish Local). Pack 1.0.0.24 (2026-12-04) takes the live Dragon Officer 1.0.0.23 (mod.io 6572306); its content
matched 1.0.0.22 file for file (only the version differs), so the pack's items are unchanged. Order for every
release: publish the outfit, then `pack-release` it, rebuild, sync, Publish Local, audit, then publish the pack.

## Review questions

1. **Bodies.** Every outfit in the pack is fitted for Body Type 1; Mosh Pit also for Body Type 3 since pack 1.0.0.9
   (2026-12-01), and the pack is released together with Mosh Pit's update (the user: "I will always update both
   together"). Dragon Officer also fits Body Type 3 since pack 1.0.0.18 (passed in game 2026-12-03). Tags: Body Type 1
   and Body Type 3 since 2026-12-03 (the user, for Nexus and then mod.io: tag Body Type 3, say only some outfits fit it,
   and promise other bodies on enough requests); before that Body Type 1 alone. Derethee's other fits (Body Type 3, gnome,
   halfling, dwarf, half-orc) were an experiment and never released; `collection.json` `bodies` keeps them out
   of the pack (the user, 2026-12-01). The race tags are the five races Body Type 1 covers.
2. **Derethee.** From pack 1.0.0.20 every outfit comes from its released pak, so the pack's Derethee is the live
   1.0.0.31 (Body Type 1, Uncommon items, its original tooltips), at the user's word (2026-12-03: "the currently
   released version of Derethee").
3. **Textures line.** The materials named are the union of the single listings' credit lines (Aerobics, Y2K, Sock Hop).
   Derethee, Mosh Pit, Hello Owlie and Dragon Officer credit no scans.
4. **Wording.** Mine. No flavour paragraph, at the user's word (2026-12-01: "a no nonsense summary of what the wardrobe
   contains. don't bother with any cute text"). The "use one or the other" line is the one caveat, as the decision to
   share item identities makes it glaring.
5. **2K textures** (the user, 2026-12-04: the pack "2K", the single outfits the "hi-res" versions). From
   1.0.0.27 `collection.json` `max_texture` 2048 caps the pack's textures by dropping their top mip level; the
   pak went from 407 MB to 171 MB. The 1.0.0.26 file on mod.io still has 4K textures; the page went back to
   private until the 2K build replaces it. The wording ("with 2K textures to keep the download small" and the
   "2K textures" bullet) is mine.
6. **Dyes and existing saves.** Carried over from the single listings; not checked on the pack's build.

2026-12-04: the Patreon link, at the user's request, is one italic line after Requirements, the same on all 25 live pages: "Follow me on Patreon (free) to hear about my new mod releases and updates. Tips are welcome on [Ko-fi](https://ko-fi.com/djglxxii)." (the user: keep it discreet, "I dont want to make it look like Im begging"). It replaced a "Support" section with tip-jar wording. mod.io's Terms of Use and Acceptable Use Policy say nothing about donation links (checked 2026-12-04).

## Pending: Harlequin Outfit joins the pack (Friday release 2026-12-11, drafted 2026-12-10; applied 2026-12-11 for Body Type 1 only: Body Type 2 was dropped, so the outfit line is the five Body Type 1 items and Harlequin is not named in the Body Type 2 lines)

Apply after the Harlequin Outfit is live on mod.io (order: outfit live, `outfit.py pack-release`, pack publish), in
the same pack update as Hello Owlie's Body Type 2 above. Text changes, here and in the Nexus description alike
[wording mine, for the user's look]:

- Outfit count: "all seven outfits" becomes "all eight outfits", on the pack's pages and in the Patreon and Ko-fi lists.
- Outfit list: add "Harlequin Outfit: a split bodysuit, heels and a long glove on Body Type 1; a waistcoat suit,
  riding boots and a monocle on Body Type 2", linked to its mod.io page on the Nexus description.
- Fit lines: Harlequin fits Body Types 1 and 2, so name it beside Hello Owlie wherever Body Type 2 is listed
  ("Hello Owlie and Harlequin fit Body Type 2").
- Gallery: the Harlequin cover followed by its two turnarounds, Body Type 1 first.
