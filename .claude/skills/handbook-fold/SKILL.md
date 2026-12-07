---
name: handbook-fold
description: >-
  Fold the lessons in docs/developer-handbook.md into this repository's skills and docs as general
  rules for making clothing mods, so each new outfit starts from everything learned before. Covers
  listing the open entries, grouping them by theme, turning an outfit-specific finding into a general
  rule with the outfit's numbers kept as evidence, choosing where each lesson goes, proposing the fold to
  the user before editing, applying it, marking each entry folded, and spotting when a cluster of lessons
  needs a new reference or a new skill. Use it whenever the user asks to review, fold, distil or apply
  the handbook, asks "what have we learned", "is anything transferable to the skills", "update the skills
  from the handbook" or "make the skill smarter", at an outfit's Record or Release stage, or when the
  handbook has many open entries, even if they don't name the handbook.
---

# Fold the developer handbook into the skills

The handbook is the repository's continuous-improvement loop for clothing mods. Every session adds
an entry when it learns something (AGENTS.md); this skill turns those entries into the method that the
next outfit follows. An entry that stays in the handbook helps only someone who reads the whole
handbook. Folded into the right stage guide, it reaches every outfit at the moment it matters.

The user wants the result general: what to watch for when designing clothing, skinning, cloth or
animation, and which techniques work, whatever the garment. An outfit's numbers stay as the evidence.

## Working with the user

- **Discuss before changing anything.** Propose the fold first: themes, the general rule for each, and
  where it would go. Edit only after the user agrees. They asked for exactly this pace.
- Say where every number comes from, and keep the labels the handbook uses: [measured], [doc],
  [agreed], [mine]. A [mine] number stays [mine] in the skill until the user confirms it.
- Other sessions may be working in the same checkout, appending handbook entries or editing the
  same projects. Check `git status` first, touch only what the fold needs, and name their files when
  you report, so a commit doesn't mix the two.

## 1. List what's open

```powershell
python .claude/skills/handbook-fold/scripts/handbook.py list
```

It prints the entries whose status isn't "folded into ..." or "nothing to fold: ...", grouped by area, with line numbers
(`--all` adds the folded ones). Read every open entry in full, and the evidence it links: a plan
section, a `docs/validation.md` section, a script's docstring. The entry is a pointer; the evidence
holds the detail you need to state the rule correctly.

## 2. Group by theme, not by date or outfit

Sort the entries into the lessons they teach. One outfit's fix usually belongs to a theme that will
come up again. The 2026-11-20 fold grouped 35 entries this way:
- adding a body (the refit) — 15 entries, which became a new reference, `other-bodies.md`
- testing with the game's real motion
- cloth colliders
- skinning on another body
- export and release hygiene, tooling traps, who wears which body, and working with the user

A theme with no home in the skill is the strongest signal in the fold. Several entries said "Goes into
the skill's refit recipe" when the skill had none.

## 3. Write the rule first, then the evidence

For each lesson, write one sentence that holds for any garment. Then give the evidence: the outfit,
the numbers, the link. Leave outfit names and body names out of the rule itself.

| Handbook entry (as found) | Rule as folded |
| --- | --- |
| "Body Type 3's deltoid stood 11.6 mm out of its fitted shoulder sphere…" | Size a collider from the moving limb, not the resting one. |
| "The pose check's walk and stride bend the knee 35° and 60°. BG3's run loops bend it 95–101°…" | Test with the game's own motion; the synthetic poses under-bend joints. |
| "Copying Body Type 1's tested garment weights into the crotch zone…" | Weights come from the body wearing the piece. |
| "The user judges a garment by the form it should show…" | Review a garment against the form it should show, not only against defects. |

Then ask of each lesson:
- **Is it already there?** Search the skill and docs for it. Extend the existing passage rather than
  add a second one, and fix the existing text if the lesson contradicts it. If a skill and the docs
  disagree, the docs win; in-game evidence beats every offline check.
- **Is it proven?** Fold what was measured or seen in game as fact. Fold a [mine] choice as a choice.
  Something only previewed in Blender says so. The toolchain smoke check is never evidence of fit.
