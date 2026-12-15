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
from .dds import cap_texture
from .icons import (icon_cells, icon_files, gui_metadata, icon_source, container_icon_name, build_icon,
                    CONTAINER_FOLDER)
from .logo import logo_source, NAME as LOGO_NAME
from .imagemeta import clean_bytes
from .model import load, SLUG, FOLDER, version64, stats_id
from .generate import metadata, installed_dependency
from .tools import config, divine, package_paths
from .xmlio import write, attributes

TREASURE_TABLE = "TUT_Chest_Potions"     # where the collection's container goes (model.py's default)
SUMMARY_LIMIT = 250     # characters in mod.io's summary, which the description repeats (docs/windows-workflow.md)


MANIFESTS = ("bundle.json", "collection.json")
RELEASE_VERSION = re.compile(r"\d+\.\d+\.\d+\.\d+")
SHA256 = re.compile(r"[0-9a-f]{64}")
RELEASES = "releases"        # a collection's copies of its outfits' released paks (git-ignored, as every pak)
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
    """A collection: every listed outfit in one module, their bags inside one container of its own.

    Each outfit comes from its released pak, as players have it (the user, 2026-12-03: the pack holds released
    outfits only, and the currently released version of each). The outfits keep their item, template and bag
    identities, so an item from the collection is the same item as the one from the outfit's own mod (the user,
    2026-11-29: "Same items")."""
    from .loot import HANDLE, COLOUR
    if (project / "bundle.json").is_file():
        raise ValueError("A project has one bundle.json or one collection.json")
    data = json.loads((project / "collection.json").read_text(encoding="utf-8-sig"))
    fields = {"module", "name", "author", "description", "uuid", "version", "bundles", "container", "released"}
    if not isinstance(data, dict) or not fields <= set(data) <= fields | {"max_texture"}:
        raise ValueError("collection.json needs module, name, author, description, uuid, version, bundles, "
                         "container and released, and may have max_texture")
    limit = data.get("max_texture")
    if limit is not None and (not isinstance(limit, int) or isinstance(limit, bool) or limit < 256
                              or limit & (limit - 1)):
        raise ValueError("collection.json max_texture is a power of two of at least 256 (2048 for 2K textures)")
    _check_module(data)
    names = _slugs(data["bundles"], "Collection bundles")
    if len(set(names)) != len(names) or project.name in names:
        raise ValueError("Duplicate or recursive collection bundles")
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
    released = data["released"]
    if not isinstance(released, dict) or set(released) != set(names):
        raise ValueError("collection.json needs a released record for each bundle, and none for others: "
                         "run `python outfit.py pack-release <collection> <bundle> <version>`")
    for name, record in released.items():
        if (not isinstance(record, dict) or set(record) != {"version", "pak", "sha256"}
                or not isinstance(record["version"], str) or not RELEASE_VERSION.fullmatch(record["version"])
                or not isinstance(record["sha256"], str) or not SHA256.fullmatch(record["sha256"])
                or record["pak"] != f"{RELEASES}/{name}-{record['version']}.pak"):
            raise ValueError(f"The released record for {name} needs its version (1.0.0.23), its pak "
                             f"({RELEASES}/{name}-<version>.pak) and the pak's sha256")
    data["treasure_table"] = TREASURE_TABLE
    return data


def release_meta(pak: Path) -> tuple[str, str, int]:
    """A released pak's module folder, UUID and Version64, read from its own meta.lsx."""
    folders = {p.split("/")[1] for p in package_paths(pak) if p.startswith("Mods/") and p.endswith("/meta.lsx")}
    if len(folders) != 1:
        raise ValueError(f"{pak.name} is not a single-module pak")
    folder = folders.pop()
    with tempfile.TemporaryDirectory(prefix="outfits-meta-") as temporary:
        meta = Path(temporary) / "meta.lsx"
        divine("-a", "extract-single-file", "-s", pak.resolve(), "-d", meta.resolve(), "-f", f"Mods/{folder}/meta.lsx")
        info = ET.parse(meta).find(".//node[@id='ModuleInfo']")
    values = attributes(info) if info is not None else {}
    if "UUID" not in values or "Version64" not in values:
        raise ValueError(f"{pak.name} has no module UUID or version")
    return folder, values["UUID"].lower(), int(values["Version64"])


