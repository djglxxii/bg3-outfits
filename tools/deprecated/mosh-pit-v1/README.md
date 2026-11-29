# Mosh Pit, first build (shelved 2026-11-29)

These scripts built, skinned, laid out, textured and exported the first Mosh Pit Outfit. They placed pieces from
(x, height) tables read off the first reference pack and blended front against back at the side. The user set that
method aside on 2026-11-29: "the entire outfit I want us to start over from scratch using our new methodology. you
can shelve all prior work on this outfit, delete it or move it into a deprecated area."

They are kept to read, not to run: each finds the repository root as two folders above itself, which is wrong from
here. The new method is docs/reference-pack-workflow.md; the new scripts are tools/create_mosh_pit_cutoffs.py (the
shell) and tools/create_mosh_pit_shorts_details.py.

The first build's pieces are in the workbench's hidden v1_ collections and, whole, in
reference/game/workbench/mosh-pit-pre-cutoffs-redo.blend. Its reference pack is
projects/mosh-pit/reference/deprecated-v1/, its review sheets projects/mosh-pit*/review/deprecated-v1/. The projects'
outfit.json, loot.json and bundle.json stay where they are: the mod's and items' UUIDs and handles do not change.
