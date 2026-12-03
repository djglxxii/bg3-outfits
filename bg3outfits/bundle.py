"""Combine authored outfit projects into one discoverable BG3 module."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

from .assets import content_dir
from .icons import (icon_cells, icon_files, gui_metadata, icon_source, container_icon_name, build_icon,
                    CONTAINER_FOLDER)
from .logo import logo_source, NAME as LOGO_NAME
from .imagemeta import clean_bytes
from .model import load, SLUG, FOLDER, version64, RACES
from .generate import metadata, installed_dependency
from .tools import config
from .xmlio import write

TREASURE_TABLE = "TUT_Chest_Potions"     # where the collection's container goes (model.py's default)
SUMMARY_LIMIT = 250     # characters in mod.io's summary, which the description repeats (docs/windows-workflow.md)


MANIFESTS = ("bundle.json", "collection.json")
RELEASE_VERSION = re.compile(r"\d+\.\d+\.\d+\.\d+")
FINGERPRINT = re.compile(r"[0-9a-f]{64}")
CONTAINER_FIELDS = {"name", "description", "template_uuid", "display_handle", "description_handle"}


def is_bundle(project: Path) -> bool:
    """A bundle merges item projects; a collection (collection.json) merges whole bundles."""
    return any((project / name).is_file() for name in MANIFESTS)


def is_collection(project: Path) -> bool:
    return (project / "collection.json").is_file()


def manifest_file(project: Path) -> Path:
    found = [project / name for name in MANIFESTS if (project / name).is_file()]
    if len(found) != 1:
        raise ValueError("A project has one bundle.json or one collection.json")
    return found[0]


def _check_module(data: dict) -> dict:
    folder = FOLDER.fullmatch(data["module"]) if isinstance(data["module"], str) else None
    if not folder or folder["name"] in {"Shared", "SharedDev", "Gustav", "GustavDev", "GustavX"}:
        raise ValueError("Invalid bundle module")
    for field in ("name", "author", "description"):
        if not isinstance(data[field], str) or not data[field].strip():
            raise ValueError(f"Bundle needs {field}")
    data["uuid"] = str(uuid.UUID(data["uuid"]))
    if data["uuid"] == str(uuid.UUID(int=0)):
        raise ValueError("Bundle UUID cannot be zero")
    if folder["uuid"] and folder["uuid"] != data["uuid"]:
        raise ValueError("A bundle folder named <Name>_<UUID> must carry the bundle's own UUID")
    version64(data["version"])
    return data


def _slugs(names, what: str) -> list[str]:
    if not isinstance(names, list) or not names or any(not isinstance(n, str) or not SLUG.fullmatch(n) for n in names):
        raise ValueError(f"{what} must be sibling project slugs")
    return names


def load_bundle(project: Path) -> dict:
    if is_collection(project):
        return load_collection(project)
    data = json.loads((project / "bundle.json").read_text(encoding="utf-8-sig"))
    fields = {"module", "name", "author", "description", "uuid", "version", "projects"}
    if not isinstance(data, dict) or set(data) != fields:
        raise ValueError("bundle.json needs module, name, author, description, uuid, version and projects")
    _check_module(data)
    names = _slugs(data["projects"], "Bundle projects")
    if len(set(names)) != len(names) or project.name in names:
        raise ValueError("Duplicate or recursive bundle projects")
    return data


def load_collection(project: Path) -> dict:
    """A collection: every listed outfit bundle in one module, their bags inside one container of its own.

    The members keep their item, template and bag identities, so an item from the collection is the same item
    as the one from the outfit's own mod (the user, 2026-11-29: "Same items")."""
    from .loot import HANDLE, COLOUR
    if (project / "bundle.json").is_file():
        raise ValueError("A project has one bundle.json or one collection.json")
    data = json.loads((project / "collection.json").read_text(encoding="utf-8-sig"))
    fields = {"module", "name", "author", "description", "uuid", "version", "bundles", "container"}
    if not isinstance(data, dict) or not fields <= set(data) <= fields | {"bodies", "released"}:
        raise ValueError("collection.json needs module, name, author, description, uuid, version, bundles "
                         "and container")
    _check_module(data)
    names = _slugs(data["bundles"], "Collection bundles")
    if len(set(names)) != len(names) or project.name in names:
        raise ValueError("Duplicate or recursive collection bundles")
    projects = []
    for name in names:
        member = project.parent / name
        if not (member / "bundle.json").is_file() or is_collection(member):
            raise ValueError(f"Collection member {name} is not an outfit bundle")
        projects += load_bundle(member)["projects"]
    if len(set(projects)) != len(projects):
        raise ValueError("Two collection bundles share an item project")
    container = data["container"]
    if not isinstance(container, dict) or not CONTAINER_FIELDS <= set(container) <= CONTAINER_FIELDS | {"icon_frame"}:
        raise ValueError("The collection container needs " + ", ".join(sorted(CONTAINER_FIELDS))
                         + " and may have an icon_frame")
    if "icon_frame" in container and (not isinstance(container["icon_frame"], str)
                                      or not COLOUR.fullmatch(container["icon_frame"])):
        raise ValueError("The collection container's icon_frame is a #RRGGBB colour")
    for field in ("name", "description"):
        if not isinstance(container[field], str) or not container[field].strip():
            raise ValueError(f"The collection container needs {field}")
    for field in ("display_handle", "description_handle"):
        if not isinstance(container[field], str) or not HANDLE.fullmatch(container[field]):
            raise ValueError(f"Invalid collection container {field}")
    container["template_uuid"] = str(uuid.UUID(container["template_uuid"]))
    if container["template_uuid"] == data["uuid"]:
        raise ValueError("The collection container needs its own template UUID")
    # Bodies the collection builds for a member, where it ships fewer than the member's own mod (the user,
    # 2026-12-01: the pack carries Derethee for Body Type 1 only; its other fits were an experiment, never released).
    bodies = data.setdefault("bodies", {})
    if not isinstance(bodies, dict):
        raise ValueError("Collection bodies map member projects to body lists")
    for name, listed in bodies.items():
        if name not in projects:
            raise ValueError(f"Collection bodies name {name!r}, which is not a member project")
        if not isinstance(listed, list) or not listed or any(b not in RACES for b in listed) or len(set(listed)) != len(listed):
            raise ValueError(f"Collection bodies for {name} must be a list of distinct body codes")
    # Each outfit as released (the user, 2026-12-03: the pack holds released outfits only and follows each release).
    released = data.get("released")
    if not isinstance(released, dict) or set(released) != set(names):
        raise ValueError("collection.json needs a released record for each bundle, and none for others: "
                         "run `python outfit.py pack-release <collection> <bundle> <version>`")
    for name, record in released.items():
        if (not isinstance(record, dict) or set(record) != {"version", "fingerprint"}
                or not isinstance(record["version"], str) or not RELEASE_VERSION.fullmatch(record["version"])
                or not isinstance(record["fingerprint"], str) or not FINGERPRINT.fullmatch(record["fingerprint"])):
            raise ValueError(f"The released record for {name} needs a version (1.0.0.23) and a fingerprint")
    data["projects"] = projects
    data["treasure_table"] = TREASURE_TABLE
    return data


