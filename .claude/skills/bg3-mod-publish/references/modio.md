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
