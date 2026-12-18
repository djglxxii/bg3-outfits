# mod.io listing: template

Every outfit's mod.io listing uses one format and one voice: the Sock Hop Outfit's (the user, 2026-11-27: "make a note
to keep descriptions to this format and style"). `projects/sock-hop/publishing/modio-listing.md` is this template
filled in.

This file has two parts:

- **Part 1** is for whoever fills the listing in: the fields and the rules for the public text.
- **Part 2** is the listing file. Copy it to `projects/<bundle>/publishing/modio-listing.md` and replace every
  `{{FIELD}}`. Then run `python tools/build_listing_html.py projects/<bundle>/publishing/modio-listing.md`, which writes
  the full description as HTML for mod.io's description field (`--check` reports a stale copy).

## Part 1. Filling it in

### The fields

| Field | What goes in it | Sock Hop's value |
|---|---|---|
| `{{MOD_TITLE}}` | The mod's name, exactly as in `bundle.json`. It ends in "Outfit". | Sock Hop Outfit |
| `{{BUNDLE}}` | The bundle's folder under `projects/`. | `sock-hop` |
| `{{SUMMARY}}` | The mod.io summary, which is also the Mod Manager text (`bundle.json`'s `description`, word for word). What the set is, the bodies it fits, and where to find it. Count it: at most 250 characters. | A sock hop outfit: a pink off-shoulder top with a fur collar and a polka-dot scarf, a black poodle skirt, and black Mary Janes over frilly socks. For Body Type 1 (humans, elves, half-elves, drow and tieflings). In a purse in the Tutorial Chest. |
| `{{FLAVOUR_HEADING}}` | A short heading with a bit of personality, tied to the look. | Keep your shoes on |
| `{{FLAVOUR_PARAGRAPH}}` | Three or four sentences: the look and a light touch of where it comes from, then the pieces in a phrase. The one place for flavour. | Sock hops were the school dances of the 1950s, held in the gym. ... a poodle skirt that swings as you move. |
| `{{DATE}}` | The day the draft is written. | 2026-11-27 |
| `{{SUMMARY_LENGTH}}` | The summary's length in characters, counted. | 244 |
| `{{CONTAINER_SHORT}}` | What players open, in one word, for the heading. | purse |
| `{{CONTAINER_NAME}}` | The container's in-game name. | Sock Hop Poodle Purse |
| `{{ITEM_BULLETS}}` | One bullet per item, in the bag's order: `**<in-game name>** (<slot>): <description>.` The description names materials, colours and details concretely. Never mention the maker's badge (the natural 20): it is a hidden easter egg (the user, 2026-12-18; earlier listings keep their line). | `**Sock Hop Dress** (camp clothes): a pink angora off-shoulder top with ...` |
| `{{CONTAINER_LINE}}` | One sentence: the items come in the container (its in-game name in bold, and what it looks like), in the **Tutorial Chest**. | Both come in the **Sock Hop Poodle Purse**, a mint-green 1950s handbag with a poodle on the front, waiting in the **Tutorial Chest**. |
| `{{SLOT_BULLET}}` | Which slot each item takes, and the Armour Class: "Neither gives any Armour Class" for camp clothes, or what armour inherits. | **Both are camp clothes.** The dress goes in the camp clothing slot and the Mary Janes in the camp shoes slot. Neither gives any Armour Class. |
| `{{EXTRA_BULLETS}}` | Optional. Something a player gains from knowing, said as a plus: cloth that moves, a piece that can be worn alone. Delete the line if there is none. | **The skirt is real cloth.** It swings and flares as you walk, run and turn. |
| `{{BODIES}}` | The fitted bodies by the game's numbers and the races seen in game. | Body Type 1 humans, elves, half-elves, drow and tieflings |
| `{{OTHERS_WEAR}}` | What the other bodies see instead: the parent items' vanilla look. | the game's standard camp clothes and camp shoes |
| `{{FIRST_BODY}}` | The body the outfit starts with, for the request section. | Body Type 1 |
| `{{TEXTURE_CREDITS}}` | The materials and the CC0 sources the textures are built from. | The fabric, fur, leather and rubber textures are built from CC0 scans by ... |
| `{{RACE_TAGS}}` | mod.io's race tags, for the races seen in game only. | Human, Elf, Half-Elf, Drow, Tiefling |
| `{{BODY_TAGS}}` | mod.io's Character Customisation tags. | Body Type 1 |
| `{{RELEASE_NOTE}}` | The first file's changelog: one or two sentences, the same facts as the summary. | First release. A 1950s sock hop outfit as two items ... |

### The voice

- **Describe the outfit; don't list caveats.** Leave out minor flaws and fit limits accepted in game: a leg brushing
  through a skirt in a crouch, other clothes that may clip with the shoes, where one piece ends and the next begins. The
  user, 2026-11-27: "Just give a general description and don't call out flaws unless they are glaring issues (which we
  would have probably addressed before releasing)".
- **Plain, specific and friendly.** Flavour goes in the opening paragraph only. Everything after it is facts a player
  uses: what each piece is, where to find it, which slot, which bodies.
- **Write it with the human-prose skill.** It's public text.
- **Never say how the art was made.** No listing text, release note or credit mentions it.
- **Number bodies as the character creator does:** Body Type 1 feminine, 2 masculine, 3 strong feminine, 4 strong
  masculine.
- **Don't explain a joke the art makes.** Name what the item is and leave the rest for players to find.
- **Another slot.** Every listing's "Good to know" points to the user's Camp Clothes Tailor on Nexus Mods
  (`https://www.nexusmods.com/baldursgate3/mods/25968`) for wearing a piece in another slot, and to transmog mods
  as the alternative (the user, 2026-11-29: "going forward, add this to the mod.io description template"). The
  bullet is fixed text. It says the outfit needs neither and that the Tailor needs BG3 Script Extender, because
  "Requirements" promises no Script Extender. The Tailor is on Nexus, so it can't be a mod.io dependency; the
  Sock Hop page predates the bullet.
- **Split pieces.** Every listing's costume bullet ends with this fixed sentence, in italics: the pieces split into
  their own camp clothes items where it can be done, for use with a transmog mod to move them to the slot you want,
  and not every piece can be split (the user, 2026-12-14: "going forward we will break pieces into the camp clothes
  slot for those players that want individual pieces"; italics and transmog 2026-12-18: "every mod listing will now
  include this line"). Nexus pages carry it too.
- **One costume.** Every listing's "Good to know" says, right after the slot bullet, that the outfit is made as a
  full costume and Underwear slot items are optional (fixed text; the user, 2026-12-05, after a Nexus comment asked
  for modular parts; `docs/garment-review.md` §1).
- **Tooltips are separate.** An item's tooltip says only what it is; the bodies and the slot go here and in the summary.
  A tooltip names materials and shapes and no colours, since players dye the items; the summary and the listing may
  name the default colours (the user, 2026-12-02).
- **Read every description against the item as it ships:** the default dye's colours, the materials as the last in-game
  fix left them, the item list in the bag and the summary.
- **Credits.** The CC0 texture sources always. Appearance mods (Elven Head Pack, Tav's Hair Salon) only when the
  pictures show the user's own character. Take each mod's name, author and link from its own files
  (`.claude/skills/bg3-outfit-blender/references/release.md` §2).

## Part 2. The listing file

Copy everything below the line.

---

# {{MOD_TITLE}}: mod.io listing

**Draft, {{DATE}}. Not published.** Filled in from `docs/modio-listing-template.md`. The public text was written with
the human-prose skill.

This file is the source of the copy. Run `python tools/build_listing_html.py
projects/{{BUNDLE}}/publishing/modio-listing.md` to write the full description as HTML for mod.io's
description field, in [`modio-description.html`](modio-description.html). Rerun it after any change
below; `--check` fails when the HTML is stale. The steps are in
[the workflow](../../../docs/windows-workflow.md#release-on-modio), and this listing's open
decisions are under "Review questions" at the end.

## Settings

- **Creator:** `djgLXXII`.
- **Name:** {{MOD_TITLE}}
- **Platform:** Windows PC. Claim nothing else until it is tested.
- **Dependencies:** none. The description suggests the creator's own
  [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out)
  (mod.io ID `6413186`) for reaching the Tutorial Chest in games already in progress. It is optional, so it is not a
  mod.io dependency. Its warning that the camp copy is cleared on every load is repeated here.
- **Tags:**
  - The same set on every outfit (the user, 2026-12-04: "make sure all my outfit mods tags are consistent"; all seven
    live pages checked and set through the API that day): Type **Equipment** and **For Fun**, Equipment **Other**,
    the body types and races below, Language **English**. Nothing else (no "Other Customisation").
  - Type: **Equipment**, **For Fun**
  - Equipment: **Other**
  - Character Customisation: **{{BODY_TAGS}}**
  - Races: **{{RACE_TAGS}}**, each seen in game (review question 1)
  - Languages: **English**
  - "Patch N Tested" only for the patch the release was tested on.

## Module metadata

What the in-game Mod Manager shows, from `meta.lsx`. `bundle.json`'s `description` is the summary below, word for word.

| Field | Value |
| --- | --- |
| `Name` | {{MOD_TITLE}} |
| `Author` | djgLXXII |
| `Description` | the short summary below, word for word |

## Short summary

{{SUMMARY}}

({{SUMMARY_LENGTH}} characters; mod.io allows 250.)

## Full description

### {{FLAVOUR_HEADING}}

{{FLAVOUR_PARAGRAPH}}

### What's in the {{CONTAINER_SHORT}}

{{ITEM_BULLETS}}

{{CONTAINER_LINE}}

### Good to know

- {{SLOT_BULLET}}
- **Made as a full costume.** The pieces are fitted to each other and meant to be worn together, not mixed with other mods' clothes. Underwear slot items are optional extras. *Where it can be done, pieces are also split into their own camp clothes items, meant for use with a transmog mod to move them to the slot you want. Not every piece can be split.*
- {{EXTRA_BULLETS}}
- **Want a piece in another slot?** My [Camp Clothes Tailor](https://www.nexusmods.com/baldursgate3/mods/25968) copies a piece's look onto a new item for another slot, so you can wear camp clothes in the armour slot, for example. Or use your favourite transmog mod. The {{MOD_TITLE}} needs neither, but the Tailor needs BG3 Script Extender.
- **Dye them as you like.** Every piece takes the game's dyes. If none of them is quite the colour you're after, my [Roll a Dye](https://www.nexusmods.com/baldursgate3/mods/27293) lets you mix your own and watch it on the outfit as you go. It needs BG3 Script Extender; the {{MOD_TITLE}} doesn't.
- **Fitted for {{BODIES}}.** Other races and body types wear {{OTHERS_WEAR}} instead.
- **Existing saves work.** The {{CONTAINER_NAME}} turns up in the Tutorial Chest of a game already under way, too. For easy access to that chest once you've left the Nautiloid, try my [Tutorial Chest: Camped Out](https://mod.io/g/baldursgate3/m/tutorial-chest-camped-out), which keeps a copy of it in your camp's Traveller's Chest. Take the {{CONTAINER_SHORT}} out of it, because that chest clears whatever is left inside each time you load. It's optional: the {{MOD_TITLE}} doesn't need it.
- **Removing the mod from a campaign in progress** is at your own risk, as the game warns.

### Want another body type?

Every body type needs its own fitting, and doing them all up front is too much work, so this outfit starts with {{FIRST_BODY}}. If you'd like another one supported, please post a comment in the **Discussion** area and say which body type and race you play. If enough people are interested, I'll consider adding it.

### Credits

{{TEXTURE_CREDITS}}

### Requirements

None. The {{MOD_TITLE}} uses Larian's own mod system and nothing else: **no Script Extender and no other mods required.**

*Follow me on [Patreon](https://www.patreon.com/c/djgLXXII) (free) to hear about my new mod releases and updates. Tips are welcome on [Ko-fi](https://ko-fi.com/djglxxii).*

## Images

Each image has two copies, and changing one does not change the other:

- **Mod Manager card:** `Mods/<Folder>/mod_publish_logo.png`, packed into the pak, and the Toolkit's
  `Projects/<Folder>/thumbnail.png`. Both are `projects/{{BUNDLE}}/art/modio/<Mod>-items-1920x1080.png`, made from
  `projects/{{BUNDLE}}/thumbnail-brief.md` (`docs/modio-thumbnail-template.md`). Strip its metadata; check it at
  320 × 180.
- **mod.io page logo:** uploaded on the website and stored there. A new package does not change it. Upload the same
  image.
- **Gallery:** in-game shots without the game's button prompts, stripped of metadata.

## First release note

For the file's changelog on mod.io:

> {{RELEASE_NOTE}}

## Release record

| mod.io ID | Version uploaded | Date | Live file | Public |
| --- | --- | --- | --- | --- |
| not yet | — | — | — | — |

Publish adds one to the build number, as Publish Local does. The mod.io ID will be the `PublishHandle` the Toolkit
writes into the workspace's `meta.lsx`.

## Review questions

1. **Races seen in game.** Which of the races in the tags and the text were looked at in game, and on which build.
2. **Dyes.** Seen in game on every item?
3. **Existing saves.** Seen, or inferred from the shared treasure table?
4. **Wording.** Mine: the opener and its heading. Change anything you like.
