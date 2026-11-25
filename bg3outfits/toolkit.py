"""Copy a verified build into the Larian Toolkit's project workspace, for Publish Local and mod.io.

The Toolkit packs its workspace verbatim from the game's Data folder: Public/<Folder> and Mods/<Folder>
(Bagception's handbook, 2026-09). The sync copies what the verified pak ships into those two folders,
exactly, so a Publish Local packs the files this repository built and checked. It never deletes; it
reports workspace files the pak does not have, because the Toolkit would pack those too.

The Toolkit owns the module's meta.lsx (PublishVersion, dependency MD5s, the build number it bumps on
each Publish Local). The sync keeps that file and sets only the name, author, description and version.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

from .bundle import bundle_warnings
from .logo import logo_path, TOOLKIT_THUMBNAIL
from .model import FOLDER
from .tools import config, decode, divine
from .xmlio import attributes, write

TOOLKIT_PROCESS = "glasses.exe"     # the Toolkit's executable (bg3-data MCP, toolkit_ui.py)
META_FIELDS = ("Name", "Author", "Description", "Version64")


def toolkit_running() -> bool:
    result = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, shell=False)
    if result.returncode:
        raise RuntimeError("Cannot check whether the Toolkit is running")
    return any(line.lower().startswith(f'"{TOOLKIT_PROCESS}",') for line in decode(result.stdout).splitlines())


def workspace(m: dict, data: Path) -> dict[str, Path]:
    """The Toolkit folders this module owns under the game's Data folder."""
    folder = FOLDER.fullmatch(m["module"])
    if not folder or folder["uuid"] != m["uuid"]:
        raise ValueError("The Toolkit names a module <Name>_<UUID>. Create the Toolkit project and adopt "
                         "its folder in bundle.json or outfit.json before syncing")
    module = m["module"]
    return {"Projects": data / "Projects" / module, "Mods": data / "Mods" / module,
            "Public": data / "Public" / module}


def toolkit_meta(m: dict, places: dict[str, Path]) -> ET.Element:
    """The Toolkit's own meta.lsx for this module, after checking it describes the same module."""
    project = places["Projects"] / "meta.lsx"
    meta = places["Mods"] / "meta.lsx"
    if not project.is_file() or not meta.is_file():
        raise ValueError(f"No Toolkit project for {m['module']}: create it in the Toolkit first")
    root = ET.parse(project).find(".//region[@id='MetaData']/node[@id='root']")
    if root is None or attributes(root).get("Module", "").lower() != m["uuid"]:
        raise ValueError(f"{project} belongs to another module")
    document = ET.parse(meta).getroot()
    info = document.find(".//node[@id='ModuleInfo']")
    if info is None:
        raise ValueError(f"{meta} has no ModuleInfo")
    data = attributes(info)
    if data.get("UUID", "").lower() != m["uuid"] or data.get("Folder") != m["module"]:
        raise ValueError(f"{meta} belongs to another module")
    return document


def merged_meta(document: ET.Element, built: ET.Element) -> ET.Element:
    """The Toolkit's meta.lsx with the built module's name, author, description and version."""
    info = document.find(".//node[@id='ModuleInfo']")
    ours = attributes(built.find(".//node[@id='ModuleInfo']"))
    def dependencies(root):
        return {attributes(n)["UUID"].lower() for n in
                root.findall(".//node[@id='Dependencies']/children/node[@id='ModuleShortDesc']")}
    if dependencies(document) != dependencies(built):
        raise ValueError("The Toolkit project's dependencies differ from the build's; set them in the Toolkit's "
                         "Project Settings to: " + ", ".join(sorted(dependencies(built))))
    current = int(attributes(info).get("Version64", "0"))
    if int(ours["Version64"]) < current:
        raise ValueError("The Toolkit's version is newer than the build's (each Publish Local adds one to the "
                         "build number). Raise the version in bundle.json or outfit.json and rebuild")
    for field in META_FIELDS:
        node = info.find(f"attribute[@id='{field}']")
        if node is None:
            node = ET.SubElement(info, "attribute", id=field,
                                 type="int64" if field == "Version64" else "LSString")
        node.set("value", ours[field])
    return document


def paired(source: Path, target: Path) -> tuple[Path, Path, str]:
    if not target.exists():
        return source, target, "new"
    return source, target, "same" if target.read_bytes() == source.read_bytes() else "changed"


