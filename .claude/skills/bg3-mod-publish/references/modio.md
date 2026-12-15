# mod.io

BG3 is game 6715. The API lives on `https://g-6715.modapi.io/v1` (`api.mod.io` answers 404 "deprecated"), and a
real `User-Agent` is required (Cloudflare 1010 otherwise). Facts verified by the bg3-data MCP 2026-10-07.

## Two credentials
- `MODIO_API_KEY`: read-only, per game. Passed as `?api_key=`. Enough to list and read.
- `MODIO_ACCESS_TOKEN`: the user's own OAuth token (a long JWE string). Required for every write and for `/me`,
  sent as `Authorization: Bearer`. Saved 2026-12-02; `GET /me` returned `djgLXXII` (id 62284301). Its
  lifetime and write scope are unconfirmed. It was pasted into chat once, so the user can revoke it on
  mod.io and replace the one line in `modio.env`.

## What the API can do (update only)
Through `bg3_modio` or `python -m bg3data.modio <cmd> <layer>`, each a dry run unless `apply=True` / `--apply`:
`status`, `comments`, `edit` (name, summary, description, visible), `tags`, `deps`, `logo`, `reply`, `golive`.

**It cannot create a mod or upload its file.** BG3's settings (`submission_option 0`) accept files only from the
Toolkit. The user runs Publish; the cycle, the pak audit and the profile raise are in the outfit skill's
`references/release.md` §3. After a Publish, the API is how the page is finished: text, tags, logo, dependencies.

## Routine after a Toolkit publish
1. Record the `PublishHandle` from the workspace's `meta.lsx` (the mod.io id). Do not wait on `status`; it once
   hung 30 minutes. Read the id and version from `publish_status.py` instead.
2. Write or revise the listing from `docs/modio-listing-template.md` (`human-prose` skill).
3. Dry-run `edit`, `tags`, `logo`; show the output; apply on the user's yes.
4. `golive` only when the user asks.
5. Add the id to `registry.json`; note it in `docs/validation.md`.

## Facts from the first listing (2026-12-02)
24 mods under the account, all visible. The outfit mods' newest versions match what `docs/validation.md` records.
Per-mod tools need a `layers.json` entry first (see SKILL.md).

## A new page finished by the API (tested 2026-12-04, Outfit Pack 6572657)
- **What the Toolkit's Publish leaves:** a hidden page (`visible 0`, `status 0`) with the name and summary from
  `meta.lsx` and the pak's `mod_publish_logo.png` as the logo; no description, no tags, no live file (`modfile` null),
  and the file's changelog "Initial release.". Find it with `GET /me/mods` (token, no platform header), newest first.
- **Description:** `PUT /games/6715/mods/{id}` with the HTML minus its comment; read back identical.
- **A change to every live page (tested 2026-12-05, the "Made as a full costume" bullet on eight pages):** read each
  live description first and compare it with the committed HTML, whitespace ignored. Push the local file only where
  they match; where they don't (Derethee live is still the 1.0 text; Aerobics and Y2K live lack the appearance
  credits line), make the change inside the live text, so nothing unreleased goes out with it.
- **Tags:** `POST /tags` with all eleven at once, as form field `tags` repeated (`data={"tags": [...]}`, as
  `bg3data.modio.tags` sends). `tags[]` answered HTTP 500 (Outfit Pack 1.0.0.33, 2026-12-11).
- **File:** `PUT /games/6715/mods/{id}/files/{file id}` with `changelog` and `active=true` sets the release note and
  makes it the live file, even with the virus scan still pending. It also moves the mod's `status` from 0 to 1
  (accepted), the "live but private" state; `visible` stays 0 and the public API answers 403 "could not be found".
  Tell the user before doing it on a page they want kept as a draft.
- **Gallery:** `POST /media` with one file field `images` = a zip named `images.zip`; it took seven 1920x1080 PNGs
  (15.7 MB) and mod.io kept the zip's order, renaming each to the lower-case first 30 characters. Number the names. To replace a gallery, `DELETE /media` with `images[]` = the stored filenames first (tested 2026-12-04).
- **A web-editor save wipes API tags.** Minutes after the tags went on, they were gone and the description came back
  re-indented (text unchanged): an edit form opened before the API writes and saved after. Tell the user to reload
  the edit page before saving there, and re-read the tags after any web edit.
- `publish_status.py` flags a hidden page's registry id as "not in the live list"; expected until it is public.
- **Reply to a comment (tested 2026-12-14, Harlequin 6586926):** `POST /games/6715/mods/{id}/comments` with `content`
  and `reply_id` (form-encoded, access token) returned 201 and the new comment, posted as `djgLXXII`.
