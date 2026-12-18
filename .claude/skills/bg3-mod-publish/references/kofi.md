# Ko-fi: one-off tips

The user's page: https://ko-fi.com/djglxxii (set up 2026-12-04). What is on it, and the text, lives in
`docs/kofi-page.md`. Ko-fi is there because Patreon has no one-time donation; Patreon stays the place for release
posts. Same rules as Patreon: a tip buys nothing, every mod and post stays free and public.

## No API

Ko-fi's only integration is an outgoing webhook (a POST to your server for each tip, subscription or shop order).
Nothing reads or writes the page, so every change goes through the user's Edge with `browsermcp`.

## The editors (tested 2026-12-04)

- **Profile:** `/settings?tab=profile`. Fields: `#DisplayName` (40), `#BioText` ("About you", **900 characters at
  most**), `#Website` (80), "What do you do?" (`select[name=ContentTags]`, a hidden multi-select behind the Chosen
  plugin). There is no Save button: each field's `onchange` submits `#editForm` to `/settings/UpdateProfile`. After
  `fill`, dispatch a `change` event (`$('#X').trigger('change')` or `dispatchEvent`) and reload to check. A too-long
  bio shows "Cannot be longer than 900 characters." For the tags: set `option.selected`, then
  `$(select).trigger('chosen:updated'); $('#editForm').submit()`.
- **`fill` keeps `\n` as a newline** in a textarea, so a multi-line text can go in one `fill`.
- **Links on the page:** the bio is plain text (no autolinks) and the Website line renders as plain text too, so
  neither makes a clickable link. Use **social links**: the "Your social links..." text opens `#socialLinksModal`;
  `#addSocialLinkButton` adds a row (`input[name=AdditionalUrls]`, 100 characters); Save
  (`#socialLinksModal input[value=Save]`) posts to `/Manage/SetSocialLinks`. They render as real `<a>` elements.
  Platforms Ko-fi doesn't know (mod.io, Nexus, Patreon) go in a "•••" menu under the bio as shortened URLs. A social
  link with the same URL as the Website is hidden. Tested 2026-12-04.
- **Page:** `/settings?tab=page`. Colour: "Choose custom color" -> hex textbox -> Save. Toggles for the coffee
  counter, leaderboard, sales count; comment permission.
- **Payment:** `/settings?tab=payment`. PayPal/Stripe connect (the user's), currency, tip mode (coffee or simple tip),
  suggested amounts (`#enableSuggestedAmount`, then `#chooseTipAmountInput1..3`), `#minimumPrice`,
  `#ddlCtaWording` (Tip/Donate), `#setAutoReplyMessageTextArea` (thank-you, 4000). Each saves on change through
  `/api/settings/...`; trigger jQuery `change` after `fill`.
- **Cover:** the page's "Cover" button opens a dropzone ("1200 x 400, 3:1, under 8 MB"). The page has three file
  inputs and two go to the gallery uploader; target the cover's own: `document.querySelector('.cover-dropzone')
  .dropzone.hiddenFileInput`, give it an id, then `upload "#thatId" "C:/path/file.jpg"` (forward slashes). It posts
  to `/Buttons/SaveCoverImage` and closes the dialog. The page crops the cover a little at top and bottom.
- **Posts:** Create -> Blog post (`/blog/editor`, headings and links) or a quick update (plain text). **The editor
  refuses until a payment method is connected.** The blog editor is Froala: fill the "Title" textbox, then set the
  body in one go with `FroalaEditor.INSTANCES[0].html.set(...)` and `events.trigger('contentChanged')` (pass the HTML
  in a JS template literal with single-quoted attributes, so the eval line needs no escaped double quotes). `<h3>`,
  `<ul>` and links survive. Publish -> "Publish now" -> confirm "Publish it!"; the post lands at
  `/post/<slug>-<id>`. Pin it from the page feed: the item's "Pin to top" link (`a.js-pin-feed-item`). Tested
  2026-12-04 ("What's on this page", then the seven outfit posts).
- **Pictures in a post** (tested 2026-12-04):
  - The **cover goes in "Featured image"** (`upload "#featuredImage" ...`), not in the text: Ko-fi shows the
    featured image at the top of the post and on the feed card, so a cover in the text appears twice.
  - **The turnaround goes in the text**: the in-game one, both body types when there are two (as on Patreon,
    `references/patreon.md`). To swap it in a published post (2026-12-06): open `/blog/editor/<slug>?mode=edit`,
    upload as below, replace the `<img>` in `FroalaEditor.INSTANCES[0].html.get()` with the new link(s), `html.set`,
    trigger `contentChanged`, then "Update and view post"; reopen the editor to check the saved HTML.
    The editor's Insert Image takes one picture, then breaks (a Froala script
    error, `e.addClass is not a function`; no limit message). Upload through the same endpoint instead: add a hidden
    `<input type=file id=kfT>`, `upload "#kfT" ...`, then in an async eval `POST /api/media/post-embedded-image/upload`
    with FormData `file`; it answers `{"link": ...}`. Put `<img src=link class='fr-fic fr-dib'>` in the HTML passed
    to `html.set`.
  - Tags: fill "Tags" with `BG3` and don't press Enter (Enter submits the form and opens "Publish now?").
  - Publish -> "Publish now" -> "Publish it!". The first click saves a draft and reloads the editor at
    `/blog/editor/<slug>?mode=edit`; the body survives the reload.
  - The post body renders inside an iframe, so read the published page with a screenshot, not `innerText`.
  - For a new release post, take the text from `docs/patreon-posts.md` and turn it into HTML: paragraphs, the item
    list as `<ul>` with bold names, and links as `<a>`. Write `"` as `&quot;` and keep the attributes in single
    quotes, so the eval line needs no escaping.

## At each release

**Every release post goes on both Patreon and Ko-fi** (the user, 2026-12-04: "Yes, post on both"). Same rule for
what gets a post (`references/patreon.md`: a new mod or a content update, never a bug fix), same text and pictures,
published in the same go-live step; the user's yes to go live covers both. On Ko-fi: a blog post, public, the cover
at the top through "Insert Image" and the turnaround in the text, as on Patreon. Record both URLs in the release
record. Same order as on Patreon: the new outfit's post goes up last, after refit posts, so it sits at the top of the page (`references/patreon.md`, the user 2026-12-18). Also add the mod's line to the pinned Ko-fi post's list, as with the Patreon About (`docs/kofi-page.md`).