def release_fingerprint(bundle: Path) -> str:
    """What a collection takes from an outfit: its item projects' sources. The bundle's own version, name, text
    and promo art are left out, as the collection uses none of them; a version raised after a publish changes
    nothing here."""
    from .build import source_hash
    digest = hashlib.sha256()
    for member in members(bundle):
        digest.update(member.name.encode("utf-8") + bytes(1) + bytes.fromhex(source_hash(member)))
    return digest.hexdigest()


def unreleased_changes(project: Path, m: dict) -> list[str]:
    """The collection's outfits whose sources changed since their recorded release."""
    return [name for name in m["bundles"]
            if release_fingerprint(project.parent / name) != m["released"][name]["fingerprint"]]


def record_release(project: Path, bundle: str, version: str) -> dict:
    """Record `bundle` as released at `version` in the collection, adding it if new; returns the record."""
    if not is_collection(project):
        raise ValueError(f"{project.name} is not a collection")
    if not RELEASE_VERSION.fullmatch(version):
        raise ValueError("The version is the outfit's released build, e.g. 1.0.0.23")
    member = project.parent / bundle
    if not (member / "bundle.json").is_file():
        raise ValueError(f"{bundle} is not an outfit bundle")
    path = project / "collection.json"
    original = path.read_text(encoding="utf-8-sig")
    data = json.loads(original)
    if bundle not in data["bundles"]:
        data["bundles"].append(bundle)
    record = {"version": version, "fingerprint": release_fingerprint(member)}
    data.setdefault("released", {})[bundle] = record
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    try:
        load_collection(project)
    except ValueError:
        path.write_text(original, encoding="utf-8")
        raise
    return record


def collection_icon(project: Path, m: dict) -> list[tuple[str, Path]]:
    """The collection container's icon cell: the single PNG in its art/container-icon/, or none (the backpack's)."""
    source = icon_source(project, CONTAINER_FOLDER)
    if source is None and m["container"].get("icon_frame"):
        raise ValueError(f"The collection container has an icon_frame, but {CONTAINER_FOLDER}/ holds no icon")
    return [(container_icon_name(m), source)] if source else []


