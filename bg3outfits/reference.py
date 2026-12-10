from __future__ import annotations

import copy
import hashlib
import json
import re
import uuid
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path, PurePosixPath

from .model import RACES
from .tools import ROOT, config, divine, decode

# Shared.pak's merged root templates, Shared's and SharedDev's, converted to LSX by
# `outfit.py reference --root-templates`. Some parents live only in SharedDev (Underwear_Humans_A), and their
# chains reach back into Shared (BASE_ARMOR), so race maps read both. The game loads SharedDev after Shared, so a
# template in both is SharedDev's.
ROOT_TEMPLATES_INTERNAL = "Public/Shared/RootTemplates/_merged.lsf"
ROOT_TEMPLATES = ROOT / "reference/game/RootTemplates.lsx"
ROOT_TEMPLATES_DEV_INTERNAL = "Public/SharedDev/RootTemplates/_merged.lsf"
ROOT_TEMPLATES_DEV = ROOT / "reference/game/RootTemplatesDev.lsx"
ROOT_TEMPLATE_SOURCES = ((ROOT_TEMPLATES_INTERNAL, ROOT_TEMPLATES), (ROOT_TEMPLATES_DEV_INTERNAL, ROOT_TEMPLATES_DEV))
ROOT_TEMPLATE_FILES = tuple(path for _, path in ROOT_TEMPLATE_SOURCES)
ZERO = str(uuid.UUID(int=0))
EXTRACT_HINT = "Run: python outfit.py reference --root-templates"


def index(package: str, *, refresh=False) -> dict[str, int]:
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", package):
        raise ValueError("Use a package name without its .pak extension or directory")
    data = Path(config()["game_dir"]) / "Data"
    pak = data / (package + ".pak")
    if not pak.is_file():
        raise ValueError(f"Game package is missing: {pak}")
    folder = ROOT / "reference/game"
    folder.mkdir(parents=True, exist_ok=True)
    listing = folder / (package + ".listing.txt")
    if refresh or not listing.exists() or listing.stat().st_mtime < pak.stat().st_mtime:
        listing.write_text(divine("-a", "list-package", "-s", pak.resolve()), encoding="utf-8")
    result = {}
    for line in decode(listing.read_bytes()).splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and parts[1].isdigit():
            result[parts[0]] = int(parts[1])
    return result


def extract(package: str, internal: str, destination: Path) -> Path:
    package_paths = index(package)
    if internal not in package_paths:
        raise ValueError(f"Not found in {package}.pak: {internal}")
    reference = (ROOT / "reference/game").resolve()
    dest = destination.resolve()
    if not dest.is_relative_to(reference) or dest == reference:
        raise ValueError("Game extracts must stay under reference/game/")
    dest.parent.mkdir(parents=True, exist_ok=True)
    pak = Path(config()["game_dir"]) / "Data" / (package + ".pak")
    divine("-a", "extract-single-file", "-s", pak.resolve(), "-d", dest, "-f", internal)
    if not dest.is_file() or dest.stat().st_size != package_paths[internal]:
        raise ValueError(f"Extraction failed or returned wrong size: {dest}")
    return dest


def body_file(body: str) -> str:
    return body + "_NKD_Body_A.GR2"


def vanilla_body(listing, body: str) -> str:
    """The one vanilla naked body of `body` in Models.pak's listing (creature bodies excluded)."""
    matches = [p for p in listing if PurePosixPath(p).name == body_file(body)
               and "/_Models/" in p and "/_Creatures/" not in p]
    if len(matches) != 1:
        raise ValueError(f"Expected one vanilla body for {body}; found {matches}")
    return matches[0]


def body_record(body: str, internal: str, dest: Path) -> dict:
    return {"body": body, "pak": "Models.pak", "path": internal,
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest()}


