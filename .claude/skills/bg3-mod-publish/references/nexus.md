# Nexus Mods

Spec: https://api.nexusmods.com/openapi.yaml (the docs page loads it). Server `https://api.nexusmods.com/v3`,
header `apikey: <NEXUS_API_KEY>`, key from `nexus.env`. A real `User-Agent` is sent by the MCP and the script.

## Two ids per mod
The page URL's number is the **game-scoped id** (25968 in `nexusmods.com/baldursgate3/mods/25968`). The v3
API also has its own long **id** (14920716412272 for the same mod); `/mods/{id}/...` routes want the long one,
`/games/{domain}/mods/{game_scoped_id}` the short one. `GET /team-mods` returns both.

## What the v3 spec allows (checked 2026-12-02)
- **List my mods:** `GET /team-mods` (`affiliation=owner|contributor`, `game_id`, `sort`). Marked Experimental.
- **Read:** `GET /games/{domain}/mods/{id}`, `GET /mods/{id}/files`.
- **Write:** `PATCH /mods/{id}` (details), `POST /mods/{id}/changelogs`, `PUT /mod-files/{id}`, `POST /mod-files`
  (a new file slot), `POST /mod-files/{id}/versions` (a new version of a file), dependency and requirement
  routes, bug-report replies.
- **Upload path:** `POST /uploads/multipart` -> `PUT` each part to its presigned URL -> `POST` the completion URL
  -> `POST /uploads/{id}/finalise` -> poll `GET /uploads/{id}` until `available` -> `POST /mod-files/{id}/versions`
  with `upload_id`. `python -m bg3data.nexus upload` does all of it; it is a dry run unless `--apply`.
- **Not in the API: creating a mod page.** There is no `POST /mods`. Use the browser (`browser-fallback.md`).
- **Comments: counts only** (checked 2026-12-05). `GET /team-mods?affiliation=owner&sort=last_comment` gives each
  mod's `comment_count`, `discussion_count` and `open_bug_count`, most recently commented first, with the list under
  `data.mods`. No route reads or answers a comment's text, and private messages aren't in the API either.
  Read comments on the page's Posts tab in the user's browser. Bug reports are the exception: `/mod-bugs` reads
  them and `/mod-bugs/{id}/replies` answers them.
- **Replying to a comment in the browser** (tested 2026-12-05): open the page with `?tab=posts`, click the comment's
  Reply (inside `li#comment-<id>`), click its `[contenteditable=true]` (a WysiBB editor) and `type`, pressing Enter
  twice between paragraphs. The hidden `textarea#add-comment-post-<id>` lags behind the typing, so set its value to
  the full text first, then Submit. Reload and read the `li` back.

## Upload a new version (the Outfit Pack, once its page exists)
1. The layer needs `"nexus": {"game": "baldursgate3", "mod": <game-scoped id>, "file": "<file id>"}`
   (`python -m bg3data.nexus status <layer>` prints the file ids).
2. Build the file the page asks for. Camp Clothes Tailor's main file (id 8212062, three versions) is the model
   for how this account packages a mod; read what it holds before choosing a layout for the pack.
3. Dry run: `python -m bg3data.nexus upload <layer> <zip> --version 1.0.0.N --changelog "..."`. Show it.
4. On the user's yes, rerun with `--apply`. The previous version is archived unless `--keep-old`.
5. Re-read with `publish_status.py --site nexus` and record the result.

**A file version's description is set only at upload.** The v3 API takes `description` only in
`CreateModFileVersionRequest`; `UpdateModFileRequest` has just `name`. `bg3data.nexus upload` sends no description
and has no option for one yet (a known gap), so a new version's file description comes out empty and can then be set
only in the browser: ask the user. Don't automate the Files editor's description box: it took typed text visually,
but its `edit-file` request still sent `"description": ""` (twice), and a third save met a Cloudflare challenge (403)
(Outfit Pack 1.0.0.33, 2026-12-11; `docs/validation.md`, "djgLXXII's Outfit Pack 1.0.0.31"). With no `layers.json`
entry for a mod, replacing `bg3data.nexus.nexus_entry` in the calling script runs the tool's dry run and upload
unchanged.

## Page text and settings
`bg3_nexus_page` drives a dedicated Edge window (CDP port 9223) the user signed in to once: `pull` writes
`nexus/page.toml` and `description.bbcode`, `diff` compares, `push` is a dry run unless `apply=True`.

