from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

from .build import source_hash, verify_pak
from .bundle import is_bundle
from .model import load, version64
from .tools import config, decode, divine
from .xmlio import attr, attributes, write


def game_running() -> bool:
    if os.name != "nt":
        raise ValueError("Deploy is supported only on Windows")
    result = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, shell=False)
    if result.returncode:
        raise RuntimeError("Cannot check whether BG3 is running")
    return any(line.lower().startswith(('"bg3.exe",', '"bg3_dx11.exe",'))
               for line in decode(result.stdout).splitlines())


def enable_profile(document: ET.Element, m: dict) -> None:
    mods = document.find(".//node[@id='Mods']/children")
    if mods is None:
        raise ValueError("modsettings.lsx has no Mods children node")
    for entry in list(mods):
        if attributes(entry).get("UUID", "").lower() == m["uuid"].lower():
            mods.remove(entry)
    entry = ET.SubElement(mods, "node", id="ModuleShortDesc")
    for field, value, kind in (("Folder", m["module"], "LSString"), ("Name", m["name"], "LSString"),
                                ("UUID", m["uuid"], "guid"), ("Version64", version64(m["version"]), "int64"),
                                ("MD5", "", "LSString"), ("PublishHandle", "0", "uint64")):
        attr(entry, field, value, kind)
    # Old profiles have a separate ModOrder list; preserve it when present.
    order_node = document.find(".//node[@id='ModOrder']")
    if order_node is not None:
        order = order_node.find("children")
        if order is None:
            order = ET.SubElement(order_node, "children")
        for child in list(order):
            if attributes(child).get("UUID", "").lower() == m["uuid"].lower():
                order.remove(child)
        attr(ET.SubElement(order, "node", id="Module"), "UUID", m["uuid"], "guid")


def disable_profile(document: ET.Element, uuid: str) -> None:
    for path in (".//node[@id='Mods']/children", ".//node[@id='ModOrder']/children"):
        parent = document.find(path)
        if parent is not None:
            for entry in list(parent):
                if attributes(entry).get("UUID", "").lower() == uuid.lower():
                    parent.remove(entry)


def renamed_paks(document: ET.Element, m: dict, mod_dir: Path) -> list[tuple[Path, dict]]:
    """Installed paks of this module under an earlier folder name: the profile lists its UUID with another
    Folder (Dorothy became Derethee, 2026-11-20). Deploy retires them, or two paks would carry one UUID."""
    from .model import FOLDER
    found = []
    for entry in document.findall(".//node[@id='ModuleShortDesc']"):
        data = attributes(entry)
        folder = data.get("Folder", "")
        if data.get("UUID", "").lower() != m["uuid"].lower() or folder == m["module"]:
            continue
        if not FOLDER.fullmatch(folder):
            raise ValueError(f"Refusing to retire a pak with an unexpected folder name: {folder!r}")
        old_pak = mod_dir / (folder + ".pak")
        if old_pak.is_file():
            found.append((old_pak, {"module": folder, "uuid": m["uuid"]}))
    return found


def verified_build(project: Path, action: str = "deploying") -> tuple[dict, Path]:
    """The project's manifest and its built pak, refusing a pak older than its sources or altered since."""
    if is_bundle(project):
        from .bundle import load_bundle
        m = load_bundle(project)
    else:
        m = load(project)
    pak = project / "dist" / (m["module"] + ".pak")
    receipt = project / "dist/build.json"
    if not pak.is_file() or not receipt.is_file():
        raise ValueError(f"Build the project before {action}")
    record = json.loads(receipt.read_text(encoding="utf-8"))
    if record.get("source_sha256") != source_hash(project):
        raise ValueError(f"Project changed since its build; rebuild before {action}")
    if record.get("pak_sha256") != hashlib.sha256(pak.read_bytes()).hexdigest():
        raise ValueError(f"Pak changed since its build; rebuild before {action}")
    verify_pak(pak, m, project=project)
    return m, pak


