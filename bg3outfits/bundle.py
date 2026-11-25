"""Combine authored outfit projects into one discoverable BG3 module."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

from .assets import content_dir
from .icons import icon_cells, icon_files, gui_metadata
from .logo import logo_source, NAME as LOGO_NAME
from .imagemeta import clean_bytes
from .model import load, SLUG, FOLDER, version64
from .generate import metadata, installed_dependency
from .tools import config
from .xmlio import write

SUMMARY_LIMIT = 250     # characters in mod.io's summary, which the description repeats (docs/windows-workflow.md)


def load_bundle(project: Path) -> dict:
    data = json.loads((project / "bundle.json").read_text(encoding="utf-8-sig"))
    fields = {"module", "name", "author", "description", "uuid", "version", "projects"}
    if not isinstance(data, dict) or set(data) != fields:
        raise ValueError("bundle.json needs module, name, author, description, uuid, version and projects")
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
    names = data["projects"]
    if not isinstance(names, list) or not names or any(not isinstance(n, str) or not SLUG.fullmatch(n) for n in names):
        raise ValueError("Bundle projects must be sibling project slugs")
    if len(set(names)) != len(names) or project.name in names:
        raise ValueError("Duplicate or recursive bundle projects")
    return data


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
    (src / ".outfits-generated").write_text("Generated bundle; edit bundle.json and member sources.\n")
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
    settings = settings or config()
    dep = installed_dependency(settings)
    for member in members(project):
        build(member, source_only=True, settings=settings)
    src = assemble(project, m, dep)
    if source_only:
        return src
    with tempfile.TemporaryDirectory(prefix="build-", dir=project) as temporary:
        return pack_sources(project, m, src, Path(temporary), dep)
