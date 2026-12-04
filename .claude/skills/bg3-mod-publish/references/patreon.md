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
| Posts | Create post -> Post, `/<user>/posts/<id>/edit` | autosaves a draft ("Saved"); Next -> publish |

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
