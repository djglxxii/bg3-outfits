---
name: bg3-mod-publish
description: >-
  Publish and update the user's Baldur's Gate 3 mods on mod.io and Nexus Mods through their APIs, the
  bg3-data MCP and, where no API exists, the user's own browser: list what is published, read a mod's
  live page, upload a new Nexus file version with its changelog, edit a mod.io listing (name, summary,
  description, tags, dependencies, logo), reply to comments, set a mod live, create a Nexus draft page.
  Covers where the keys live, which route does which job, what is tested and what is not, and the stop
  points that stay with the user. Use it whenever the user asks to publish, release, upload, update,
  list or check a mod on mod.io or Nexus, to automate the release page, or to compare versions across
  the two sites, even if they don't name an API. Also covers the user's Patreon page (what a BG3 Patreon may
  offer under Larian's, Wizards' and Nexus's rules, the page editor, tiers, posts and graphic sizes): use it
  whenever the user mentions Patreon, Ko-fi, tips, donations, tiers or supporters.
---

# Publishing mods to mod.io and Nexus Mods

The user wants releases to run without clicking through the sites. This skill says which route does each
job, how to run it, and where it stops. The outfit skill's `references/release.md` covers the Toolkit
cycle that produces the pak; this skill starts when a pak is ready to ship or a live page needs a change.

## Rules that never bend

- **Nothing goes out without the user's word for that mod and version.** Creating a draft, uploading a
  file, editing a live page, replying to a comment and setting a mod live are each outward-facing. Every
  write tool here is a dry run until `apply` is on; show the dry run first, then apply only on a yes.
- **Keys stay in `~/.config/bg3-data-mcp/`** (`modio.env`: `MODIO_API_KEY`, `MODIO_ACCESS_TOKEN`;
  `nexus.env`: `NEXUS_API_KEY`). Never print them, put them in a URL you show, a commit, a doc or a
  memory. A key the user pastes into chat goes into those files at once; tell them it is now in the
  transcript and can be revoked on the site. Redact keys in any error text you quote.
- **Only the Outfit Pack goes to Nexus**; single outfits stay on mod.io (the user, 2026-12-01).
- **Every outfit build that goes live gets its pieces written into the made-before table, unasked** (the user,
  2026-12-12): after `outfit.py pack-release`, follow the outfit skill's `references/made-before.md`, "Filling the
  table after a release". `python outfit.py made-before` lists what is owed.
- **A new mod or a content update (a new body type, a new outfit in the pack) gets a Patreon post; a bug fix doesn't**
  (the user, 2026-12-04): shown with the go-live step,
  published once the mod is live and public (`references/patreon.md`). **The same post goes on Ko-fi** in the same
  step (the user, 2026-12-04: "post on both"; `references/kofi.md`).
- **Patreon is a tip jar.** Mods, updates and posts stay free and public: no early access, no paid or member-only
  content (Wizards' Fan Content Policy, which Larian's terms adopt, and Nexus's donation rules; `references/patreon.md`).
- **mod.io files come only from Larian's Toolkit**, creation included. The API edits what surrounds a file.
- **Only CC0 textures in a pak, and every image stripped of metadata** (`python outfit.py strip-metadata`)
  before it ships or is uploaded. Never describe art as AI-generated in public text.
- **Public text** (listings, changelogs, summaries) is written with the `human-prose` skill, from
  `docs/modio-listing-template.md`.
- Commit only when asked. Record each release in `docs/validation.md` and `registry.json`.

## Which route does the job

| Job | Route | Status |
| --- | --- | --- |
| List both accounts' mods, versions, downloads | `scripts/publish_status.py` | tested 2026-12-02 |
| Read one mod.io mod (profile, live file, tags, comments) | `bg3_modio` `status` / `comments` | per MCP docs; `status` once hung 30 min |
| Edit a mod.io listing, tags, dependencies, logo; reply; go live | `bg3_modio` (dry run; `apply=True`) | tags tested 2026-12-04 (add and remove, seven pages); description (`PUT /games/6715/mods/{id}`) tested 2026-12-04 on Dragon Officer, the rest of the text came back unchanged; a new page's description, tags, file changelog, live file and gallery (`POST /media` images.zip) tested 2026-12-04 on the Outfit Pack (`references/modio.md`); other writes untested |
| Upload a mod.io file, or create a mod.io mod | Larian Toolkit, run by the user | existing cycle, `release.md` §3 |
| Read one Nexus mod page and its files | `python -m bg3data.nexus status <layer>` | per MCP docs |
| Upload a new Nexus file version + changelog | `python -m bg3data.nexus upload` (dry run; `--apply`) | **untested** |
| A new Nexus mod's first file + changelog | multipart upload, `POST /mod-files`, `POST /mods/{id}/changelogs` (`references/nexus.md`) | tested 2026-12-04 (Outfit Pack draft) |
| Edit a Nexus page's summary or description | `PATCH /v3/mods/{long id}` (`summary`, `description`) | tested 2026-12-03 (live and draft) |
| Edit a Nexus page's tags, media, permissions | the user's Edge through `browsermcp` (no API) | tested 2026-12-03 |
| Edit a Nexus page's text, version, requirements | `bg3_nexus_page` pull / diff / push (Edge, CDP 9223) | per MCP docs |
| Create a new Nexus mod page | the user's Edge through `browsermcp` | tested 2026-12-03 (Outfit Pack draft 27167) |
| Search all Nexus mods (market checks) | `POST /v3/mods/search` (filters, sort, page or cursor) | tested 2026-12-03 |
| Patreon page text, tiers, posts, cover | the user's Edge through `browsermcp` (`references/patreon.md`) | tested 2026-12-04 |
| Patreon post for a new mod or a content update (not bug fixes) | the user's Edge, from the template in `references/patreon.md` | rule 2026-12-04; draft and publish tested 2026-12-04 |
| Ko-fi page (one-off tips): profile, cover, colour, tip settings, posts | the user's Edge through `browsermcp` (no API; `references/kofi.md`) | settings, post and pin tested 2026-12-04 |

Details: `references/nexus.md`, `references/modio.md`, `references/browser-fallback.md`, `references/patreon.md`, `references/kofi.md`. The per-release
checklist is `references/update-checklist.md`.

## Quick start

```powershell
python .claude/skills/bg3-mod-publish/scripts/publish_status.py            # both sites + registry check
python .claude/skills/bg3-mod-publish/scripts/publish_status.py --site nexus --json
```

`registry.json` maps each project slug to its mod.io id and its Nexus id (null when unpublished). The
script flags a registry id that has vanished and an "Outfit" mod on mod.io that the registry lacks. Update
the registry in the same step as a release.

## The MCP needs a layer per mod

`bg3_modio` and `bg3_nexus_page` and `bg3data.nexus` find a mod through `C:\src\bg3-data-mcp\layers.json`
(`"modio": {"game": 6715, "mod": <id>}`, `"nexus": {"game": "baldursgate3", "mod": <id>, "file": "<file id>"}`).
On 2026-12-02 that file lists only `bountyboard` and `derethee`, with neither entry. It is the user's MCP
config, outside this repo: propose the entry, and add it only on their yes.

## Tested and not tested (2026-12-02, updated 2026-12-03)

- **Tested:** both read keys; `GET /me` with the mod.io token (user `djgLXXII`, id 62284301);
  `GET /v3/team-mods` on Nexus (4 mods); the Nexus draft dialog opened and cancelled in the user's Edge.
  **2026-12-03:** `PATCH /v3/mods/{long id}` with `{"description": <BBCode>}` returned 204 on Randomized Disguise
  Self (23291); a re-read showed the new text, tags unchanged. Send plain newlines and real backslashes: the
  server stores them in the editor's encoding (`<br />`, `&#92;`).
  The same route took `summary` and `description` together on Camp Clothes Tailor and on the unpublished Outfit
  Pack draft. Creating a Nexus draft and filling its General, Media and Permissions steps in the browser passed
  (`references/browser-fallback.md`).
- **Tested 2026-12-04:** mod.io tag writes with the access token: `POST` and `DELETE /tags` on seven outfit pages,
  each re-read after (`bg3data.modio.tags` with `entry` pointed at the mod id; no `layers.json` entry was needed for that).
- **Not tested:** any other mod.io write (edit, logo, deps, reply, golive); any Nexus file upload or changelog;
  the Publish control; `bg3_nexus_page`. The first live test of each is its own ask, on a mod the
  user names, with the dry run shown first. Mark each "tested" here and in the references once it passes.

## Working with the user

- They want the clicking gone, not the control: expect a yes/no per outward step, and report what each
  step did in a line.
- They run the Toolkit's Publish themselves; the Toolkit is the one manual step on mod.io.
- Report plainly what is read-only, what changed, and what is left for them.
