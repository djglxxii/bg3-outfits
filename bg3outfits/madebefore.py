"""The made-before table and the releases it covers.

`.claude/skills/bg3-outfit-blender/references/made-before.md` lists the garment pieces of our publicly released outfits
by kind, with the script and method of each (the user, 2026-12-12: a piece made once is looked up, not re-invented, and
only released outfits count). Its last section, "Releases covered", has one line per released build whose pieces are in
the table: `- <bundle> <version>`. A release recorded in a collection (`outfit.py pack-release`) and not listed there
still owes its rows; `pack-release`, the collection's build and `outfit.py made-before` all say so.

At intake the look-up is forced through the pieces file (`docs/pieces-file.md`): every piece carries a `route`, and
`outfit.py made-before --pieces <pieces.json>` refuses a piece with none, one that names a recipe the table does not
hold, or one that passes over a kind the table holds without saying why.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / ".claude/skills/bg3-outfit-blender/references/made-before.md"
HEADING = "## Releases covered"
LINE = re.compile(r"^- `?([a-z0-9][a-z0-9-]*) (\d+(?:\.\d+){3})`?\s*(?::.*)?$")


def covered(table: Path = TABLE) -> set[tuple[str, str]]:
    """The (bundle, version) pairs the table says it covers."""
    if not table.is_file():
        return set()
    text = table.read_text(encoding="utf-8")
    if HEADING not in text:
        return set()
    found = set()
    for line in text.split(HEADING, 1)[1].splitlines():
        if line.startswith("## "):
            break
        match = LINE.match(line.strip())
        if match:
            found.add((match.group(1), match.group(2)))
    return found


def owed(collection: Path, table: Path = TABLE) -> list[tuple[str, str]]:
    """The collection's released builds the table does not cover yet, in the collection's order."""
    data = json.loads((collection / "collection.json").read_text(encoding="utf-8"))
    done = covered(table)
    return [(name, record["version"]) for name, record in data.get("released", {}).items()
            if (name, record["version"]) not in done]


def notice(pairs: list[tuple[str, str]]) -> str:
    """What to do about releases the table does not cover."""
    listed = ", ".join(f"{name} {version}" for name, version in pairs)
    return (f"made-before.md does not cover: {listed}. Fill it in now (its section \"Filling the table after a "
            f"release\"): rows for the new pieces, then the line under \"{HEADING[3:]}\".")


ROUTES = ("ours", "cut", "md", "with", "tailor")
SCRIPT = re.compile(r"`(tools/[^`]+\.py)`")


def kinds(table: Path = TABLE) -> dict[str, set[str]]:
    """The table's kinds of garment (its section headings) and the scripts named in each one's rows."""
    found: dict[str, set[str]] = {}
    kind = None
    for line in table.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            kind = line[3:].strip()
            if kind in (HEADING[3:], "Filling the table after a release"):
                kind = None
            else:
                found[kind] = set()
        elif kind and line.startswith("| "):
            found[kind].update(SCRIPT.findall(line))
    return found


def route_faults(pieces_file: Path, table: Path = TABLE) -> list[str]:
    """What is wrong with the routes in a pieces file: one line per fault, none when every piece has a sound route.

    A route is {"by", "kind", "from", "why_not_ours"}. `by` is one of: ours (a recipe from the table: `from` is one of
    the scripts in the `kind` section), cut (from Larian's or a mod's garment, named in `from`), md (drafted and draped
    in Marvelous Designer), with (made as part of another piece: `from` is that piece's id; texture-only pieces too),
    tailor (the blind tailor experiment, on the user's word: `from` is the approved build sheet's path).
    `kind` is the table section that was looked in. A cut or md piece of a kind the table has rows for says in
    `why_not_ours` why none of them serves.
    """
    pieces = json.loads(pieces_file.read_text(encoding="utf-8")).get("pieces", {})
    table_kinds = kinds(table)
    faults = []
    for name, piece in pieces.items():
        route = piece.get("route")
        if not isinstance(route, dict):
            faults.append(f"{name}: no route")
            continue
        by, source, kind = route.get("by"), route.get("from"), route.get("kind")
        if by not in ROUTES:
            faults.append(f"{name}: route.by must be one of {', '.join(ROUTES)}")
            continue
        if by == "with":
            if source not in pieces or source == name:
                faults.append(f"{name}: route.from must be the id of the piece it is made with")
            continue
        if kind not in table_kinds:
            faults.append(f"{name}: route.kind must be a section of made-before.md ({'; '.join(table_kinds)})")
            continue
        if by == "ours":
            if source not in table_kinds[kind]:
                faults.append(f"{name}: route.from must be a script in the table's \"{kind}\" rows")
        else:
            if by == "cut" and not (isinstance(source, str) and source.strip()):
                faults.append(f"{name}: route.from must name the garment it is cut from")
            if by == "tailor" and not (isinstance(source, str) and (ROOT / source).is_file()):
                faults.append(f"{name}: route.from must be the path of the tailor's build sheet")
            why = route.get("why_not_ours")
            if table_kinds[kind] and not (isinstance(why, str) and why.strip()):
                faults.append(f"{name}: the table has \"{kind}\" recipes; route.why_not_ours must say why none serves")
    return faults
