"""The mod's publish logo: the image on its mod.io page, in the Toolkit and in the mod manager.

Mods ship it as Mods/<Folder>/mod_publish_logo.png (all 11 studied under reference/game/mods do), and the
Toolkit keeps a copy as Projects/<Folder>/thumbnail.png (Bagception). The source is the one PNG in a project's
art/modio folder. mod.io takes 16:9, at least 512 x 288 and at most 8 MB (its API documentation).
"""
from __future__ import annotations

from pathlib import Path

FOLDER = "art/modio"
NAME = "mod_publish_logo.png"
TOOLKIT_THUMBNAIL = "thumbnail.png"
MIN_SIZE = (512, 288)
MAX_BYTES = 8 * 1024 * 1024
PNG = b"\x89PNG\r\n\x1a\n"


def logo_source(project: Path) -> Path | None:
    """The project's publish logo, checked against mod.io's limits, or None without one."""
    folder = project / FOLDER
    if not folder.is_dir():
        return None
    files = sorted(p for p in folder.iterdir() if p.is_file())
    if not files:
        return None
    if len(files) > 1 or files[0].suffix.lower() != ".png":
        raise ValueError(f"{FOLDER} must hold exactly one PNG, the mod's publish logo")
    data = files[0].read_bytes()
    if not data.startswith(PNG) or data[12:16] != b"IHDR":
        raise ValueError(f"{files[0]} is not a PNG")
    width, height = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if width < MIN_SIZE[0] or height < MIN_SIZE[1]:
        raise ValueError(f"The publish logo must be at least {MIN_SIZE[0]} x {MIN_SIZE[1]}")
    if abs(width * 9 - height * 16) > height * 16 // 100:
        raise ValueError(f"The publish logo must be 16:9 (it is {width} x {height})")
    if len(data) > MAX_BYTES:
        raise ValueError("The publish logo must be at most 8 MB")
    return files[0]


def logo_path(m: dict) -> str:
    return f"Mods/{m['module']}/{NAME}"
