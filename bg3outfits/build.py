from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

from .assets import meshes, asset_uuid, build_assets, skin_twins, WEAPON_MESH
from .icons import build_icon, icon_cells, icon_files, CONTAINER_FOLDER
from .logo import logo_source, logo_path, FOLDER as LOGO_FOLDER
from .generate import installed_dependency, write_generated
from .model import load, stats_file, is_weapon
from .tools import config, divine, package_paths
from .loot import settings as loot_settings
from .bundle import is_bundle, manifest_file


def required_paths(m: dict, loot=None) -> set[str]:
    module = m["module"]
    paths = {f"Mods/{module}/meta.lsx", f"Mods/{module}/Localization/English/english.xml",
            f"Localization/English/{module}.loca", f'Public/{module}/RootTemplates/{m["template_uuid"]}.lsf',
            f"Public/{module}/Stats/Generated/Data/{stats_file(m)}", f"Public/{module}/Stats/Generated/TreasureTable.txt"}
    if loot and loot["delivery"] == "container":
        paths.update({f'Public/{module}/RootTemplates/{loot["template_uuid"]}.lsf',
                      f"Public/{module}/Stats/Generated/Data/Object.txt"})
    return paths


def verify_pak(pak: Path, m: dict, *, project: Path | None = None) -> set[str]:
    paths = package_paths(pak)
    if project and is_bundle(project):
        from .bundle import required_bundle_paths
        required = required_bundle_paths(project, m)
    else:
        required = required_paths(m, loot_settings(project) if project else None)
        cells = icon_cells(project, m) if project else []
        if cells:
            required |= icon_files(m, names=[name for name, _ in cells])
    if project and logo_source(project):
        required.add(logo_path(m))
    missing = required - paths
    if missing:
        raise ValueError("Pak is missing required files: " + ", ".join(sorted(missing)))
    return paths


def source_hash(project: Path) -> str:
    if is_bundle(project):
        from .bundle import members, is_collection
        manifest = manifest_file(project)
        digest = hashlib.sha256(manifest.read_bytes())
        # A collection's outfits are released paks, pinned by their sha256 in collection.json; a bundle's are
        # item projects, hashed here.
        for member in [] if is_collection(project) else members(project):
            digest.update(member.name.encode("utf-8"))
            digest.update(bytes.fromhex(source_hash(member)))
        # The bundle's own art is its publish logo (and a collection's container icon); other art (promo drafts) never reaches the pak.
        for path in sorted([*(project / LOGO_FOLDER).rglob("*"), *(project / CONTAINER_FOLDER).rglob("*")]):
            if path.is_file():
                digest.update(path.relative_to(project).as_posix().encode("utf-8") + bytes(1) + path.read_bytes())
        return digest.hexdigest()
    digest = hashlib.sha256()
    files = [project / "outfit.json", *sorted((project / "art").rglob("*"))]
    if (project / "loot.json").is_file():
        files.append(project / "loot.json")
    for path in files:
        if path.is_file():
            digest.update(path.relative_to(project).as_posix().encode("utf-8"))
            digest.update(b"\0")
            digest.update(path.read_bytes())
            digest.update(b"\0")
    return digest.hexdigest()


def build(project: Path, *, source_only=False, settings: dict | None = None) -> Path:
    project = project.resolve()
    if is_bundle(project):
        from .bundle import build_bundle
        return build_bundle(project, source_only=source_only, settings=settings)
    from .audit import report
    for line in report(project):
        print(f"Warning: garment review: {line}", file=sys.stderr)
    m = load(project)
    settings = settings or config()
    dep = installed_dependency(settings)
    found = meshes(project, m)
    if is_weapon(m):
        src = write_generated(project, m, dep, weapon_visual=asset_uuid(m, "visual:" + WEAPON_MESH))
    else:
        visuals = {body: asset_uuid(m, "visual:" + body) for body in [*found, *skin_twins(project, found)]}
        src = write_generated(project, m, dep, visuals)
    # LSLib excludes files if any ancestor directory starts with a dot.
    with tempfile.TemporaryDirectory(prefix="build-", dir=project) as temporary:
        scratch = Path(temporary)
        build_assets(project, m, src, scratch, found)
        build_icon(project, m, src, scratch)
        if source_only:
            return src
        return pack_sources(project, m, src, scratch, dep)


def pack_sources(project: Path, m: dict, src: Path, scratch: Path, dep: dict) -> Path:
    stage = scratch / "stage"
    shutil.copytree(src, stage, ignore=shutil.ignore_patterns(".outfits-generated"))
    # Public resources compile to LSF, except GUI icon indexes, which ship as LSX like vanilla's.
    # Mods/<Module>/GUI/metadata compiles too; Mods/<Module>/meta.lsx stays LSX.
    compiled = [p for p in (stage / "Public").rglob("*.lsx") if "GUI" not in p.relative_to(stage).parts]
    compiled += list((stage / "Mods").glob("*/GUI/metadata.lsx"))
    for path in sorted(compiled):
        target = path.with_suffix(".lsf")
        divine("-a", "convert-resource", "-s", path.resolve(), "-d", target.resolve(), "-o", "lsf")
        if not target.is_file():
            raise ValueError(f"LSF conversion did not create {target}")
        path.unlink()
    for path in sorted((stage / "Localization").rglob("*.xml")):
        target = path.with_suffix(".loca")
        divine("-a", "convert-loca", "-s", path.resolve(), "-d", target.resolve())
        if not target.is_file():
            raise ValueError(f"Localization conversion did not create {target}")
        path.unlink()
    candidate = scratch / (m["module"] + ".pak")
    divine("-a", "create-package", "-s", stage.resolve(), "-d", candidate.resolve())
    paths = verify_pak(candidate, m, project=project)
    expected = {p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file()}
    if paths != expected:
        raise ValueError("Pak listing does not match the build stage")
    dist = project / "dist"
    dist.mkdir(exist_ok=True)
    pak = dist / candidate.name
    candidate.replace(pak)
    receipt = {"source_sha256": source_hash(project), "pak_sha256": hashlib.sha256(pak.read_bytes()).hexdigest(),
               "module_uuid": m["uuid"], "dependency": dep, "files": sorted(paths)}
    (dist / "build.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return pak
