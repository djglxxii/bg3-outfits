# Developer handbook

The running record of what we learn while making outfits: discoveries, tips and tricks, dead
ends, tooling quirks, and how the user likes to work. It is the inbox for revising the skill
(`.claude/skills/bg3-outfit-blender/`) and the docs. It started on 2026-11-20. Lessons from
before then, through Derethee, were already folded into the skill and docs that day.

## How to add an entry

- Write it when you learn it, not at the end of the task. Context summaries lose the details.
- Put the newest entry at the top of **Entries**.
- Keep it short: what you found, why it matters, and the evidence as a link (a
  `validation.md` section, a commit, a file, a measurement). Don't paste long output.
- Label numbers as the docs do: [measured], [doc], [agreed], or [mine] for a proposal not yet
  confirmed.
- When an entry is folded into a skill or doc, change its status to the file it went into and
  the date. Don't delete it.

```markdown
### YYYY-MM-DD · Area · Short title
What was learned, in a sentence or three.
- Evidence: link or measurement
- Status: open | folded into <path> (YYYY-MM-DD)
```

Areas: Planning, Reference, Modelling, Skinning, UVs, Textures, Cloth, Export, Builder, Game
data, Toolkit and release, Tooling, Working with the user.

## Where else things go

The handbook gets an entry for every lesson. These files keep the full record, and an entry
links to them:

| What | Full record |
| --- | --- |
| What a build did in game | `docs/validation.md` |
| Stable facts: file formats, settings, game data | `docs/windows-workflow.md`, `docs/outfit-art-workflow.md` |
| What other mods do | `docs/third-party-mod-study.md` |
| Symptom → cause → fix | the skill's `references/failure-modes.md` |
| The method, stage by stage | the skill's `SKILL.md` and `references/` |

## Entries

### 2026-11-20 · Game data · Body Types 1 and 2 are probably one base mesh
`HUM_F` and `HUM_FS` have the same 9,359 vertices and 16,068 triangles. They also have the same
12 hide regions (COLOR_0 green codes) with the same vertex counts, except two that trade 36
vertices along their shared border. The vertex order differs: matching by UV alone lines up 59%
of triangles. So a vertex-for-vertex map is probably recoverable, which would let a finished
garment be carried from one body to the other precisely. The male pair `HUM_M` and `HUM_MS`
share 95% of their UV positions; `HUM_F` and `HUM_M` share 34%.
- Evidence: [measured] from `reference/game/bodies/*/…_NKD_Body_A.gltf`;
  `projects/dorothy/review/body-type-2-plan.md` §3
- Status: open. Goes into `docs/outfit-art-workflow.md` when stage A measures the map.

### 2026-11-20 · Game data · Body Type 2 has no Shoulder_Twist bones
`HUM_FS`'s skeleton lacks `Shoulder_Twist_L` and `Shoulder_Twist_R`. Derethee's `HUM_F` mesh
lists both among its skin joints. A refit to Body Type 2 must take its weights from Body Type 2's
own body and export with Body Type 2's own armature. Proportions also change unevenly: shoulder
joints sit 41% further out, feet are 30% longer, and the body is 12% taller.
- Evidence: [measured] glTF node names and bone heads; the plan's §3 table
- Status: open

### 2026-11-20 · Game data · Who wears a Body Type 2 mesh
A camp item's race map lists Human Strong Female by name, so a fitted `HUM_FS` replaces that
entry.
- Body Type 2 humans, elves, drow and half-elves name Human Strong Female directly (player
  templates `*_Player_Strong`).
- Through `DefaultParent` (inferred, not yet seen in game): Tiefling Female Strong, Half-Orc
  Female, and Karlach in two steps (Tiefling Karlach → Tiefling Female Strong).
- Dragonborn women don't get it: the camp maps give Dragonborn Female its own vanilla visual and
  a `ParentRace` of none.

Lookup tip: in `EquipmentRaces.lsx` a race's id attribute is `Guid`, not `UUID`. Player root
templates carry the `EquipmentRace` they use.
- Evidence: [measured] `reference/game/EquipmentRaces.lsx`, `reference/game/RootTemplates.lsx`,
  Derethee's generated root templates
- Status: open

### 2026-11-20 · Tooling · Divine's glTF interleaves vertex data
Divine writes each body mesh's attributes into one buffer view with a 72-byte stride (position,
normal, tangent, colour, UV, joints and weights). Reading an accessor as a tightly packed array
ignores `byteStride` and returns garbage: the first comparison reported nonsense UVs. Read with
the stride, or load the file in Blender.
- Evidence: [measured] accessor layout of `HUM_F_NKD_Body_A.gltf`
- Status: open

### 2026-11-20 · Tooling · Python skips paths of 260 characters or more
`pathlib`'s `rglob` and `is_file` silently skipped extracted icon paths of 260 characters or more.
The Publish Local audit then reported a file "missing" that was there. Extract to a short folder,
or compare with `find` and `sha256sum`.
- Evidence: `docs/validation.md`, "Derethee items thumbnail, 1.0.0.29"
- Status: folded into the skill's `references/release.md` §3 and `references/failure-modes.md`
  (2026-11-20)
