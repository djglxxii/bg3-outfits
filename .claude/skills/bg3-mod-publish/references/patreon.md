# Patreon

The user's page: https://www.patreon.com/c/djgLXXII (set up 2026-12-04). Its text, tier and graphics are in
`docs/patreon-page.md`, the images in `docs/patreon/`.

## What a BG3 Patreon may offer (checked 2026-12-04)

- **Larian's [BG3 Fan Content Terms](https://baldursgate3.game/bg3-fan-content-terms/)** (31 July 2025) allow pay
  only as the Wizards of the Coast **[Fan Content Policy](https://company.wizards.com/en/legal/fancontentpolicy)**
  does: fan content must be free to everyone ("You can't require payments, surveys, downloads, subscriptions"), and
  donations on sites like Patreon are fine if they don't affect access. Mods count as fan content.
- **Nexus's [Donation Options & Guidelines](https://help.nexusmods.com/article/77-donation-options-guidelines)**
  allow a Patreon link on profile and mod pages, but ban paid files, early or beta access for donors, commissions,
  hinting that donations buy development, and linking to pages that do any of it. Breaking that risks the Nexus pages.
- So the page is a **tip jar**: every mod, update, preview and post is free and public. No early access, no
  member-only posts or polls, no paid requests. Thank-you perks only (a name in a supporters list).
- The About text carries Wizards' notice: "... is unofficial Fan Content permitted under the Fan Content Policy. Not
  approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the
  Coast LLC."
- mod.io's rules on donation links: not checked yet.

## The editor (tested 2026-12-04 in the user's Edge, `browsermcp`)

| Job | Where | Saves with |
| --- | --- | --- |
| Name, tagline, About, profile photo | Page manager, `/edit/about` (rich text) | "Save changes" |
| Cover photo, theme colour, layout | `/customize?step=settings` (Edit page -> Page details) | **Publish** in that editor, nothing else |
| Tiers | `/membership/new`, `/membership/<id>` | Save |
| Posts | Create post -> Post, `/<user>/posts/<id>/edit` | autosaves a draft ("Saved"); Next (preview) -> Publish; it goes public at once, even before the page launches (tested 2026-12-04, six posts) |

- **Theme colour:** the "Brand color" box under Theme color is read-only; click it to open the "Color picker"
  dialog, type the hex in that dialog's own box, then press Escape: the colour applies on close (Enter and Tab
  don't), then Publish. Set to #CE84A2 on 2026-12-04.
- **The layout editor's Publish only saves the layout.** On 2026-12-04 it put the cover live and the dashboard still
  read "Publish your page" (2 of 5). Clicking it is still outward-facing: the user's word first.
- **About is rich text:** Markdown shows raw (`[mod.io](...)` became a link with `)` in it). Type plain lines,
  `press Enter` between paragraphs, bare URLs.
- **Tier benefits:** "Add benefit" -> "Browse recommended benefits". "General Support" marks a tier as pure support,
  which sets members' sales tax: use it on a tip tier. "Member shout-out" covers a supporters list. Skip early access,
  exclusive content, voting, work in progress, fan requests and commissions (the rules above).
- **Uploads:** `upload "input[type=file] >> nth=N" "C:\\path\\file"` (backslashes doubled in the quoted path). Find N
  by walking up from each input to its section's text. The cover opens an "Edit cover photo" dialog (Save there, then
  Publish). Posts: the image input with `accept` image/* only; the first image becomes the post's thumbnail.
- Patreon's tours ("Explore new layouts", "Custom thumbnails") cover the page: `press Escape` or click their OK first.
- Screenshots of Patreon pages sometimes take over 5 s; read with `get text` or `eval` instead.

## Graphic sizes

| Graphic | Asked for | Stored as |
| --- | --- | --- |
| Cover | at least 2500 x 625, 4:1; phones crop to 2.5:1 around the centre | 1920 x 480 |
| Profile photo | square, at least 1024 x 1024; a round crop over the cover's lower left | 1080 x 1080 |
| Tier image | 460 x 200 (we sent 920 x 400) | 400 x 174 |
| Post image | any; we sent 1536 x 1024 | 1080 x 720, thumbnail 360 x 240 |

Keep the cover's lower left quiet (the profile photo sits on it, about 17-25% across) and its subject in the
middle 2.5:1. The image API makes 3:1 at most: for a 4:1 cover, make 2400 x 800, then widen each side separately
(1600 x 800 canvases, the original's outer half on one side, transparent on the other, sent as image and mask) and
join the new 400 px strips back, blending the model's copy of the overlap into the original over 260 px on calm
ground and sky. The seams didn't show at full size (2026-12-04).

## Style options first

For art that isn't an outfit picture, offer the user a few styles before the finals: one scene, four prompts that
differ only in the style paragraph, `--quality=medium`, run in parallel (2400 x 800 cost $0.044 each), shown as one
contact sheet at the target crop. On 2026-12-04 the user picked pixel art (16-bit, late-1990s RPG) from cut paper,
cyanotype blueprint, risograph and pixel art. The finals then pass the chosen option back as the first image ("in
exactly the style of the first image"), which kept the style across three pictures.

## A post for every mod that goes live (the user, 2026-12-04)

"When I make a mod go live I want a post made on Patreon with information on the new mod, links, etc." So going
live has one more step: once `publish_status.py` shows the mod live and public, publish a Patreon post about it.

- **When: only for a meaningful content addition or update** (the user, 2026-12-04: "only make a post if there is a
  meaningful content addition or update"):
  - a new mod going live (an outfit, or the Outfit Pack itself);
  - an outfit gaining a body type, or other new content;
  - an Outfit Pack update that carries one of those (a new outfit, a body type).
  One post covers an outfit's change and the pack update that carries it. **No post for a minor bug fix**, on an
  outfit or on the pack. The short update template below is for content updates.
- **The new outfit's post goes up last** (the user, 2026-12-18: "I want the new outfit to be at the top of the page"). When one go-live has several posts (a refit's body type, a pack update, a new outfit), publish the refit and other posts first and the new outfit's post last, on Patreon and on Ko-fi alike, so the newest outfit sits at the top of each page.
- **Also add the mod to the About text's running list** (the user, 2026-12-04), as a bullet in its group:
  `<linked name>: one line. Body types.`; the list is in `docs/patreon-page.md`. The About is the first thing a
  visitor sees (two lines, then a click opens all of it); posts slide down the page as new ones go up.
- **Formatting the About** (the user found plain paragraphs "all crammed together", 2026-12-04): consecutive
  paragraphs render with no gap, so use the editor's structure. Header 3 from the "Paragraph style dropdown"; the
  bulleted list is the toolbar button `button:has(svg[data-tag=IconEditorUnorderedList])` (the toolbar buttons have
  no labels); Enter on an empty bullet leaves the list. Typed URLs stay plain text there, so link each mod's name:
  select it (a DOM Range set with `eval`), click `button:has(svg[data-tag=IconEditorLink])`, fill "Link URL or email
  address", Save (exact name), then "Save changes". Linking drops bold from that text, and bold can't be re-applied.
- **Who says yes:** show the post's text and picture together with the go-live step; the user's yes to go live covers
  the post. If the mod isn't live and public yet, save the post as a draft and say so.
- **Text:** from the mod's listing (its summary, items and bodies), through `human-prose`. No colour names for dyeable
  items, no mention of AI art, nothing paid or member-only.
- **Picture:** the mod's cover (the mod.io thumbnail), stripped of metadata; it becomes the post's thumbnail too.
- **One gallery picture only.** With two or more, Patreon shows them side by side in tall cells and fills the
  bands around a 16:9 picture with a gradient from its colours (brown behind the gold-framed covers). One 16:9
  picture fills the frame exactly (728 x 410). Put the turnaround inside the text after the first paragraph: put the
  caret at the end of that paragraph, "Click to add below" -> Image, `upload "input[type=file] >> nth=-1" <path>`.
  **The turnaround is the in-game one** (`projects/<outfit>/publishing/ingame-<date>/<prefix>-turnaround.jpg`, made
  with `tools/ingame_photo`), never a generated T-pose (2026-12-06, after Nexus players called the generated ones
  fake). An outfit that fits Body Type 3 gets both, Body Type 1 first: insert the Body Type 3 picture, then put the
  caret back at the end of the first paragraph and insert Body Type 1, which lands above it. To swap a picture in a
  published post: click its `figure div[role=button]`, press Delete, insert the new one as above, Next -> Update.
  An upload can take over 10 s; read the image count before the next step.
  To take a picture out of an existing post's gallery, click its visible "button to dismiss media" (the hidden
  duplicate makes the role selector ambiguous; click the visible one with `eval`). Then Next -> Update.
- **Settings:** Free access (everyone), comments from anyone with access. Add it to a "Releases" collection if the
  user has made one.
- **Record** the post's URL in the listing's release record.
- **Tags:** type each tag, wait for the box to take it, then Enter; typed quickly, two tags merged into one
  ("camp clothesBG3"), and Ctrl+A in the empty box selects the chips, so Backspace deletes the last tag (2026-12-04).

Template (fill the angle brackets; drop lines that don't apply):

> **Title:** <Mod name> is out
>
> <One or two sentences: what it is, from the listing's summary.>
>
> What's in it:
> <Item name>: <what it is> (<slot>)
> <one line per item>
>
> <Bodies and races it fits. For outfits: "If you want another body type, ask in the comments here or in the mod.io
> Discussion. If enough people ask for one, I'll add it.">
>
> <For an outfit: "It's also in djgLXXII's Outfit Pack, with all my other outfits.">
>
> Get it free:
> mod.io: <mod page URL> (or search "<Mod name>" in the game's Mod Manager)
> <Nexus: URL, for the Outfit Pack only>
>
> <Requirements: "No Script Extender and no other mods needed." or what it needs.>

Content update template, for an outfit's new body type and the pack update carrying it (the picture is the outfit
on the new body, or the pack's cover):

> **Title:** <Outfit name> now fits <Body Type N> (or: Outfit Pack update: <what's new>)
>
> <What changed and why it matters to a player, from the release note: a new outfit, a body type added, a fix.>
>
> <If an outfit was added or changed: its name and one line on it, with a link to its own post or mod.io page.>
>
> It's in djgLXXII's Outfit Pack too. Update in the game's Mod Manager (mod.io) or, for the pack, from Nexus:
> <Nexus URL>. Use the pack or the separate outfits, not both.
