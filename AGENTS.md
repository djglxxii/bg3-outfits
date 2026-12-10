# Working in this repository

This is a native Windows BG3 outfit workshop. Read README.md and
docs/windows-workflow.md before changing the build or art pipeline. The older
setting-up-a-repo.md describes Linux; its Wine/Proton advice does not apply here.

## Building a garment piece: cut it from a real garment, or make it in Marvelous Designer

Before modelling any piece, name its route and say it to the user: cut from a similar existing garment (Larian's or
another mod's, named), or, when none exists, drafted, sewn and draped in Marvelous Designer first, then fitted. Never
generate a cloth piece in code around the body (a grid pushed off the skin, openings cut by fields), and don't rule MD
out to save time (the user, 2026-12-08, after the Harlequin Body Type 2 waistcoat). Methods:
`.claude/skills/bg3-outfit-blender/references/marvelous-designer.md` and `pattern-drafting.md`.

## Garment review: before showing any change to a garment

After every change to a garment's mesh, and before showing a render, a clay sheet or a build, answer these from the
built mesh. A good render or a passing gate is not this check. A question without a real answer is a fault: fix it
first. The rules, the table and the record are in `docs/garment-review.md`; read it before the first garment change
of a session and again after a context summary.

1. **Could it exist?** Could it be cut and sewn from real material, and would a garment designer do it this way?
   Does every piece have a job? Does it read as the garment it is meant to be? How does she put it on? Which part
   of the costume is it: an outfit is one costume, not separates for other mods. Camp clothes are the top half,
   camp shoes the bottom half (with what is fitted over them), Underwear items optional extras that the costume
   makes sense without.
2. **Does it fit as this garment would?** Which pieces hang and which are skin tight. Hanging cloth falls from what
   holds it and bridges hollows on the tape-measure line, never following the skin into them; a skin-tight piece
   shows the form under it. Ribbons and ties hang. Where a piece crosses a joint (knee, ankle, elbow, wrist, hand),
   does it crease there, and does the texture show it?
3. **Is each piece constructed?** One row per piece: what holds it, which layer is on top at each overlap and what
   holds the two together there, its thickness (never a paper-thin sheet), how each edge is finished, where each
   cord ends. Then how the garment opens.
4. **Fresh eyes.** Have the `garment-reviewer` agent look at the renders (with raking-light glossy close-ups of every
   dense cloth piece, `tools/render_raking.py`) without your table or your opinion, and record what it found.

Write it in `projects/<item>/review/audit.md` (`python outfit.py audit <item> --new`, then `--stamp`). `outfit.py
build` warns and `deploy` refuses while it is missing or older than the mesh; `--skip-audit` only on the user's word.

## Repository rules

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
- Pose checks run every animation set that wears the mesh, automatically: on a HUM_F fit, the elf's own idle, walk,
  run and sprint as well as the human's (`anim_poses.loop_files` in `tools/anim_poses.py`). They differ enough to
  clip in one and not the other. A human-only result is not a pass, and a missing loop is an error, not a skip.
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
