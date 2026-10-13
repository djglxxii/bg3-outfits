from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path, PurePosixPath

from .model import RACES
from .tools import ROOT, config, divine, decode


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


def bodies(prefixes: list[str], *, convert=True) -> list[Path]:
    listing = index("Models")
    folder = ROOT / "reference/game/bodies"
    records = []
    files = []
    for body in prefixes:
        if body not in RACES:
            raise ValueError(f"Unsupported body prefix: {body}")
        filename = body + "_NKD_Body_A.GR2"
        matches = [p for p in listing if PurePosixPath(p).name == filename
                   and "/_Models/" in p and "/_Creatures/" not in p]
        if len(matches) != 1:
            raise ValueError(f"Expected one vanilla body for {body}; found {matches}")
        dest = extract("Models", matches[0], folder / body / filename)
        if convert:
            divine("-a", "convert-model", "-s", dest.resolve(), "-d", dest.with_suffix(".gltf").resolve(),
                   "-i", "gr2", "-o", "gltf", "-e", "flip-uvs")
        records.append({"body": body, "pak": "Models.pak", "path": matches[0],
                        "sha256": hashlib.sha256(dest.read_bytes()).hexdigest()})
        files.append(dest)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "manifest.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    return files