def record_release(project: Path, bundle: str, version: str, pak: Path | None = None) -> dict:
    """Keep `bundle`'s released pak (by default the installed one) in the collection's releases/ and record it,
    adding the outfit if new; returns the record. The pak must be the outfit's own module at `version`."""
    if not is_collection(project):
        raise ValueError(f"{project.name} is not a collection")
    if not RELEASE_VERSION.fullmatch(version):
        raise ValueError("The version is the outfit's released build, e.g. 1.0.0.23")
    member = project.parent / bundle
    if not (member / "bundle.json").is_file() or is_collection(member):
        raise ValueError(f"{bundle} is not an outfit bundle")
    own = load_bundle(member)
    pak = Path(pak) if pak else Path(config()["mod_dir"]) / (own["module"] + ".pak")
    if not pak.is_file():
        raise ValueError(f"No released pak at {pak}")
    folder, module_uuid, version_64 = release_meta(pak)
    if module_uuid != own["uuid"].lower():
        raise ValueError(f"{pak.name} is not {bundle}'s module ({own['uuid']})")
    if version_64 != version64([int(n) for n in version.split(".")]):
        raise ValueError(f"{pak.name} is not version {version}")
    relative = f"{RELEASES}/{bundle}-{version}.pak"
    target = project / relative
    digest = hashlib.sha256(pak.read_bytes()).hexdigest()
    if target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{relative} already holds a different pak")
    path = project / "collection.json"
    original = path.read_text(encoding="utf-8-sig")
    data = json.loads(original)
    if bundle not in data["bundles"]:
        data["bundles"].append(bundle)
    record = {"version": version, "pak": relative, "sha256": digest}
    data.setdefault("released", {})[bundle] = record
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    try:
        load_collection(project)
    except ValueError:
        path.write_text(original, encoding="utf-8")
        raise
    if not target.is_file():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(pak, target)
    return record


