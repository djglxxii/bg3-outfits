"""The garment review record: projects/<item>/review/audit.md (docs/garment-review.md).

An item with its own mesh needs an audit whose stamp matches the mesh files. Build warns, deploy refuses.

An item that carries garments cut for different bodies (the Harlequin Costume: Body Type 1's bodysuit, Body Type 2's suit)
may keep a review per body: review/audit-<BODY>.md covers art/mesh/<BODY>.* and review/audit.md the other meshes.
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


def audit_path(project: Path, body: str | None = None) -> Path:
    """review/audit.md, or one body's own review/audit-<BODY>.md."""
    return project / "review" / (f"audit-{body}.md" if body else "audit.md")


def body_audits(project: Path) -> dict[str, Path]:
    """{body: its own review}: the review/audit-<BODY>.md files."""
    return {p.stem[len("audit-"):]: p for p in sorted((project / "review").glob("audit-*.md"))}


def covered(project: Path, body: str | None) -> dict[str, str]:
    """The meshes (name: sha256) one review covers: a body's own, or, for review/audit.md, those with no review of their
    own."""
    own = body_audits(project)
    return {name: digest for name, digest in mesh_hashes(project).items()
            if (Path(name).stem == body if body else Path(name).stem not in own)}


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
    if not mesh_hashes(project):
        return []
    bodies = {Path(name).stem for name in mesh_hashes(project)}
    found = [f"{path.name} reviews {body}, which has no mesh" for body, path in body_audits(project).items()
             if body not in bodies]
    for body in [None, *body_audits(project)]:
        meshes = covered(project, body)
        if not meshes:
            continue
        path = audit_path(project, body)
        if not path.is_file():
            found.append(f"no garment review ({path.relative_to(project).as_posix()})")
            continue
        text = path.read_text(encoding="utf-8")
        tag = f"{path.name}: " if body else ""
        found += [tag + line for line in unfinished(text)]
        stamped = _stamped(text)
        for name, digest in meshes.items():
            if name not in stamped:
                found.append(f"{tag}{name} is not stamped")
            elif stamped[name].strip() != digest:
                found.append(f"{tag}{name} changed since the review was stamped")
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


def new(project: Path, name: str, body: str | None = None) -> Path:
    path = audit_path(project, body)
    if path.exists():
        raise ValueError(f"{path} already exists")
    path.parent.mkdir(parents=True, exist_ok=True)
    slug = project.name + (f" --body {body}" if body else "")
    path.write_text(TEMPLATE.format(name=name + (f" ({body})" if body else ""), slug=slug), encoding="utf-8", newline="\n")
    return path


def stamp(project: Path, body: str | None = None) -> Path:
    path = audit_path(project, body)
    flag = f" --body {body}" if body else ""
    if not path.is_file():
        raise ValueError(f"No garment review at {path}; write it first (outfit.py audit {project.name} --new{flag})")
    meshes = covered(project, body)
    if not meshes:
        raise ValueError(f"{project.name} has no mesh for {path.name} to review")
    text = path.read_text(encoding="utf-8")
    found = unfinished(text)
    if found:
        raise ValueError("The garment review is not finished: " + "; ".join(found))
    block = "<!-- audited-meshes\n" + "".join(f"{name} {digest}\n" for name, digest in meshes.items()) + "-->\n"
    body = STAMP.sub("", text).rstrip("\n") + "\n\n"
    path.write_text(body + block, encoding="utf-8", newline="\n")
    return path
