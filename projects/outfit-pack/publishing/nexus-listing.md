# djgLXXII's Outfit Pack: Nexus Mods listing

**Draft, 2026-12-03. Not published.** Adapted from [`modio-listing.md`](modio-listing.md), the source of the copy:
change the text there first, then carry it here. Public text written with the human-prose skill. Only the pack goes to
Nexus (`docs/windows-workflow.md`, "Release on Nexus Mods"). How to publish through the APIs and the browser:
the `bg3-mod-publish` skill.

## Create the draft (browser; Nexus has no create-mod API)

Upload -> Upload content -> Upload mod opens "Create your draft mod page":

| Field | Value |
| --- | --- |
| Mod name | djgLXXII's Outfit Pack |
| Short description | the summary below (259 of 350 characters; "Every one of my outfits" at the user's word, 2026-12-03) |
| Game | Baldur's Gate 3 |
| Category | **Clothing** (FearTaylor's Camp Clothes uses it; review question 1) |

## Summary

Every one of my outfits in one mod: Derethee, Aerobics Instructor, Y2K Street, Sock Hop, Mosh Pit, Hello Owlie, Dragon Officer and Harlequin. A wardrobe in the Tutorial Chest holds each outfit in its own bag. Body Type 1; Body Types 2 and 3 for some. No Script Extender needed.

(2026-12-11 update: Harlequin added, Body Types 2 and 3; 277 of 350 characters.)

## Description

[`nexus-description.bbcode`](nexus-description.bbcode), pasted into the editor or sent with
`PATCH /v3/mods/{id}` (`description`) once the page exists. Differences from the mod.io text: an Installation
section, the single outfits pointed to mod.io, "Posts" tab instead of "Discussion", and a line at the top
saying which outfits fit Body Type 3 and that no Script Extender is needed, and "If enough people ask for it, I'll add it"
for body type requests (the user, 2026-12-03).

## Details

- **Version:** the same as the mod.io release, e.g. 1.0.0.21. Author: djgLXXII.
- **Language:** English. Not a translation.
- **Tags** (the list is fixed): Patch 8 Compatible, English, Body Type 1, Body Type 2 (from the 2026-12-11 update), Body Type 3, Human, Elf, Half-Elf, Drow,
  Tiefling, Armour. Body Type 3 at the user's word (2026-12-03), with the page saying only some outfits fit it. "Patch 8 Compatible" stays: Patch 8 is BG3's final patch (the user, 2026-12-04).
- **Generative AI usage:** the user ticks these (review question 3).
- **Requirements:** none on Nexus, none off-site. Script Extender is not needed.
- **Permissions:** as on the user's other pages.

## Media

- **Primary image (thumbnail):** `projects/outfit-pack/art/modio/OutfitPack-1920x1080.png`, the same cover as mod.io.
- **Header banner:** `projects/outfit-pack/art/nexus/OutfitPack-banner-1300x372.png` (1300 x 372, checked
  2026-12-03; metadata 0).
- **Gallery** (the user's plan, 2026-12-03): each outfit's mod.io thumbnail and turnaround, the same two pictures
  its mod.io gallery shows (checked through the API 2026-12-03). Upload in this order, captioned with the outfit's name.
  All 1920 x 1080, metadata 0, 26.4 MB together.

  | Outfit | Thumbnail | Turnaround |
  | --- | --- | --- |
  | Derethee | `projects/dorothy/art/modio/Derethee-items-explained-1920x1080.png` | `projects/dorothy/art/promo/Derethee-360-Tpose-1920x1080.png` |
  | Aerobics Instructor | `projects/aerobics/art/modio/AerobicsInstructorOutfit-items-1920x1080.png` | `projects/aerobics/art/promo/Aerobics-Serelith-360-Tpose-1920x1080.png` |
  | Y2K Street | `projects/y2k/art/modio/Y2KStreetOutfit-items-1920x1080.png` | `projects/y2k/art/promo/Y2K-Street-360-Tpose-1920x1080.png` |
  | Sock Hop | `projects/sock-hop/art/modio/SockHopOutfit-items-1920x1080.png` | `projects/sock-hop/art/promo/SockHopOutfit-360-Tpose-1920x1080.png` |
  | Mosh Pit | `projects/mosh-pit/art/modio/MoshPitOutfit-items-1920x1080.png` | `projects/mosh-pit/art/promo/MoshPitOutfit-ShyndraStarchant-360-Tpose-1920x1080.png` |
  | Hello Owlie | `projects/hello-owlie/art/modio/HelloOwlieOutfit-items-1920x1080.png` | `projects/hello-owlie/art/promo/HelloOwlieOutfit-360-Tpose-1920x1080.png` |
  | Dragon Officer | `projects/dragon-officer/art/modio/DragonOfficerOutfit-items-1920x1080.png` | `projects/dragon-officer/art/promo/DragonOfficerOutfit-MaddalaDeadeye-360-Tpose-1920x1080.png` |

  Y2K has three turnarounds in `art/promo/`; the Street one is the one on mod.io. Dragon Officer is not on mod.io yet:
  its current cover (two panels, no Kit Bag) and its turnaround. The pictures show the user's characters, so the
  description credits Elven Head Pack, Faces of Faerun and Tav's Hair Salon (Nexus pages 23654, 429, 213), as the
  single listings do. A new outfit adds its two pictures to the gallery when it joins the pack.

  **2026-12-06, on the user's word:** the seven generated T-pose turnarounds were deleted from the Nexus gallery and
  replaced by the in-game turnarounds (`projects/<outfit>/publishing/ingame-2026-12-06/*-turnaround.jpg`; Derethee's
  is `dorothy/publishing/ingame-test-2026-12-06/gallery/derethee-turnaround.jpg`), each placed right after its outfit's
  items picture; Mosh Pit and Dragon Officer have two (Body Type 1 on Shadowheart, then Body Type 3 on Echo Karlach).
  17 pictures now: the cover, then items + in-game turnaround(s) per outfit. A new outfit adds its items picture and its
  in-game turnaround. The 8 images other users added (the page allows it) sit in their own list and were not touched.

## Main file

- **File:** a zip holding the pak that went live on mod.io (the Toolkit's published build, not a dev build from
  `dist/`), so both sites ship the same bytes. Name: `djgLXXII's Outfit Pack`, category Main, version as above.
- **File description:** "Seven outfits, 21 camp items. No Script Extender needed." From the 2026-12-11 update:
  "Eight outfits, 26 camp items. No Script Extender needed."
- **Changelog (first release):** "First release. Seven outfits, 21 camp items: Derethee, Aerobics Instructor, Y2K
  Street, Sock Hop, Mosh Pit, Hello Owlie and Dragon Officer, in the djgLXXII Wardrobe in the Tutorial Chest. All fit
  Body Type 1; the Mosh Pit and Dragon Officer outfits also fit Body Type 3. Textures are 2K to keep the download small; the separate outfit mods have the full-size ones."
- **Later updates:** one main file. Upload each new version to it (`python -m bg3data.nexus upload`, dry run first) and
  archive the old one; a changelog line naming the outfit added or changed.

## Release record

| Nexus ID | Version | Date | Status |
| --- | --- | --- | --- |
| 27167 (v3 id 14920716413471) | 1.0.0.29 (file 137074, mod file 8524929, 153,604,825 bytes) | 2026-12-04 | published by the user 2026-12-04 (AI Assisted and AI Media tags, the user's declaration); file scan cleared |
| 27167 | 1.0.0.33 (file 137755, version 14920716524059, 196,966,772 bytes; 1.0.0.29 archived) | 2026-12-11 | by API on the user's word: file, changelog, description, summary; file description empty (API cannot set it after creation; the browser dialog sent it empty, then a Cloudflare challenge; the user sets it by hand); Body Type 2 tag and gallery (20 pictures) done in the browser |

Draft created 2026-12-03 in the user's Edge: General (name, summary, Clothing, BBCode description via the API, English,
the ten tags), Media (banner as the header; cover first as the thumbnail, then each outfit's thumbnail and turnaround,
15 images, no captions) and Permissions (as Camp Clothes Tailor: re-upload, conversion, donation points and
monetisation not allowed; modification, asset use, AI and forks ask me) saved. Left: mod version, the AI declaration
and the third-party content question (the user's), the main file, then Publish.

After publishing: add the id to `.claude/skills/bg3-mod-publish/registry.json` (`outfit-pack`) and a `nexus` entry
to the MCP layer if uploads go through it.

## Review questions

1. **Category.** Clothing (my pick; the pack is camp clothing). Equipment is where Camp Clothes Tailor sits.
2. **Tags.** Decided 2026-12-03: Body Type 1 and Body Type 3 (the user: tag Body Type 3, say on the page that only some
   outfits fit it, and that other body types are added if enough people ask). Race tags: the five Body Type 1 covers.
   "Armour" is the nearest slot tag; Nexus has no clothing tag.
3. **AI declaration.** Nexus requires it and moderates it. "AI Media" covers the cover, banner and icons; "AI-Generated
   Content" covers in-game assets (textures painted through the image model on Mosh Pit, Hello Owlie, Dragon Officer).
   The user's declaration, not mine.
   The user's text for "Describe how AI assisted you" (2026-12-04): "The meshes, fitting and rigging were built in
   Blender. An image model helped in three places: reference sheets while designing each outfit, the inventory icons,
   and some printed and painted texture details, all under my guidance."
4. **Gallery.** Decided 2026-12-03: each outfit's thumbnail and turnaround (14 pictures), after the cover.
5. **Which pak.** The mod.io live build, downloaded or taken from the Toolkit's Publish output after tomorrow's
   publish. Check its sha256 against what mod.io serves before uploading.

2026-12-04, after mod.io went public: the draft has its name, summary, Clothing, ten tags, the 2K description, the
cover, the banner and 15 gallery pictures; no file, version then still "1.0". The version was set to 1.0.0.29 in the General step (Save; the API showed it after a
reload), and the main file went up through the API (`POST /mod-files`, below) with the first-release changelog. The main file is zipped from the pak the
Toolkit uploaded to mod.io (`dist/published/OutfitPack-1.0.0.29-modio-6572657.pak`, checked byte for byte) as
`projects/outfit-pack/dist/nexus/djgLXXIIs-Outfit-Pack-1.0.0.29.zip` (153.6 MB). `bg3data.nexus upload` only adds a
version to an existing file, and the browser tool refuses uploads over 50 MB, so the first file went through
`POST /mod-files` (createModFile, Experimental) after the multipart upload. Left: the Generative AI declaration and
the third-party content question (the user's), then Publish (the user's).

2026-12-04: the 2K wording (the "2K textures" bullet, "They're the same items") pushed to the draft after the 2K pack passed in game (PATCH 204, re-read equal). The main file must be the 2K build from mod.io (1.0.0.29), not 1.0.0.26.

2026-12-04: a "Support" section closes the description, linking the user's Patreon (a tip jar, nothing paid), at the user's request. Nexus allows off-site donation links at the bottom of a page, in plain words (help article 77); `bg3-mod-publish` `references/patreon.md`. Pushed to the draft the same day ("Yes, push it"; PATCH 204, re-read matches the file).

2026-12-04: published by the user. Checked through the API: status published, version 1.0.0.29, tags include AI Assisted
and AI Media, 15 gallery images, file 137074 scan cleared. The Nexus link went into the Patreon and Ko-fi release posts
and the pack's line in the Patreon About and the pinned Ko-fi list the same day.