def plan(m: dict, pak: Path, places: dict[str, Path], scratch: Path) -> tuple[list, list, ET.Element]:
    """Extract the pak and pair each file with its place in the workspace.

    Returns (copies, extras, meta): copies are (source, target, state) with state new/changed/same;
    extras are workspace files the pak lacks; meta is the merged meta.lsx document.
    """
    divine("-a", "extract-package", "-s", pak.resolve(), "-d", scratch.resolve())
    module = m["module"]
    copies = []
    built_meta = None
    for path in sorted(p for p in scratch.rglob("*") if p.is_file()):
        relative = path.relative_to(scratch)
        top, *rest = relative.parts
        if relative.as_posix() == f"Mods/{module}/meta.lsx":
            built_meta = ET.parse(path).getroot()
            continue
        if top == "Localization":
            # The Toolkit packs only Mods/<Folder>/Localization; the pak carries the same strings there.
            continue
        if top not in ("Public", "Mods") or not rest or rest[0] != module:
            raise ValueError(f"Unexpected file in the pak: {relative.as_posix()}")
        copies.append(paired(path, places[top].joinpath(*rest[1:])))
        if relative.as_posix() == logo_path(m):
            # The Toolkit shows the project with the same image (Bagception's Projects/<Folder>/thumbnail.png).
            copies.append(paired(path, places["Projects"] / TOOLKIT_THUMBNAIL))
    if built_meta is None:
        raise ValueError("The pak has no meta.lsx")
    wanted = {target for _, target, _ in copies} | {places["Mods"] / "meta.lsx"}
    extras = sorted(p for place in ("Public", "Mods") for p in places[place].rglob("*")
                    if p.is_file() and p not in wanted)
    meta = merged_meta(toolkit_meta(m, places), built_meta)
    return copies, extras, meta


def sync(project: Path, *, apply: bool = False) -> str:
    from .deploy import game_running, verified_build
    m, pak = verified_build(project, "syncing to the Toolkit")
    settings = config()
    data = Path(settings["game_dir"]) / "Data"
    places = workspace(m, data)
    if apply and (game_running() or toolkit_running()):
        raise ValueError("Close Baldur's Gate 3 and the Toolkit before syncing; the Toolkit overwrites files it has open")
    with tempfile.TemporaryDirectory(prefix="build-toolkit-", dir=project) as temporary:
        scratch = Path(temporary) / "pak"
        copies, extras, meta = plan(m, pak, places, scratch)
        lines = [f"Toolkit workspace for {m['module']} ({'applied' if apply else 'dry run'}):"]
        for _, target, state in copies:
            if state != "same":
                lines.append(f"  {state:8} {target.relative_to(data).as_posix()}")
        same = sum(state == "same" for _, _, state in copies)
        if same:
            lines.append(f"  {same} files already match")
        version = attributes(meta.find(".//node[@id='ModuleInfo']"))["Version64"]
        lines.append(f"  meta     Mods/{m['module']}/meta.lsx: Toolkit's file, with name, author, "
                     f"description and Version64 {version} from the build")
        if (project / "bundle.json").is_file():
            lines += [f"  WARNING  {warning}" for warning in bundle_warnings(m)]
        for extra in extras:
            lines.append(f"  EXTRA    {extra.relative_to(data).as_posix()} (not in the pak, but Publish Local would pack it)")
        if not apply:
            lines.append("Nothing written. Run again with --apply to copy.")
            return "\n".join(lines)
        backup = project / "toolkit-backup" / datetime.now().strftime("%Y%m%d-%H%M%S")
        for _, target, state in copies:
            if state == "changed":
                saved = backup / target.relative_to(data)
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, saved)
        meta_path = places["Mods"] / "meta.lsx"
        saved = backup / meta_path.relative_to(data)
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(meta_path, saved)
        for source, target, state in copies:
            if state != "same":
                target.parent.mkdir(parents=True, exist_ok=True)
                temporary_target = target.with_name(target.name + ".outfits.tmp")
                shutil.copy2(source, temporary_target)
                temporary_target.replace(target)
        temporary_meta = meta_path.with_name("meta.lsx.outfits.tmp")
        write(temporary_meta, meta)
        temporary_meta.replace(meta_path)
        lines.append(f"Backed up the Toolkit's meta.lsx and any replaced files to {backup}")
        return "\n".join(lines)