def wardrobe(project: Path, m: dict) -> dict:
    """The collection's container as loot.json would give it, holding each member's bag (or loose item)."""
    from .loot import settings as loot_settings, bag_entry
    items = []
    for member in members(project):
        item, loot = load(member), loot_settings(member)
        if loot["delivery"] == "container":
            items.append(bag_entry(item))
        elif loot["delivery"] == "direct":
            items.append("ARM_" + item["module"])
    if not items:
        raise ValueError("No collection bundle delivers anything")
    container = {k: v for k, v in m["container"].items() if k != "icon_frame"}
    return dict(container, delivery="container", items=items, dependencies=[])


def collection_treasure(project: Path, m: dict, loot: dict) -> str:
    """The chest gets the collection's container; it holds the bags, and each bag still holds its pieces.
    The members' own chest entries are left out, so nothing lands loose in the chest."""
    from .loot import settings as loot_settings, treasure_tables, bag_contents
    text = treasure_tables(m, loot)
    for member in members(project):
        item, member_loot = load(member), loot_settings(member)
        if member_loot["delivery"] == "container":
            text += "\n" + bag_contents(item, member_loot)
    return text


def bundle_warnings(m: dict) -> list[str]:
    """What a build or a Toolkit sync should say without refusing: a description too long for mod.io's summary."""
    count = len(m["description"])
    if count <= SUMMARY_LIMIT:
        return []
    return [f"The bundle's description (the Mod Manager text) is {count} characters; the mod.io summary it should "
            f"match allows {SUMMARY_LIMIT}"]


def members(project: Path) -> list[Path]:
    data = load_bundle(project)
    paths = [(project.parent / name).resolve() for name in data["projects"]]
    if any(p.parent != project.parent.resolve() for p in paths):
        raise ValueError("Bundle members must stay in the projects directory")
    manifests = [load(p) for p in paths]
    for field in ("module", "uuid", "template_uuid", "display_handle", "description_handle"):
        if len({m[field] for m in manifests}) != len(manifests):
            raise ValueError(f"Bundle member {field} collision")
    return paths


def required_bundle_paths(project: Path, m: dict) -> set[str]:
    from .loot import settings as loot_settings
    module = m["module"]
    paths = {f"Mods/{module}/meta.lsx", f"Mods/{module}/Localization/English/english.xml",
             f"Localization/English/{module}.loca", f"Public/{module}/Stats/Generated/Data/Armor.txt",
             f"Public/{module}/Stats/Generated/TreasureTable.txt"}
    for member in members(project):
        item = load(member)
        paths.add(f'Public/{module}/RootTemplates/{item["template_uuid"]}.lsf')
        loot = loot_settings(member)
        if loot["delivery"] == "container":
            paths.add(f'Public/{module}/RootTemplates/{loot["template_uuid"]}.lsf')
            paths.add(f"Public/{module}/Stats/Generated/Data/Object.txt")
        cells = icon_cells(member, item)
        if cells:
            paths |= icon_files(item, bundle=module, names=[name for name, _ in cells])
    if is_collection(project):
        paths.add(f'Public/{module}/RootTemplates/{m["container"]["template_uuid"]}.lsf')
        paths.add(f"Public/{module}/Stats/Generated/Data/Object.txt")
        names = [name for name, _ in collection_icon(project, m)]
        if names:
            paths |= icon_files(m, names=names)
    return paths