def read_body_records(folder: Path) -> list[dict]:
    manifest = folder / "manifest.json"
    if not manifest.is_file():
        return []
    try:
        records = json.loads(manifest.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Can't read {manifest} ({error}); fix or delete it, then extract again") from None
    if not isinstance(records, list) or not all(isinstance(r, dict) and r.get("body") for r in records):
        raise ValueError(f"{manifest} isn't a list of body records; fix or delete it, then extract again")
    return records


def merge_body_records(previous: list[dict], extracted: list[dict], folder: Path) -> list[dict]:
    """The manifest after an extraction: the bodies just extracted, plus each earlier record whose GR2 is
    still in the folder, sorted by body. Writing only the bodies named dropped the others' records
    (`--bodies GNO_F` left one; docs/windows-workflow.md, "Fit and skin original art")."""
    named = {r["body"] for r in extracted}
    kept = [r for r in previous
            if r["body"] not in named and (folder / r["body"] / body_file(r["body"])).is_file()]
    return sorted(kept + extracted, key=lambda r: r["body"])


def bodies(prefixes: list[str], *, convert=True) -> list[Path]:
    listing = index("Models")
    folder = ROOT / "reference/game/bodies"
    previous = read_body_records(folder)
    records = []
    files = []
    for body in prefixes:
        if body not in RACES:
            raise ValueError(f"Unsupported body prefix: {body}")
        internal = vanilla_body(listing, body)
        dest = extract("Models", internal, folder / body / body_file(body))
        if convert:
            divine("-a", "convert-model", "-s", dest.resolve(), "-d", dest.with_suffix(".gltf").resolve(),
                   "-i", "gr2", "-o", "gltf", "-e", "flip-uvs")
        records.append(body_record(body, internal, dest))
        files.append(dest)
    folder.mkdir(parents=True, exist_ok=True)
    merged = merge_body_records(previous, records, folder)
    (folder / "manifest.json").write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    return files


def root_templates() -> tuple[Path, ...]:
    """Extract Shared's and SharedDev's merged root templates and convert them to LSX under reference/game/."""
    for internal, path in ROOT_TEMPLATE_SOURCES:
        binary = extract("Shared", internal, path.with_suffix(".lsf"))
        converted = path.with_name(path.stem + ".converting.lsx")
        try:
            divine("-a", "convert-resource", "-s", binary, "-d", converted, "-o", "lsx")
            with converted.open("rb") as handle:  # closed before replace(): Windows locks open files
                found = any(e.tag == "node" and e.get("id") == "GameObjects" for _, e in ET.iterparse(handle))
            if not found:
                raise ValueError(f"Converted root templates contain no GameObjects: {converted}")
            converted.replace(path)
        finally:
            converted.unlink(missing_ok=True)
    return ROOT_TEMPLATE_FILES


@dataclass(frozen=True)
class RaceMap:
    """The equipment race maps a parent template has, read from local vanilla data.

    visuals: (EquipmentRace guid, visual resource IDs) in the parent's order.
    parent_race: (EquipmentRace guid, fallback race guid or ZERO for none) in the parent's order.
    """
    visuals_from: str
    visuals: tuple[tuple[str, tuple[str, ...]], ...]
    parent_race_from: str | None
    parent_race: tuple[tuple[str, str], ...]


def _key(value) -> str:
    try:
        return str(uuid.UUID(value))
    except (ValueError, TypeError, AttributeError):
        return (value or "").strip().lower()


def _guid(value, what: str) -> str:
    try:
        return str(uuid.UUID(value))
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError(f"{what} is not a GUID: {value!r}") from exc


def _objects(equipment, name: str) -> list[ET.Element]:
    found = None if equipment is None else equipment.find(f"children/node[@id='{name}']")
    return [] if found is None else found.findall("children/node[@id='Object']")


def _values(obj: ET.Element) -> dict[str, str | None]:
    return {a.get("id"): a.get("value") for a in obj.findall("attribute")}


def _templates(path: Path) -> dict[str, tuple]:
    stat = path.stat()
    return _index(str(path.resolve()), stat.st_mtime_ns, stat.st_size)


@lru_cache(maxsize=4)
def _index(path: str, mtime_ns: int, size: int) -> dict[str, tuple]:
    """MapKey -> (Name, ParentTemplateId, raw Visuals entries, raw ParentRace entries).

    Entries stay unvalidated here; race_map() checks only the templates it uses.
    """
    templates = {}
    for _, element in ET.iterparse(path, events=("end",)):
        if element.tag != "node" or element.get("id") != "GameObjects":
            continue
        fields = _values(element)
        equipment = element.find("children/node[@id='Equipment']")
        visuals = tuple((_values(o).get("MapKey"),
                         tuple(v.get("value") for v in o.findall("children/node[@id='MapValue']/attribute[@id='Object']")),
                         len(o.findall("children/node[@id='MapValue']")))
                        for o in _objects(equipment, "Visuals"))
        parents = tuple((_values(o).get("MapKey"), _values(o).get("MapValue")) for o in _objects(equipment, "ParentRace"))
        key = _key(fields.get("MapKey"))
        entry = (fields.get("Name") or key, _key(fields.get("ParentTemplateId")), visuals, parents)
        templates[key] = None if key in templates else entry  # None marks an ambiguous duplicate
        element.clear()
    return templates


def equipment_node(map_key: str, path: Path | tuple[Path, ...] = ROOT_TEMPLATE_FILES) -> ET.Element:
    """A verbatim copy of the Equipment node of the vanilla root template with this MapKey.

    Everything inside it comes across (Slot nodes, the Visuals map, per-hairstyle maps, whatever else). With several
    files (Shared, then SharedDev) a template in a later file replaces one with the same MapKey, as the game's load
    order does. Raises ValueError if the file is missing, the MapKey is not found or the template has no Equipment.
    """
    paths = [Path(path)] if isinstance(path, (str, Path)) else [Path(p) for p in path]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise ValueError(f"Missing {', '.join(missing)}. equipment_from copies the vanilla template's Equipment node "
                         f"from this local extract. {EXTRACT_HINT}")
    wanted = _guid(map_key, "equipment_from")
    found = None
    for p in paths:
        with p.open("rb") as handle:
            for _, element in ET.iterparse(handle, events=("end",)):
                if element.tag != "node" or element.get("id") != "GameObjects":
                    continue
                if _key(_values(element).get("MapKey")) == wanted:
                    equipment = element.find("children/node[@id='Equipment']")
                    found = (copy.deepcopy(equipment) if equipment is not None else False)
                element.clear()
    if found is None:
        raise ValueError(f"equipment_from {wanted} is not the MapKey of any root template in "
                         f"{' + '.join(p.name for p in paths)}. {EXTRACT_HINT}")
    if found is False:
        raise ValueError(f"The root template {wanted} has no Equipment node to copy")
    return found


def race_map(parent_template: str, path: Path | tuple[Path, ...] = ROOT_TEMPLATE_FILES) -> RaceMap:
    """Find the race maps the parent template has, walking up ParentTemplateId.

    The Visuals map comes from the nearest template (the parent itself first) with a non-empty
    Equipment > Visuals; ParentRace from the nearest with non-empty ParentRace entries. With several
    files (Shared, then SharedDev), the chain may cross between them; a template in a later file
    replaces one with the same MapKey in an earlier file, as the game's load order does.
    """
    paths = [Path(path)] if isinstance(path, (str, Path)) else [Path(p) for p in path]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise ValueError(f"Missing {', '.join(missing)}. Custom meshes copy the parent template's full race map "
                         f"from this local extract; nothing is guessed without it. {EXTRACT_HINT}")
    templates = {}
    for p in paths:
        templates.update(_templates(p))
    path = " + ".join(p.name for p in paths)       # for the messages below
    visuals = parents = None
    chain = []
    key = _key(parent_template)
    while key and (visuals is None or parents is None):
        if key in chain:
            raise ValueError("ParentTemplateId cycle in root templates: " + " -> ".join(chain + [key]))
        chain.append(key)
        if key not in templates:
            role = "Parent template" if len(chain) == 1 else f"Ancestor of parent template {parent_template}"
            raise ValueError(f"{role} {key} is not in {path}. Check parent_template in outfit.json, "
                             f"or re-extract after a game update. {EXTRACT_HINT}")
        if templates[key] is None:
            raise ValueError(f"Template {key} appears more than once in {path}; its race map is ambiguous")
        name, ancestor, raw_visuals, raw_parents = templates[key]
        if visuals is None and raw_visuals:
            visuals = (name, raw_visuals)
        if parents is None and raw_parents:
            parents = (name, raw_parents)
        key = ancestor
    if visuals is None:
        names = " -> ".join(templates[k][0] for k in chain)
        raise ValueError(f"No template in the chain {names} defines Equipment > Visuals in {path}; "
                         "cannot write a complete race map for this parent")
    source, raw_visuals = visuals
    entries, seen = [], set()
    for race, objects, count in raw_visuals:
        race = _guid(race, f"{source} Visuals race")
        if race in seen:
            raise ValueError(f"{source} maps race {race} twice in Visuals")
        if len(objects) != count or not all(objects):
            raise ValueError(f"{source} has a Visuals entry for {race} without a visual Object")
        seen.add(race)
        entries.append((race, tuple(objects)))
    fallbacks, seen = [], set()
    for race, parent in (parents[1] if parents else ()):
        race = _guid(race, f"{parents[0]} ParentRace race")
        if race in seen:
            raise ValueError(f"{parents[0]} lists race {race} twice in ParentRace")
        seen.add(race)
        fallbacks.append((race, _guid(parent, f"{parents[0]} ParentRace value for {race}")))
    return RaceMap(source, tuple(entries), parents[0] if parents else None, tuple(fallbacks))