def release_paks(project: Path, m: dict) -> dict[str, Path]:
    """Each outfit's recorded pak, checked against its recorded sha256."""
    paks = {}
    for name in m["bundles"]:
        record = m["released"][name]
        pak = project / record["pak"]
        if not pak.is_file():
            raise ValueError(f"{record['pak']} is missing: run `python outfit.py pack-release {project.name} {name} "
                             f"{record['version']}` with that release's pak")
        if hashlib.sha256(pak.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError(f"{record['pak']} is not the pak recorded for {name}")
        paks[name] = pak
    return paks


def open_release(pak: Path, scratch: Path) -> tuple[Path, str]:
    """Extract a released pak with its resources as LSX, as a build stages them; returns the root and module folder."""
    root = scratch / pak.stem
    divine("-a", "extract-package", "-s", pak.resolve(), "-d", root.resolve())
    if any(root.rglob("*.lsf")):
        divine("-a", "convert-resources", "-s", root.resolve(), "-d", root.resolve(), "-i", "lsf", "-o", "lsx")
        for path in root.rglob("*.lsf"):
            path.unlink()
    return root, released_folder(root)


def released_folder(root: Path) -> str:
    folders = [p.parent.name for p in (root / "Mods").glob("*/meta.lsx")]
    if len(folders) != 1:
        raise ValueError(f"{root.name} is not a single-module release")
    return folders[0]


def merge_release(root: Path, folder: str, module: str, src: Path, max_texture: int | None = None
                  ) -> tuple[list[str], dict[str, str], ET.Element]:
    """Move one released outfit into the collection's src: its files under the collection's own folders, with
    every Public/<its folder>/ path renamed. Returns what it delivered to the chest, its stats fragments by file
    and treasure tables (the chest's own table left out), and its localization. With `max_texture`, each texture
    under Public/ larger than that keeps only its mip levels that fit (the icons under Mods/ are left alone)."""
    public = src / "Public" / module
    stats: dict[str, str] = {}
    treasure = ""
    delivered: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        parts = relative.parts
        if parts[:2] == ("Mods", folder):
            rest = parts[2:]
            if rest[0] == "GUI" and rest[-1] not in ("metadata.lsx", "metadata.lsf"):
                target = src / "Mods" / module / Path(*rest)
            elif rest in (("meta.lsx",), (LOGO_NAME,), ("GUI", "metadata.lsx"), ("GUI", "metadata.lsf"),
                          ("Localization", "English", "english.xml")):
                continue      # the collection writes its own; the text is merged below
            else:
                raise ValueError(f"Unexpected file in the {folder} release: {relative.as_posix()}")
        elif parts[:1] == ("Localization",):
            continue          # the top-level LOCA, which repeats english.xml
        elif parts[:2] == ("Public", folder):
            rest = parts[2:]
            if rest[:3] == ("Stats", "Generated", "Data"):
                stats[rest[3]] = path.read_text(encoding="utf-8")
                continue
            if rest == ("Stats", "Generated", "TreasureTable.txt"):
                for table in re.split(r'(?=^new treasuretable ")', path.read_text(encoding="utf-8"), flags=re.M):
                    name = re.match(r'new treasuretable "([^"]+)"', table)
                    if not name:
                        continue
                    if name[1] == TREASURE_TABLE:
                        delivered += re.findall(r'^object category "I_([^"]+)"', table, flags=re.M)
                    else:
                        treasure += table.rstrip() + "\n\n"
                continue
            if rest[0] == "Content" and len(rest) == 3 and rest[1].startswith("[PAK]_"):
                target = src / content_dir(module) / rest[2]       # the outfit's banks join the collection's
            else:
                target = public / Path(*rest)
        else:
            raise ValueError(f"Unexpected file in the {folder} release: {relative.as_posix()}")
        if target.exists():
            raise ValueError(f"Collection path collision: {target}")
        if path.suffix == ".lsx":
            tree = ET.parse(path)
            for attribute in tree.iter("attribute"):
                value = attribute.get("value", "")
                if value.startswith(f"Public/{folder}/"):
                    attribute.set("value", f"Public/{module}/" + value[len(f"Public/{folder}/"):])
                if folder in attribute.get("value", ""):
                    raise ValueError(f"{relative.as_posix()} names {folder} outside a Public path")
            write(target, tree.getroot())
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            if max_texture and parts[0] == "Public" and target.suffix.lower() == ".dds":
                cap_texture(target, max_texture)
    if not delivered:
        raise ValueError(f"The {folder} release puts nothing in the {TREASURE_TABLE}")
    text = ET.parse(root / f"Mods/{folder}/Localization/English/english.xml").getroot()
    return delivered, {"stats": stats, "treasure": treasure}, text


def release_dependencies(root: Path, folder: str, dep: dict) -> None:
    """A released outfit may depend on the game's own module only; the collection declares that itself."""
    meta = ET.parse(root / f"Mods/{folder}/meta.lsx")
    for node in meta.iter("node"):
        if node.get("id") == "ModuleShortDesc":
            if attributes(node).get("UUID", "").lower() != dep["UUID"].lower():
                raise ValueError(f"The {folder} release depends on another mod, which a collection can't carry yet")


def collection_icon(project: Path, m: dict) -> list[tuple[str, Path]]:
    """The collection container's icon cell: the single PNG in its art/container-icon/, or none (the backpack's)."""
    source = icon_source(project, CONTAINER_FOLDER)
    if source is None and m["container"].get("icon_frame"):
        raise ValueError(f"The collection container has an icon_frame, but {CONTAINER_FOLDER}/ holds no icon")
    return [(container_icon_name(m), source)] if source else []


def wardrobe(m: dict, items: list[str]) -> dict:
    """The collection's container as loot.json would give it, holding what each release put in the chest."""
    if not items:
        raise ValueError("No collection release delivers anything")
    container = {k: v for k, v in m["container"].items() if k != "icon_frame"}
    return dict(container, delivery="container", items=items, dependencies=[])


def assemble_collection(project: Path, m: dict, dep: dict, releases: dict[str, tuple[Path, str]]) -> Path:
    """The collection's src: every release moved in, then its own container in the chest holding their bags.
    Nothing of a release lands loose in the chest."""
    from .loot import container_template, container_stats, treasure_tables
    src = _fresh_src(project)
    module = m["module"]
    public = src / "Public" / module
    public.mkdir(parents=True)
    localization = ET.Element("contentList")
    handles: set[str] = set()
    stats: dict[str, list[str]] = {}
    items: list[str] = []
    tables = ""
    for name in m["bundles"]:
        root, folder = releases[name]
        release_dependencies(root, folder, dep)
        delivered, parts, text = merge_release(root, folder, module, src, m.get("max_texture"))
        items += delivered
        tables += parts["treasure"]
        for file, fragment in parts["stats"].items():
            stats.setdefault(file, []).append(fragment)
        for content in text:
            if content.get("contentuid") in handles:
                raise ValueError("Duplicate localization handle in collection")
            handles.add(content.get("contentuid"))
            localization.append(content)
    loot = wardrobe(m, items)
    target = public / f'RootTemplates/{loot["template_uuid"]}.lsx'
    if target.exists():
        raise ValueError("The collection container's template UUID is already a release's")
    cells = collection_icon(project, m)
    if cells:
        with tempfile.TemporaryDirectory(prefix="build-", dir=project) as temporary:
            build_icon(project, m, src, Path(temporary), cells, m["container"].get("icon_frame"))
    write(target, container_template(m, loot, cells[0][0] if cells else None))
    stats.setdefault("Object.txt", []).append(container_stats(m, loot))
    for field, handle in (("name", "display_handle"), ("description", "description_handle")):
        if loot[handle] in handles:
            raise ValueError("Duplicate localization handle in collection")
        handles.add(loot[handle])
        ET.SubElement(localization, "content", contentuid=loot[handle], version="1").text = loot[field]
    for file, fragments in stats.items():
        target = public / "Stats/Generated/Data" / file
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(fragments), encoding="utf-8")
    (public / "Stats/Generated/TreasureTable.txt").write_text(treasure_tables(m, loot) + "\n" + tables,
                                                              encoding="utf-8")
    _finish_src(project, m, src, dep, [], localization)
    return src


