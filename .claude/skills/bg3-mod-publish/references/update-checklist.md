# Per-release checklist

## Before anything leaves the machine
- [ ] The build passed in game (the outfit skill's gates) and its pak was audited (`release.md` §3).
- [ ] Textures in the pak are CC0 only (`docs` / memory: Poly Haven, ambientCG).
- [ ] `python outfit.py strip-metadata --check projects docs` reports 0; the thumbnail, banner and icons are stripped.
- [ ] Version is above the live one (`publish_status.py` shows it); the build number rose with Publish.
- [ ] Listing text from the template, through `human-prose`; no colour names in tooltips; no mention of AI art.
- [ ] The user said yes to this mod and this version.

## mod.io (update only)
1. The user runs the Toolkit's Publish. 2. Read the new id/version from `meta.lsx` and `publish_status.py`.
3. Dry-run the listing, tag and logo edits; show; apply on a yes. 4. Go live only when asked.
5. Back up the published pak (the next Publish Local replaces it).

## Nexus (Outfit Pack only)
- First release: the user or the browser route creates the draft page; then `registry.json` gets its id.
- Updates: zip the pack as the page expects, dry-run `bg3data.nexus upload`, show it, apply on a yes, then check
  the page and add the changelog.
- Every member-outfit update needs a pack rebuild too (`docs/windows-workflow.md`, Outfit Pack).
- **Every pack update links each outfit to its single mod.io page** (the user, 2026-12-08). In "What's in the
  wardrobe" each bag's outfit name is `([url=<mod.io page>]<Outfit name>[/url] on mod.io)`, and the "Use this or the
  separate outfit mods" bullet points to those links. A new outfit joins the list with its link once its mod.io page
  is public (`profile_url` from `GET /games/6715/mods/{id}`). Players asked for each set as its own download;
  the links answer that without separate Nexus files. Source: `projects/outfit-pack/publishing/nexus-description.bbcode`.

## After
- [ ] `publish_status.py` shows the new version on the site; the registry check says ok.
- [ ] A new mod, or a content update (a new body type, a new outfit in the pack), gets a Patreon post, and the same post on Ko-fi (`references/kofi.md`); a bug fix doesn't (`references/patreon.md`, "A post for every mod that goes live"):
  its text shown with the go-live step, published once the mod is live and public, its URL recorded.
- [ ] A new mod also gets its line in the Patreon About text's running list (`docs/patreon-page.md`, "About").
- [ ] ...and in the pinned Ko-fi post's list (`docs/kofi-page.md`, "Pinned post"; `references/kofi.md`).
- [ ] `registry.json` and `docs/validation.md` record the release (id, version, date, what the user approved).
- [ ] A handbook entry for anything new learned (AGENTS.md). Mark a route "tested" in this skill once it passes.
