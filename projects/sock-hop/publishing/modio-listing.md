# Sock Hop Outfit: mod.io listing

**Published 2026-11-27 as 1.0.0.36 (mod.io ID 6558386).** Written from Y2K's listing (`projects/y2k/publishing/modio-listing.md`), then cut
to a general description with no caveats. **This page's format and style are every outfit's from now on** (the user, 2026-11-27: "make a
note to keep descriptions to this format and style"), as the template `docs/modio-listing-template.md`. The public
text was written with the human-prose skill (the user, 2026-11-27).

This file is the source of the copy. Run `python tools/build_listing_html.py
projects/sock-hop/publishing/modio-listing.md` to write the full description as HTML for mod.io's
description field, in [`modio-description.html`](modio-description.html). Rerun it after any change
below; `--check` fails when the HTML is stale. The steps are in
[the workflow](../../../docs/windows-workflow.md#release-on-modio), and this listing's open
decisions are under "Review questions" at the end.

## Settings

- **Creator:** `djgLXXII`, as for Derethee, Aerobics, Y2K, Bagception and More Hirelings.
- **Name:** Sock Hop Outfit
- **Platform:** Windows PC. Claim nothing else until it is tested.
- **Dependencies:** none. The description suggests the creator's own
  [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out)
  (mod.io ID `6413186`) for reaching the Tutorial Chest in games already in progress, as the other
  three pages do. It is optional, so it is not a mod.io dependency. Its warning that the camp copy is
  cleared on every load is repeated here.
- **Tags** (from mod.io's BG3 tag list, as Y2K's):
  - Type: **Equipment**
  - Equipment: **Armor**, or whatever the live Y2K page ended up with (review question 6)
  - Character Customisation: **Body Type 1**
  - Races: **Human**, **Elf**, **Half-Elf**, **Drow**, **Tiefling**
    - Read from the 1.0.0.32 Publish Local pak's root templates (2026-11-27): both items carry their camp parent's race
      map with Human Female's visual replaced by the fit. The camp parents list no elf, half-elf, drow or tiefling, so
      those reach the fit through `DefaultParent`, as Y2K's do (`docs/windows-workflow.md`, "Race map"). Since 1.0.0.34
      Tiefling Female has her own visual: the same meshes, with her own skin on the bare legs.
    - Seen in game: review question 1.
  - Languages: **English**
  - Add the "Patch N Tested" tag only for the patch the release was tested on: Patch 8 (read off the
    installed game on 2026-11-27: `bg3.exe` 4.1.1.7631656, unchanged since Y2K's release; GustavX 4.8).

## Module metadata

What the in-game Mod Manager shows, from `meta.lsx`. `bundle.json`'s `description` is the summary
below, word for word, since 1.0.0.30.

| Field | Value |
| --- | --- |
| `Name` | Sock Hop Outfit |
| `Author` | djgLXXII |
| `Description` | the short summary below, word for word |

## Short summary

A sock hop outfit: a pink off-shoulder top with a fur collar and a polka-dot scarf, a black poodle skirt, and black Mary Janes over frilly socks. For Body Type 1 (humans, elves, half-elves, drow and tieflings). In a purse in the Tutorial Chest.

(244 characters; mod.io allows 250.)

## Full description

### Keep your shoes on

Sock hops were the school dances of the 1950s, held in the gym. Everyone kicked their shoes off to spare the varnished floor and danced in their socks, which is how the dances got the name. Your camp has no gym floor to worry about, so the Mary Janes stay on. With them come a fuzzy pink top, a white fur collar, a polka-dot scarf, and a poodle skirt that swings as you move.

### What's in the purse

- **Sock Hop Dress** (camp clothes): a pink angora off-shoulder top with a fluffy white faux-fur collar and a small polka-dot satin scarf tied at the throat, a wide black belt, and a black felt circle skirt with pink polka dots, lace at the hem and a pink poodle on a leash. Look for the natural 20 pressed into the back of the belt.
- **Sock Hop Mary Janes** (camp shoes): black patent Mary Jane heels with a gold-buckled strap and a low platform, over white ankle socks with a ribbed cuff and an eyelet lace ruffle.

Both come in the **Sock Hop Poodle Purse**, a mint-green 1950s handbag with a poodle on the front, waiting in the **Tutorial Chest**.

### Good to know

- **Both are camp clothes.** The dress goes in the camp clothing slot and the Mary Janes in the camp shoes slot. Neither gives any Armour Class.
- **Made as a full costume.** The pieces are fitted to each other and meant to be worn together, not mixed with other mods' clothes. Underwear slot items are optional extras.
- **The skirt is real cloth.** It swings and flares as you walk, run and turn.
- **Dye them as you like.** Every piece takes the game's dyes. If none of them is quite the colour you're after, my [Roll a Dye](https://www.nexusmods.com/baldursgate3/mods/27293) lets you mix your own and watch it on the outfit as you go. It needs BG3 Script Extender; the Sock Hop Outfit doesn't.
- **Fitted for Body Type 1** humans, elves, half-elves, drow and tieflings. Other races and body types wear the game's standard camp clothes and camp shoes instead.
- **Existing saves work.** The Sock Hop Poodle Purse turns up in the Tutorial Chest of a game already under way, too. For easy access to that chest once you've left the Nautiloid, try my [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out), which keeps a copy of it in your camp's Traveller's Chest. Take the purse out of it, because that chest clears whatever is left inside each time you load. It's optional: the Sock Hop Outfit doesn't need it.
- **Removing the mod from a campaign in progress** is at your own risk, as the game warns.

### Want another body type?

Every body type needs its own fitting, and doing them all up front is too much work, so this outfit starts with Body Type 1. If you'd like another one supported, please post a comment in the **Discussion** area and say which body type and race you play. If enough people are interested, I'll consider adding it.

### Credits

The fabric, fur, leather and rubber textures are built from CC0 scans by [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com).

### Requirements

None. The Sock Hop Outfit uses Larian's own mod system and nothing else: **no Script Extender and no other mods required.**

*Follow me on [Patreon](https://www.patreon.com/c/djgLXXII) (free) to hear about my new mod releases and updates. Tips are welcome on [Ko-fi](https://ko-fi.com/djglxxii).*

## Images

Each image has two copies, and changing one does not change the other (Bagception and More
Hirelings 2 found this):

- **Mod Manager card:** `Mods/<Folder>/mod_publish_logo.png`, packed into the pak, and the Toolkit's
  `Projects/<Folder>/thumbnail.png`. Both are
  `projects/sock-hop/art/modio/SockHopOutfit-items-1920x1080.png` (the user's, 2026-11-27, from
  `projects/sock-hop/thumbnail-brief.md`; checked in `projects/sock-hop/review/thumbnail-validation.md`). It reads at
  320 × 180, and it carries no metadata. Both copies were confirmed byte-identical to it on 2026-11-27.
- **mod.io page logo:** uploaded on the website and stored there. A new package does not change it.
  Upload the same image.
- **Gallery:** none yet. The user's screenshot (`projects/sock-hop/reference/front.png`) shows the front only, with the
  game's button prompts in it. New shots without the prompts, at camp, from the side and back (the skirt's swing), and one
  of the open purse, would serve better. Strip each one's metadata before uploading it.
- **Live gallery, 2026-12-06** (read back from the API): 1. `sockhopoutfit-items-1920x1080.1.png`,
  2. `sock-hop-ingame-turnaround.jpg`, the real in-game turnaround (Shadowheart at camp, front, side, back, side, gamma
  0.85 lift, walked out and back first so the skirt settled; `publishing/ingame-2026-12-06/sock-hop-turnaround.jpg`).
  It replaced the generated `sockhopoutfit-360-tpose-1920x10.png` on the user's word (POST /media, then DELETE /media).

## First release note

For the file's changelog on mod.io:

> First release. A 1950s sock hop outfit as two items fitted for Body Type 1 humans, elves, half-elves, drow and tieflings: the Sock Hop Dress and the Sock Hop Mary Janes, in the Sock Hop Poodle Purse in the Tutorial Chest.

## Release record

| mod.io ID | Version uploaded | Date | Live file | Public |
| --- | --- | --- | --- | --- |
| 6558386 | 1.0.0.36 | 2026-11-27 | yes (the user) | not read |

The mod.io ID is the `PublishHandle` the Toolkit wrote into the workspace's `meta.lsx` when it published. The row comes
from that file and the Mods-folder pak the Toolkit wrote (`docs/validation.md`, "Sock Hop Outfit on mod.io, 1.0.0.36").
"okay I have published live" is the user's report (2026-11-27); the page, its text and its tags weren't read from mod.io
here. The upload is release 1.0.0.34's content (synced 2026-11-27), as Publish Local 1.0.0.35 carried it. The next build
must be above 1.0.0.36.

## Review questions

1. **Races seen in game.** Open. The user's check of 1.0.0.32 ("everything checks out", 2026-11-27) is on their test
   character, an elf; test dresses B to K (2026-11-27) were judged on Shadowheart, a half-elf, whose human animations
   found the hands, the seat and the bloomers. A tiefling passed on 1.0.0.34 ("tiefling legs look good now",
   2026-11-27). Y2K's five races were each looked at before its release. Human and drow are still to see, or the tags
   and text name fewer races.
2. **Dyes.** Settled for the dress: the user on test dress K (2026-11-27), "Dyes work too", with the scarf and the black
   bloomers (now on the skirt's black, Cloth Secondary). Earlier, on 1.0.0.15: "dyes work too by the way". The page says every piece takes the game's dyes: the dress uses Cloth Primary (pink), Secondary (black),
   Tertiary (white), Leather (belt) and Metal (buckle); the shoes Cloth Tertiary (socks), two Leathers (patent, sole) and
   Metal (buckle).
3. **Existing saves.** The page says existing saves work, as the other three do, because Derethee's bag turned up in an
   existing save's Tutorial Chest from the same treasure table. That is inferred for this mod, not seen.
4. **Other camp clothes.** Settled: no line about trousers clipping with the Mary Janes. The user (2026-11-27): "Just
   give a general description and don't call out flaws unless they are glaring issues."
5. **The skirt's clipping.** Settled the same way: the slight clip in the sneak and in jumps, accepted in game
   (`docs/validation.md`, 1.0.0.14 and 1.0.0.24), isn't mentioned on the page.
6. **The Equipment tag.** Derethee's and Aerobics' live pages had **Other** (read 2026-11-25); Y2K's proposal was
   **Armor**. Use whichever the live Y2K page has.
7. **Wording.** Mine: the opener (the sock hop's name, from dancing in socks on the gym floor), its heading, and the badge
   line. Change anything you like.
8. **Other body types.** The section is the user's request (2026-11-25), and the rule for every outfit's page, in Y2K's
   words.
9. **How the art was made.** Settled (Derethee's question 5): no listing text, note or changelog mentions it.