## Assets the page takes
Thumbnail plus a header banner of **1300 x 372 px**, art kept generic (`docs/windows-workflow.md`, "Release on
Nexus Mods"). Strip metadata from both.

**A banner from a 3:2 cover painting:** scale the cover's subject to the band's height, place it on one side of a
1536 x 1024 canvas, leave the rest transparent and send the canvas as both image and mask (`tools/refpack_call.py
--mask`). The model repaints everything loosely, so paste the original pixels back over its copy, blending on a plain
solid feature (a stone pillar): a 70 px feather across the original's own edge detail left a ghost lamp post and a
doubled barrel. Then letter it with `tools/compose_pack_cover.py`, `--title_width` keeping the title off the subject.
The user liked the result (Outfit Pack, 2026-12-03; `projects/outfit-pack/publishing/modio-listing.md`, "Images").
Wider than 3:1 (the API's limit), widen each side in its own call: `references/patreon.md`, "Graphic sizes".

## What helps a page be found (checked 2026-12-03)
- Nexus's own advice: keywords in the title and summary, the right category, accurate tags, a good thumbnail
  (help.nexusmods.com article 136). The tag list is fixed per game: compatibility (Patch 8 Compatible, Release
  Version Compatible), Body Type 1-4, races, slots (Armour). There is no clothing, transmog or Script Extender tag.
- Endorsement rate (endorsements / unique downloads) on the user's four mods was 2.8-5.0%: normal. Their gap was reach.
- `POST /v3/mods/search` answers market questions. Of the top 2,000 BG3 mods by endorsements, 151 have a mod.io
  page by the same author and name, usually updated within two months of each other; the mod.io copy had more
  downloads in 105 of them (median 2.5x). Only 13% of those cross-posts need something off-site, against 21% of the
  top 2,000: authors cross-post for reach, while Script Extender mods stay Nexus-only.
- The search body's shape (found from the 422s, which name an unknown field): `{"query": "dye", "filters":
  {"games": ["baldursgate3"]}, "pagination": {"type": "cursor", "page_size": 50, "cursor": <meta.next_cursor>}}`.
  Leave `cursor` out on the first page (null is refused). Results come by endorsements, with `meta.total_count`; a
  dye search gave 154 BG3 results over four pages [measured, 2026-12-05].
- One page per mod. Nexus discourages a new page per update and splitting one mod across pages (its 2024
  Donation Points post), so the pack is one page with one main file, updated in place.

## Traps
- Tags are not in the API (`EditModRequest` has only `summary` and `description`). Edit them in the browser at
  `/games/baldursgate3/mods/<id>/edit/general`: type in the Tags combobox, Enter adds, Save. Tested 2026-12-03 on 25968.
  The list is fixed (Patch 8 Compatible, Release Version Compatible, Body Type 1-4, race tags; no clothing,
  transmog or Script Extender tag). Nexus moderation sets the AI tags; the user can't remove them.
- Nexus descriptions are BBCode, not Markdown (`##`, backticks and `**` show raw). Convert before pushing; a
  Markdown page was found live on 23291 and fixed 2026-12-03.
- A new Nexus file may be held by their moderation checks; say so instead of promising it is live.
- Nexus marks endpoints Experimental; if a route 404s, re-read the spec before assuming a key problem.
- The `v1` API's `/users/validate.json` returns the account's email; do not repeat it.

## A new mod's first file (tested 2026-12-04, Outfit Pack draft 27167)
`bg3data.nexus upload` only adds a version to an existing file. For the first one: `bg3data.nexus._upload(zip)`
(multipart: `POST /uploads/multipart`, PUT the parts, complete, `POST /uploads/{id}/finalise`, poll until `available`),
then `POST /mod-files` (createModFile, Experimental) with `upload_id`, `mod_id` (the long id, as a string), `name`
(50 chars, `[a-zA-Z0-9 _'().-]`), `version`, `description` (255), `file_category` `main`,
`primary_mod_manager_download` true, `update_mod_version` true. It answered 201 with the file version's id and
game-scoped id (137074); `GET /mod-files/{file id}/versions` shows size, `is_primary` and `security_scan_status`
("unverified" at first). The changelog: `POST /mods/{long id}/changelogs` `{version, changelog}`. A 153.6 MB zip took
three 50 MiB parts. Works on an unpublished draft. The editor's mod version field saves with General's Save, though
`GET /mods/{id}` kept the old version until the file set it.
