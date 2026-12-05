# Working in this repository

This is a native Windows BG3 outfit workshop. Read README.md and
docs/windows-workflow.md before changing the build or art pipeline. The older
setting-up-a-repo.md describes Linux; its Wine/Proton advice does not apply here.

Before showing any change to a garment, audit its construction as a real object: what holds each
piece, which layer is on top at each overlap and what holds the two together there, where loose cloth leaves the body
(it bridges hollows on the tape-measure line, never following the skin into them), how each edge is finished, where each cord ends, and how
the garment opens. The table and its rules are at the top of `.claude/skills/bg3-outfit-blender/SKILL.md`.

- Use `python`, PowerShell, pathlib and subprocess argument lists. Quote paths
  with spaces. No shell is needed to invoke Divine from Python.
- `outfit.json` and `art/` are authored source. `src/` and `dist/` are generated.
  Preserve module UUIDs, template UUIDs and localization handles across updates.
- `tools/external/`, `dirs.json`, paks and `reference/game/` are ignored. Keep
  Larian assets, third-party extracted mods and downloaded binaries out of Git.
- Always strip metadata from images, without asking: every PNG or JPEG that
  enters the repo or ships (reference sheets, review renders, icons, logos,
  gallery images, scans). Run `python outfit.py strip-metadata <files or folders>`.
  It drops C2PA, generator records, EXIF, XMP and text chunks and keeps the
  pixels and colour profile byte for byte. Before a commit, `python outfit.py
  strip-metadata --check projects docs` must report 0. The builder strips the
  publish logo as it copies it into the pak.
- Start with `python outfit.py doctor --run`. For Python/build changes, run
  `python -m unittest tests.test_outfits -v`. For changes involving conversion or
  package formats, run `python tools/smoke_test.py` too.
- Use portable Blender via `python outfit.py blender` or tools/bin/blender.cmd.
  Its BG3 exporter uses the native Divine.exe; a .cmd wrapper is not its addon path.
- Check inheritance against local game data. Do not invent root-template UUIDs,
  equipment race GUIDs, combat parents or body compatibility. Record factual
  discoveries in docs; keep full extracts only in reference/game/.
- Keep `docs/developer-handbook.md` as the running record of what you learn about
  making outfits: discoveries, tips and tricks, dead ends, tooling quirks, and how
  the user likes to work. Add an entry when you learn something, not at the end of
  the task, because context summaries drop the details. Keep entries short and
  dated, and link the evidence (a validation.md section, commit, file or
  measurement) rather than copying it. The handbook is the inbox for revising the
  skills in `.claude/skills/` and the docs: when an entry is folded into one, mark
  where it went instead of deleting it. The `handbook-fold` skill is the method
  for folding; propose a fold to the user before editing the skills.
- Do not give camp clothes an AC or change their vanity slot. Armour inherits
  a verified combat parent unless the authored manifest deliberately overrides AC.
- Public LSX compiles to LSF; Mods/<Module>/meta.lsx stays LSX. English localization
  must use identical text and handles in the module XML and global LOCA.
- Never erase an unowned or linked src directory. Generated outputs must stay
  inside the selected project. LSLib skips paths with dot-prefixed ancestors, so
  use `build-` for temporary staging directories.
- Workspace setup and builds do not require changing the user's game profile.
  Use deploy when the user requests installing/testing a mod; preserve existing
  mods, keep backups and refuse while the game is running.
- The toolchain smoke check is not evidence that an outfit works in game. Verify
  fit, skinning, materials, race/body coverage and dyes in game before calling an
  authored outfit finished.
