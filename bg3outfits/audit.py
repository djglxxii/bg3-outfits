"""The garment review record: projects/<item>/review/audit.md (docs/garment-review.md).

An item with its own mesh needs an audit whose stamp matches the mesh files. Build warns, deploy refuses.
"""
import hashlib
import re
from pathlib import Path

HEADINGS = ("Design", "Fit", "Construction", "Opening", "Independent review")
MESH_SUFFIXES = {".glb", ".gltf", ".dae", ".gr2"}
PLACEHOLDER = "TODO"
STAMP = re.compile(r"<!-- audited-meshes\n(.*?)-->\n?", re.S)

TEMPLATE = """# Garment review: {name}

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit {slug} --stamp`.

## Design

- What it is, in plain words: TODO
- Its part of the costume (camp clothes, camp shoes, or an optional Underwear item), and for an optional item why
  the costume makes sense without it: TODO
- Could it be cut and sewn; what each piece is made of: TODO
- Would a garment designer do it this way; what each piece is for: TODO
- When she moves, what keeps each resting or lapped piece in place: TODO
- Where each piece ends, and whether the source shows that end or it is a guess: TODO

## Fit

- Which pieces hang and which are skin tight: TODO
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): TODO
- What each skin-tight piece shows of the form under it: TODO
- Ease, length and where the edges fall: TODO
- Each joint a piece crosses (knee, ankle, elbow, wrist, hand, hip), and whether it creases there and how: TODO

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| TODO | | | | | | |

## Opening

TODO: where it opens, what fastens it, how she puts it on; each rigid closed ring: what it passes over or where
it opens.

## Independent review

TODO: the garment-reviewer's findings (date, which pictures it saw), and what was done about each.
"""


def audit_path(project: Path) -> Path:
    return project / "review" / "audit.md"


def mesh_hashes(project: Path) -> dict[str, str]:
    folder = project / "art" / "mesh"
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.glob("*")) if p.is_file() and p.suffix.lower() in MESH_SUFFIXES}


def _sections(text: str) -> dict[str, str]:
    found, current = {}, None
    for line in STAMP.sub("", text).splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            found[current] = ""
        elif current is not None:
            found[current] += line + "\n"
    return found


def _stamped(text: str) -> dict[str, str]:
    match = STAMP.search(text)
    if not match:
        return {}
    return dict(line.split(" ", 1) for line in match.group(1).splitlines() if " " in line)


def unfinished(text: str) -> list[str]:
    """What the audit's text still lacks, before any stamp."""
    sections = _sections(text)
    problems = []
    for heading in HEADINGS:
        if heading not in sections:
            problems.append(f'no "## {heading}" section')
        elif PLACEHOLDER in sections[heading] or not sections[heading].strip():
            problems.append(f'"## {heading}" is not filled in')
    return problems


def problems(project: Path) -> list[str]:
    """Why this item's garment review is not current; empty when it is, or when the item has no mesh."""
    meshes = mesh_hashes(project)
    if not meshes:
        return []
    path = audit_path(project)
    if not path.is_file():
        return [f"no garment review ({path.relative_to(project).as_posix()})"]
    text = path.read_text(encoding="utf-8")
    found = unfinished(text)
    stamped = _stamped(text)
    for name, digest in meshes.items():
        if name not in stamped:
            found.append(f"{name} is not stamped")
        elif stamped[name].strip() != digest:
            found.append(f"{name} changed since the review was stamped")
    return found


def item_projects(project: Path) -> list[Path]:
    """The item projects a build of this project ships: itself, or a bundle's members. A collection ships none."""
    from .bundle import is_bundle, is_collection, members
    if not is_bundle(project):
        return [project]
    return [] if is_collection(project) else members(project)


def report(project: Path) -> list[str]:
    """One line per item whose garment review is not current."""
    return [f"{item.name}: {'; '.join(found)} (docs/garment-review.md)"
            for item in item_projects(project) if (found := problems(item))]


def new(project: Path, name: str) -> Path:
    path = audit_path(project)
    if path.exists():
        raise ValueError(f"{path} already exists")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(TEMPLATE.format(name=name, slug=project.name), encoding="utf-8", newline="\n")
    return path


def stamp(project: Path) -> Path:
    path = audit_path(project)
    if not path.is_file():
        raise ValueError(f"No garment review at {path}; write it first (outfit.py audit {project.name} --new)")
    meshes = mesh_hashes(project)
    if not meshes:
        raise ValueError(f"{project.name} has no mesh to review")
    text = path.read_text(encoding="utf-8")
    found = unfinished(text)
    if found:
        raise ValueError("The garment review is not finished: " + "; ".join(found))
    block = "<!-- audited-meshes\n" + "".join(f"{name} {digest}\n" for name, digest in meshes.items()) + "-->\n"
    body = STAMP.sub("", text).rstrip("\n") + "\n\n"
    path.write_text(body + block, encoding="utf-8", newline="\n")
    return path
