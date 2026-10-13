from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

from .tools import ROOT, EXTERNAL, BLENDER, DIVINE, TEXCONV, run, blender_env


def download(url: str, destination: Path, digest: str) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        print(f"Downloading {destination.name} ...", flush=True)
        partial = destination.with_suffix(destination.suffix + ".tmp")
        request = urllib.request.Request(url, headers={"User-Agent": "BG3-Outfits-Workshop"})
        with urllib.request.urlopen(request, timeout=60) as response, partial.open("wb") as output:
            shutil.copyfileobj(response, output)
        partial.replace(destination)
    with destination.open("rb") as downloaded:
        actual = hashlib.file_digest(downloaded, "sha256").hexdigest()
    if actual != digest:
        raise ValueError(f"SHA256 mismatch for {destination}; remove it and retry install")
    return destination


def discover_game() -> str:
    roots = {Path("C:/Program Files (x86)/Steam"), Path("C:/Program Files/Steam")}
    if sys.platform == "win32":
        import winreg
        for hive, key, value in ((winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
                                  (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath")):
            try:
                with winreg.OpenKey(hive, key) as registry:
                    roots.add(Path(winreg.QueryValueEx(registry, value)[0]))
            except OSError:
                pass
    libraries = set(roots)
    for steam in roots:
        vdf = steam / "steamapps/libraryfolders.vdf"
        if vdf.is_file():
            libraries.update(Path(p.replace("\\\\", "\\")) for p in
                             re.findall(r'"path"\s+"([^"]+)"', vdf.read_text(encoding="utf-8")))
    candidates = [p / "steamapps/common/Baldurs Gate 3" for p in libraries]
    candidates += [Path("C:/GOG Games/Baldur's Gate 3"), Path("C:/Program Files/GOG Galaxy/Games/Baldur's Gate 3")]
    return next((str(p) for p in candidates if (p / "Data/Shared.pak").is_file()), "")


def install() -> None:
    if sys.platform != "win32":
        raise ValueError("This workshop uses native Windows tools; run install on Windows")
    lock = json.loads((ROOT / "tools/toolchain.lock.json").read_text())
    archives = EXTERNAL / "downloads"
    for name, executable, folder in (("lslib", DIVINE, EXTERNAL / "lslib"),
                                     ("blender", BLENDER, EXTERNAL)):
        item = lock[name]
        archive = download(item["url"], archives / item["url"].rsplit("/", 1)[1], item["sha256"])
        if not executable.is_file():
            print(f"Extracting {name} ...", flush=True)
            with zipfile.ZipFile(archive) as bundle:
                bundle.extractall(folder)
    download(lock["texconv"]["url"], TEXCONV, lock["texconv"]["sha256"])
    # Copy instead of symlink: Windows developer mode/admin permission is unnecessary.
    shutil.copy2(DIVINE.parent.parent / "granny2.dll", DIVINE.parent / "granny2.dll")
    exporter = lock["exporter"]
    archive = download(exporter["url"], archives / "exporter-f049a5a.zip", exporter["sha256"])
    addon = EXTERNAL / "blender-scripts/addons/io_scene_dos2de"
    addon.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as bundle:
        marker = "/io_scene_dos2de/"
        for member in bundle.infolist():
            if marker in member.filename and not member.is_dir():
                relative = member.filename.split(marker, 1)[1]
                dest = addon / relative
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(bundle.read(member))
    print(run([BLENDER, "--background", "--python-exit-code", "1", "--python",
               ROOT / "tools/configure_blender.py"], env=blender_env()))
    local = ROOT / "dirs.json"
    if not local.exists():
        larian = Path(os.environ["LOCALAPPDATA"]) / "Larian Studios/Baldur's Gate 3"
        paths = {"author": "djgLXXII", "game_dir": discover_game(),
                 "mod_dir": str(larian / "Mods"), "profile_dir": str(larian / "PlayerProfiles/Public")}
        local.write_text(json.dumps(paths, indent=2) + "\n", encoding="utf-8")
    print("Installed. Local paths: dirs.json. Check: python outfit.py doctor --run")