def bundle_warnings(m: dict) -> list[str]:
    """What a build or a Toolkit sync should say without refusing: a description too long for mod.io's summary."""
    count = len(m["description"])
    if count <= SUMMARY_LIMIT:
        return []
    return [f"The bundle's description (the Mod Manager text) is {count} characters; the mod.io summary it should "
            f"match allows {SUMMARY_LIMIT}"]


def members(project: Path) -> list[Path]:
    """A bundle's item projects. A collection has none of its own: it holds released paks."""
    if is_collection(project):
        raise ValueError("A collection holds released outfits, not item projects")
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
    if is_collection(project):
        # Each release's templates, now under the collection's folder, and the collection's own container.
        for pak in release_paks(project, m).values():
            for path in package_paths(pak):
                parts = path.split("/")
                if parts[0] == "Public" and parts[2:3] == ["RootTemplates"]:
                    paths.add(f"Public/{module}/" + "/".join(parts[2:]))
        paths.add(f'Public/{module}/RootTemplates/{m["container"]["template_uuid"]}.lsf')
        paths.add(f"Public/{module}/Stats/Generated/Data/Object.txt")
        names = [name for name, _ in collection_icon(project, m)]
        if names:
            paths |= icon_files(m, names=names)
        return paths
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
    return paths


def _fresh_src(project: Path) -> Path:
    src = project / "src"
    if src.exists():
        if src.resolve() != src or src.is_symlink() or src.is_junction() or not (src / ".outfits-generated").is_file():
            raise ValueError("Refusing to replace unowned or linked bundle src")
        shutil.rmtree(src)
    src.mkdir(parents=True)
    (src / ".outfits-generated").write_text("Generated bundle; edit bundle.json or collection.json and member sources.\n")
    return src


def _finish_src(project: Path, m: dict, src: Path, dep: dict, dependencies, localization: ET.Element) -> None:
    """The bundle's icon index, metadata, publish logo and localization, written once for all its members."""
    module = m["module"]
    if (src / "Mods" / module / "GUI").is_dir():
        write(src / "Mods" / module / "GUI/metadata.lsx", gui_metadata(src / "Mods" / module / "GUI"))
    write(src / f"Mods/{module}/meta.lsx", metadata(m, dep, dependencies))
    logo = logo_source(project)     # the bundle's own; member logos stay with their members
    if logo:
        (src / f"Mods/{module}/{LOGO_NAME}").write_bytes(clean_bytes(logo))     # without the art's metadata
    write(src / f"Mods/{module}/Localization/English/english.xml", localization)
    write(src / f"Localization/English/{module}.xml", localization)


def chest_twice(paths: list[Path]) -> list[str]:
    """Items a member's container holds that their own project also drops loose in the chest. A project without
    loot.json delivers itself straight into the chest; Pop Princess 1.0.0.21 shipped its Modest Tee and Skirt that
    way, in the backpack and loose beside it."""
    from .loot import settings as loot_settings
    loose, bagged = set(), set()
    for member in paths:
        loot = loot_settings(member)
        if loot["delivery"] == "direct":
            loose.add(stats_id(load(member)))
        elif loot["delivery"] == "container":
            bagged.update(loot["items"])
    return sorted(loose & bagged)