def deploy(project: Path, *, skip_audit: bool = False) -> Path:
    if game_running():
        raise ValueError("Close Baldur's Gate 3 before deploying; it locks paks and can rewrite the profile")
    m, pak = verified_build(project)
    from .audit import report
    stale = report(project)
    if stale and not skip_audit:
        raise ValueError("Garment review is not current; review the garment before deploying "
                         "(--skip-audit only on the user's word):\n  " + "\n  ".join(stale))
    for line in stale:
        print(f"Warning: deploying without a current garment review: {line}", file=sys.stderr)
    settings = config()
    profile = Path(settings["profile_dir"]) / "modsettings.lsx"
    original = profile.read_bytes()
    document = ET.fromstring(original)
    retired = []
    from .bundle import is_collection
    if is_bundle(project) and not is_collection(project):     # a collection's outfits keep their own mods
        from .bundle import members
        for member in members(project):
            old = load(member)
            if old["uuid"] != m["uuid"]:
                disable_profile(document, old["uuid"])
            old_pak = Path(settings["mod_dir"]) / (old["module"] + ".pak")
            if old_pak.is_file() and old_pak.name != pak.name:
                retired.append((old_pak, old))
    retired += [r for r in renamed_paks(document, m, Path(settings["mod_dir"])) if r[0].name != pak.name]
    enable_profile(document, m)
    target_dir = Path(settings["mod_dir"])
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / pak.name
    # Confirm the packed module UUID, rather than trusting its filename.
    import tempfile
    with tempfile.TemporaryDirectory(prefix="outfits-meta-") as temporary:
        meta = Path(temporary) / "meta.lsx"
        divine("-a", "extract-single-file", "-s", pak.resolve(), "-d", meta.resolve(),
               "-f", f'Mods/{m["module"]}/meta.lsx')
        info = ET.parse(meta).find(".//node[@id='ModuleInfo']")
        if info is None or attributes(info).get("UUID", "").lower() != m["uuid"].lower():
            raise ValueError("Pak module UUID does not match outfit.json")
        installed = {attributes(n).get("UUID", "").lower(): attributes(n)
                     for n in document.findall(".//node[@id='ModuleShortDesc']")}
        packed = ET.parse(meta)
        from .generate import installed_dependency
        base = installed_dependency(settings)
        installed[base["UUID"].lower()] = base
        for dependency in packed.findall(".//node[@id='Dependencies']/children/node[@id='ModuleShortDesc']"):
            data = attributes(dependency)
            current = installed.get(data.get("UUID", "").lower())
            if current is None or int(current.get("Version64", "0")) < int(data["Version64"]):
                raise ValueError(f'Enable/update dependency {data["Folder"]} before deploying {m["module"]}')
        for old_pak, old in retired:
            divine("-a", "extract-single-file", "-s", old_pak.resolve(), "-d", meta.resolve(),
                   "-f", f'Mods/{old["module"]}/meta.lsx')
            old_info = ET.parse(meta).find(".//node[@id='ModuleInfo']")
            if old_info is None or attributes(old_info).get("UUID") != old["uuid"]:
                raise ValueError(f"Refusing to retire an unrelated pak: {old_pak}")
    backup = profile.with_name("modsettings.lsx.pre-outfits")
    if not backup.exists():
        shutil.copy2(profile, backup)
    if target.exists():
        previous = target.with_suffix(".pak.pre-outfits")
        if not previous.exists():
            shutil.copy2(target, previous)
    profile_temp = profile.with_name("modsettings.lsx.outfits.tmp")
    write(profile_temp, document)
    pak_temp = target.with_name(target.name + ".outfits.tmp")
    shutil.copy2(pak, pak_temp)
    if game_running() or profile.read_bytes() != original:
        pak_temp.unlink(missing_ok=True)
        profile_temp.unlink(missing_ok=True)
        raise ValueError("Game or profile changed during deploy; retry after closing BG3/mod managers")
    if retired:
        archive = project.resolve() / "dist/deployment-backups" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        archive.mkdir(parents=True)
        shutil.copy2(profile, archive / "modsettings.lsx")
        for old_pak, _ in retired:
            if old_pak.resolve().parent != target_dir.resolve() or not archive.resolve().is_relative_to(project.resolve() / "dist"):
                raise ValueError("Legacy package backup is outside the intended directories")
            shutil.copy2(old_pak, archive / old_pak.name)
    pak_temp.replace(target)
    profile_temp.replace(profile)
    for old_pak, _ in retired:
        old_pak.unlink()
    return target