- **Is it a principle?** A lesson that held across several stages or outfits ("everything follows what
  it sits on") goes into the skill's "Lessons that hold on every outfit" as well as the stage guide.
- **Is it only about one outfit?** Then it stays in that project's records and `docs/validation.md`,
  and the entry says so.

## 4. Choose where each lesson goes

| Kind of lesson | Destination |
| --- | --- |
| The method for a stage | the outfit skill's `references/<stage>.md` (pattern-drafting, marvelous-designer, modelling, skinning, uv-layout, texturing, painted-textures, folds, other-bodies, release, reference-matching, pipeline-scripts), or by kind of garment: close-fitting, trousers, cloth, footwear, accessories; small details that make cloth read as cloth: `garment-details.md` |
| A check every session must run, whatever the task (the elf's and the human's loops both) | one bullet in `AGENTS.md` "Repository rules" (always loaded), the method in the stage guide, and the default in the tool itself |
| A general rule across stages | the outfit skill's `references/lessons.md` (full text and evidence), one line under "Lessons that hold on every outfit" in its SKILL.md, plus the stage guide |
| How the user likes to work | the outfit skill's `references/working-with-the-user.md`, one line under "Working with the user" in its SKILL.md (and memory, if it isn't repo-specific) |
| A symptom with its cause and fix | the outfit skill's `references/failure-modes.md`, one row, with its source tag |
| A bpy recipe or Blender trap | the outfit skill's `references/blender-recipes.md` |
| A stable fact: a file format, a setting, game data, a body measurement | `docs/windows-workflow.md` or `docs/outfit-art-workflow.md` |
| What happened in game for one build | `docs/validation.md` (it should already be there; link it) |
| What other mods do | `docs/third-party-mod-study.md` and `references/mod-patterns.md` |
| A gate or a stage step that changed | the stage's section in the outfit skill's `references/stages.md`; its line in SKILL.md only if the gate itself changed |
| How a garment is judged (construction, fit, thickness, could it exist, which part of the costume it is) | `docs/garment-review.md`, and nowhere else; a new question also gets its line in the audit form (`TEMPLATE` in `bg3outfits/audit.py`) and, if every session needs it, in `AGENTS.md`'s garment-review questions |
| Listing text, thumbnails, the mod pages | `docs/modio-listing-template.md` (fixed bullets) or `docs/modio-thumbnail-template.md`, and the outfit skill's `references/release.md` |
| Publishing on mod.io or Nexus, Patreon, Ko-fi | the `bg3-mod-publish` skill (its SKILL.md route table and `references/`) |
| Promo renders of a character | the `bg3-character-render` skill |
| In-game photos of an outfit (gallery shots, turnarounds) | the `bg3-ingame-photos` skill |

Keep SKILL.md lean (about 20 KB since 2026-12-05; it was 78 KB): it holds one line per rule and per stage; the full text, the evidence and the method live in the references. Check its size after a fold (`(Get-Item .claude/skills/bg3-outfit-blender/SKILL.md).Length`); when a new line would push it past 20 KB, shorten or merge a line rather than let it grow. Most folds change only a reference.
`docs/garment-review.md` §1-4 are printed back into every session after a context summary
(`.claude/hooks/garment_review.py`), so keep what goes there short too: the question and the rule, with the
evidence in its Evidence list.
When a theme needs a new reference, add it to SKILL.md's References list and link it from the stage
that uses it.

**A cluster that needs its own skill** has its own triggers, its own data and its own rules, and
doesn't run inside the outfit stages: the character promo renders (companions and the user's own
character, in Blender) were one. Propose a new skill for it instead of growing the outfit skill.

**Code that has become general** shows up in a fold too: a script named after one outfit that a second
outfit or body now uses (`fit_dorothy_colliders.py`). The outfit skill's rule is to move code into a
library once it's copied a second time. Propose it as separate code work; a fold changes text.

## 5. Propose, then apply

Show the user a table: theme, the general rule, the destination, and the entries behind it. List what
stays open and why. Wait for the go-ahead. Then:
- Write in the house style: short sentences, plain words, numbers with their labels, evidence linked
  by file and section rather than copied.
- Check every path, script, flag and function you cite exists (`Glob`, `Grep`). A rule that points
  at a renamed script is worse than none.
- When code docstrings point at the handbook for a method that now lives in a skill, repoint them.
- Run `python -m unittest tests.test_outfits -v` if any code changed, docstrings included.

## 6. Mark each entry

Never delete an entry. Change its status to the files it went into and the date, and keep any facts
the old status held (a fix's numbers, "fixed in stage B"). Write the statuses to a JSON file keyed by a
unique piece of each title, then:

```powershell
python .claude/skills/handbook-fold/scripts/handbook.py mark <statuses.json> --dry-run
python .claude/skills/handbook-fold/scripts/handbook.py mark <statuses.json>
python .claude/skills/handbook-fold/scripts/handbook.py list
```

`mark` changes only the status blocks and keeps the file's line endings, CRLF or LF. It
refuses a key that matches no title or several. Run `list` afterwards: if another session appended
entries meanwhile, they must still be there.

Status forms: `folded into the skill's references/skinning.md ("Cloth parts") and references/failure-modes.md (2026-11-20)`;
`folded into docs/outfit-art-workflow.md ("Body Type 3 (HUM_FS) against HUM_F") (2026-11-20)`.
An entry with no general rule in it (a tool's option already in its docstring, a dead end with nothing
to import) closes as `nothing to fold: <why> (2026-11-22)`, which `list` also counts as done.

## 7. Report

Tell the user, in plain language:
- each theme and the rule it became, with links to where it went
- what stayed open, and why (waiting on a decision, a test in game, another session's work)
- follow-ups the fold turned up: a new skill, code to move into a library, a stale reference
- what is not committed, and whose changes are in the working tree besides yours

Commit only when the user asks.

## Keeping the loop healthy

- Fold at each outfit's Record stage (stage 10) or release, and whenever the open list grows past
  about ten entries [mine]. Small folds are easier to review than a backlog.
- When a fold changes how entries should be written, update the handbook's "How to add an entry" and
  its Areas list. Areas that sessions invent (the promo work added "Promotional renders", "Character
  materials" and "Character renders") belong in that list or in an existing area.
- After a fold, read the changed stage guide from the top, as someone starting the next outfit would.
  It should read as a method, not a diary of one outfit.