def assemble(project: Path, m: dict, dep: dict) -> Path:
    """Merge converted member sources, preserving resource/item IDs and rewriting paths."""
    from .loot import settings as loot_settings
    if is_collection(project):
        raise ValueError("A collection is assembled from its releases (assemble_collection)")
    src = _fresh_src(project)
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
    twice = chest_twice(paths)
    if twice:
        raise ValueError(f"{', '.join(twice)} would be in the chest twice, in a member's container and loose: "
                         'give its project a loot.json of {"delivery": "none"}')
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
    for name, fragments in stats.items():
        target = public / "Stats/Generated/Data" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(fragments), encoding="utf-8")
    (public / "Stats/Generated/TreasureTable.txt").write_text("\n".join(treasures), encoding="utf-8")
    share_textures(src, module, [load(p)["module"] for p in paths])
    _finish_src(project, m, src, dep, dependencies.values(), localization)
    return src


def share_textures(src: Path, module: str, order: list[str] = ()) -> int:
    """Members whose DDS files are byte for byte the same keep one: the first member's file and texture resource stay
    (first in `order`, the members' asset folders in the bundle's order, so the item the maps belong to keeps them and
    its released paths: Mosh Pit's Top before the Crop Top split from it, 2026-12-15; then by path),
    the others' resources are dropped and every reference to their IDs is pointed at the kept one. So items split from
    one garment on the same maps (material.json "textures_from") add no texture weight to the pak (the Tangerine Tide
    Tee and Skirt, 2026-12-14), as bodies of one item already share (assets.build_assets). Returns the files dropped."""
    import hashlib
    banks = [f for f in src.rglob("*.lsx")]
    resources = {}                                   # SourceFile -> [(bank file, resource node, its ID)]
    trees = {}
    for bank in banks:
        tree = ET.parse(bank)
        found = False
        for node in tree.iter("node"):
            if node.get("id") != "Resource":
                continue
            values = {a.get("id"): a.get("value") for a in node.findall("attribute")}
            source = values.get("SourceFile") or ""
            if source.upper().endswith(".DDS") and values.get("ID"):
                resources.setdefault(source, []).append((bank, node, values["ID"]))
                found = True
        if found:
            trees[bank] = tree
    kept = {}                                        # digest -> (SourceFile, ID)
    renames = {}                                     # dropped ID -> kept ID
    dropped = []
    root = src / "Public" / module / "Assets"
    rank = {folder: i for i, folder in enumerate(order)}

    def first(source):
        folder = source.split(f"Public/{module}/Assets/", 1)[-1].split("/", 1)[0]
        return (rank.get(folder, len(rank)), source)

    for source in sorted(resources, key=first):
        rel = source.split(f"Public/{module}/Assets/", 1)
        if len(rel) != 2 or not (root / rel[1]).is_file():
            continue
        dds = root / rel[1]
        digest = hashlib.sha256(dds.read_bytes()).hexdigest()
        if digest not in kept:
            kept[digest] = (source, resources[source][0][2])
            continue
        for bank, node, rid in resources[source]:
            renames[rid] = kept[digest][1]
            for parent in trees[bank].iter():
                if node in list(parent):
                    parent.remove(node)
                    break
        dds.unlink()
        dropped.append(source)
    if not renames:
        return 0
    for bank, tree in trees.items():
        write(bank, tree.getroot())
    for bank in banks:
        text = bank.read_text(encoding="utf-8")
        new = text
        for old, keep in renames.items():
            new = new.replace(f'"{old}"', f'"{keep}"')
        if new != text:
            bank.write_text(new, encoding="utf-8")
    print(f"Shared textures: {len(dropped)} duplicate DDS file(s) dropped", file=sys.stderr)
    return len(dropped)


def build_bundle(project: Path, *, source_only=False, settings=None) -> Path:
    from .build import build, pack_sources
    m = load_bundle(project)
    for warning in bundle_warnings(m):
        print(f"Warning: {warning}", file=sys.stderr)
    settings = settings or config()
    dep = installed_dependency(settings)
    with tempfile.TemporaryDirectory(prefix="build-", dir=project) as temporary:
        scratch = Path(temporary)
        if is_collection(project):
            from .madebefore import owed, notice
            pairs = owed(project)
            if pairs:
                print(f"Warning: {notice(pairs)}", file=sys.stderr)
            # A collection builds nothing from its outfits' sources: it takes each one's released pak.
            releases = {name: open_release(pak, scratch / "releases")
                        for name, pak in release_paks(project, m).items()}
            src = assemble_collection(project, m, dep, releases)
        else:
            for member in members(project):
                build(member, source_only=True, settings=settings)
            src = assemble(project, m, dep)
        if source_only:
            return src
        return pack_sources(project, m, src, scratch / "pack", dep)
