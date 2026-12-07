# Driving the user's browser

Use it only where no API route exists: creating a Nexus draft page, and any page setting the API lacks.
Tool: `mcp__browsermcp__browser` (the Browser MCP extension in the user's Edge; deferred, load it with
ToolSearch). It acts in the user's real, signed-in tab.

## Tested 2026-12-02 (read-only walk)
1. `tab list`, then `tab select <id>` (a tab the user already has open; `goto` needs one first).
2. The signed-in header has an **Upload** button (`find "Upload"`). It opens a dialog "Upload content" with
   **Upload mod**, Upload image, Upload video.
3. **Upload mod** opens the dialog **"Create your draft mod page"**: *Mod Name*, *Short description*
   (350 characters or less), *Game* (combobox), *Category* (combobox). **Create draft** stays disabled until
   all four are filled. The dialog says details can be edited before publishing and after.
4. Cancel closed it; nothing was created.

## Tested 2026-12-03: the Outfit Pack draft (mod 27167), end to end short of Publish
1. If `tab list` shows none, `tab new <url>`. "No browser is connected" means the extension dropped: ask the user to
   reconnect it in Edge, then retry.
2. Upload -> **Upload mod** (`find "Upload mod"`, click its ref) -> fill *Mod Name* and *Short description* with
   `fill`, type into *Category* and press Enter. The counter under the summary shows characters **left**, not used.
   **Create draft** lands on `/games/baldursgate3/mods/<id>/edit/general` and the page is `not_published`
   (`publish_status.py --site nexus`). The editor shows an "Unpublished" badge and Save / Publish buttons.
3. The edit pages often load with "Failed to fetch mod settings (403)": `reload` fixes it.
4. **General:** send the description through the API (`PATCH /v3/mods/{long id}`; the long id is
   `data.mods[].mod.id` in `GET /team-mods`), then reload. Language and Tags are comboboxes: click, `press
   Control+a`, `type`, check the options with `eval "() => [...document.querySelectorAll('[role=option]')].map(e=>e.textContent)"`,
   Enter takes the first (`ArrowDown` first when the wanted one is second: "Armour" comes after "Armour & Shields").
   Click **Save** (`getByRole('button', { name: 'Save', exact: true })`); "Mod saved successfully." confirms.
5. **Media:** `upload <ref of "Add image">` for the header opens a cropper: click **Confirm** (an exact 1300 x 372
   image needs no crop). `upload <ref of "Add image(s)"> <path> <path> ...` takes several files at once; the first
   becomes the thumbnail. The gallery sorts by upload time, so files sent together can land a second apart in the
   wrong order: check after a reload, then **drag** a card (`drag <li source> <li target>`, cards are
   `li:has(img[src*='<file id>'])`) and Save. Check the order with a contact sheet of the thumbnails
   (`staticdelivery.nexusmods.com/mods/3474/images/thumbnails/<id>/<file>`), since screenshots of this editor time out.
   **Replacing images (tested 2026-12-04, Outfit Pack rename):** the header's unnamed button next to "Header" opens a
   menu with only **Delete** (menuitem, then a "Delete header image" dialog); then "Add image" appears, `upload` to it
   and **Confirm**: the header saves at once. A new thumbnail: `upload` it to "Add image(s)" (it lands last), `drag` its
   card onto the first card, **Save**, reload to check, then delete the old card ("Delete image" in its `li`, confirm).
   **Reordering (2026-12-06, Outfit Pack turnarounds):** the grid is three cards wide and scrolls inside the page.
   `drag` is reliable only upward over a short distance (the dragged card takes the target's place); long or downward
   drags landed in the wrong place because the page scrolls mid-drag. To move a card down, drag each card that belongs
   before it up onto it instead. Scroll the cards into view first (`eval` `scrollIntoView({block:'center'})`): the
   sticky header blocks cards near the top. Read the order after every move (`li img` srcs), Save, reload, check.
   Delete: each card's `button[aria-label="Delete image"]`, then the dialog's Delete; it saves at once. Images other
   users add (when "Allow users to add images" is on) are a separate list below; leave them alone.
   The mod's name is the General step's `#mod-name` field (then Save, `.first()`: two Save buttons); the API can't rename.
6. **Requirements:** nothing to set until a file exists. **Permissions:** "Import permissions" is not built
   ("coming soon"); pick each by hand ("Pick your own", then each "Change ... permission" menu), then Save.
7. Left for the user: mod version (required), the Generative AI declaration (required), the third-party content
   question and credits, the main file, Publish.

## How to work
- Prefer `find "<text>"` and `snapshot -i` over screenshots (a screenshot timed out at 5 s once). Refs change
  after every navigation; re-find them.
- Click by text or role (`getByRole('button', { name: 'Cancel' })`); read the result before the next step.
- A step that fails stops the batch; read the page, do not retry blindly.

## What stays with the user
- Any CAPTCHA, Cloudflare check or sign-in.
- Accepting Nexus's terms and the permission, adult-content and AI-use declarations: show each and wait.
- **Publishing.** Fill and save a draft only after the name, summary, category and text were shown and
  approved; stop before Publish and say exactly what is filled in.
- Entering a password, token or key into a page. Never.

## Not yet tested
The Files step's own uploader: `browsermcp`'s `upload` refuses files over 50 MB ("Cannot set buffer larger than
50Mb"), so a pak zip goes through the API instead (`references/nexus.md`, first file). The Publish control. Image captions: each card has an unlabeled button that may hold them; not tried.