def assemble(project: Path, m: dict, dep: dict) -> Path:
    """Merge converted member sources, preserving resource/item IDs and rewriting paths."""
    from .loot import settings as loot_settings
    src = project / "src"
    if src.exists():
        if src.resolve() != src or src.is_symlink() or src.is_junction() or not (src / ".outfits-generated").is_file():
            raise ValueError("Refusing to replace unowned or linked bundle src")
        shutil.rmtree(src)
    src.mkdir(parents=True)
    (src / ".outfits-generated").write_text("Generated bundle; edit bundle.json or collection.json and member sources.\n")
    module = m["module"]
    public = src / "Public" / module
    public.mkdir(parents=True)
    localization = ET.Element("contentList")
    handles = set()
    stats = {}
    treasures = []
    dependencies = {}
    paths = members(project)
    member_ids = {load(p)["uuid"] for p in paths}
    for member in paths:
        item = load(member)
        old = item["module"]
        member_src = member / "src"
        member_public = member_src / "Public" / old
        if not (member_src / ".outfits-generated").is_file():
            raise ValueError("Build member sources before assembling the bundle")
        for path in sorted(member_public.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(member_public)
            if relative.parts[0] == "Assets":
                target = public / "Assets" / old / Path(*relative.parts[1:])
            elif relative.parts[0] == "Content":
                # Member banks merge into the bundle's [PAK]_ folder; other [PAK]_ folders (the
                # icon sheet's [PAK]_UI) keep their place. Each file gains its member's prefix.
                own = relative.parts[1:-1] in ((), (f"[PAK]_{old}",))
                folder = src / content_dir(module) if own else public.joinpath(*relative.parts[:-1])
                target = folder / (old + "_" + relative.name)
            elif relative.parts[:3] == ("Stats", "Generated", "Data"):
                stats.setdefault(relative.name, []).append(path.read_text(encoding="utf-8"))
                continue
            elif relative.as_posix() == "Stats/Generated/TreasureTable.txt":
                treasures.append(path.read_text(encoding="utf-8"))
                continue
            else:
                target = public / relative
            if target.exists():
                raise ValueError(f"Bundle path collision: {target}")
            if path.suffix == ".lsx":
                tree = ET.parse(path)
                for attr in tree.findall(".//attribute"):
                    value = attr.get("value", "")
                    prefix = f"Public/{old}/Assets/"
                    if value.startswith(prefix):
                        attr.set("value", f"Public/{module}/Assets/{old}/" + value[len(prefix):])
                    elif relative.parts[0] == "GUI" and attr.get("id") == "Path" and value.startswith("Assets/"):
                        # An icon index names its sheet relative to Public/<Module>/.
                        attr.set("value", f"Assets/{old}/" + value[len("Assets/"):])
                write(target, tree.getroot())
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
        # Loose tooltip and controller icons, looked up by icon name under the module's own GUI folder.
        member_gui = member_src / "Mods" / old / "GUI"
        for path in sorted(member_gui.rglob("*")) if member_gui.is_dir() else []:
            if path.is_file() and path.name != "metadata.lsx":     # rewritten once for the bundle below
                target = src / "Mods" / module / "GUI" / path.relative_to(member_gui)
                if target.exists():
                    raise ValueError(f"Bundle path collision: {target}")
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
        for content in ET.parse(member_src / f"Mods/{old}/Localization/English/english.xml").getroot():
            handle = content.get("contentuid")
            if handle in handles:
                raise ValueError("Duplicate localization handle in bundle")
            handles.add(handle)
            localization.append(content)
        for dependency in loot_settings(member)["dependencies"]:
            if dependency["UUID"] not in member_ids:
                dependencies[dependency["UUID"]] = dependency
    if is_collection(project):
        from .loot import container_template, container_stats
        loot = wardrobe(project, m)
        target = public / f'RootTemplates/{loot["template_uuid"]}.lsx'
        if target.exists():
            raise ValueError("The collection container's template UUID is already a member's")
        cells = collection_icon(project, m)
        if cells:
            with tempfile.TemporaryDirectory(prefix="build-", dir=project) as temporary:
                build_icon(project, m, src, Path(temporary), cells, m["container"].get("icon_frame"))
        write(target, container_template(m, loot, cells[0][0] if cells else None))
        stats.setdefault("Object.txt", []).append(container_stats(m, loot))
        for field, handle in (("name", "display_handle"), ("description", "description_handle")):
            if loot[handle] in handles:
                raise ValueError("Duplicate localization handle in bundle")
            handles.add(loot[handle])
            ET.SubElement(localization, "content", contentuid=loot[handle], version="1").text = loot[field]
        treasures = [collection_treasure(project, m, loot)]
    for name, fragments in stats.items():
        target = public / "Stats/Generated/Data" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(fragments), encoding="utf-8")
    (public / "Stats/Generated/TreasureTable.txt").write_text("\n".join(treasures), encoding="utf-8")
    if (src / "Mods" / module / "GUI").is_dir():
        write(src / "Mods" / module / "GUI/metadata.lsx", gui_metadata(src / "Mods" / module / "GUI"))
    write(src / f"Mods/{module}/meta.lsx", metadata(m, dep, dependencies.values()))
    logo = logo_source(project)     # the bundle's own; member logos stay with their members
    if logo:
        (src / f"Mods/{module}/{LOGO_NAME}").write_bytes(clean_bytes(logo))     # without the art's metadata
    write(src / f"Mods/{module}/Localization/English/english.xml", localization)
    write(src / f"Localization/English/{module}.xml", localization)
    return src


def build_bundle(project: Path, *, source_only=False, settings=None) -> Path:
    from .build import build, pack_sources
    m = load_bundle(project)
    for warning in bundle_warnings(m):
        print(f"Warning: {warning}", file=sys.stderr)
    if is_collection(project):
        changed = unreleased_changes(project, m)
        if changed:
            raise ValueError(", ".join(changed) + " changed since the release recorded in collection.json. The pack "
                             "carries released outfits only: release the change, then run `python outfit.py "
                             "pack-release <collection> <bundle> <version>`, or put the outfit's source back")
    settings = settings or config()
    dep = installed_dependency(settings)
    for member in members(project):
        build(member, source_only=True, settings=settings, bodies=m.get("bodies", {}).get(member.name))
    src = assemble(project, m, dep)
    if source_only:
        return src
    with tempfile.TemporaryDirectory(prefix="build-", dir=project) as temporary:
        return pack_sources(project, m, src, Path(temporary), dep)
