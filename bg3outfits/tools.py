from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXTERNAL = ROOT / "tools" / "external"
DIVINE = EXTERNAL / "lslib" / "Packed" / "Tools" / "Divine.exe"
BLENDER = EXTERNAL / "blender-4.5.14-windows-x64" / "blender.exe"
TEXCONV = EXTERNAL / "texconv.exe"


def config(root: Path = ROOT) -> dict:
    path = root / "dirs.json"
    if not path.is_file():
        raise ValueError("Missing dirs.json. Run: python outfit.py install")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def decode(data: bytes) -> str:
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16").replace("\r\r\n", "\n")
    if b"\x00" in data[:100]:
        return data.decode("utf-16-le").replace("\r\r\n", "\n")
    return data.decode("utf-8-sig", errors="replace").replace("\r\r\n", "\n")


def run(args: list, *, env=None, timeout=300) -> str:
    result = subprocess.run([str(a) for a in args], capture_output=True,
                            env=env, timeout=timeout, shell=False)
    output = decode(result.stdout)
    error = decode(result.stderr)
    if result.returncode or "[FATAL]" in output or "[ERROR]" in output:
        raise RuntimeError(f"{Path(str(args[0])).name} failed ({result.returncode}):\n{output}\n{error}")
    return output


def divine(*args) -> str:
    if not DIVINE.is_file():
        raise ValueError("Divine is missing. Run: python outfit.py install")
    return run([DIVINE, "-g", "bg3", *args])


def blender_env() -> dict:
    env = os.environ.copy()
    for suffix in ("CONFIG", "SCRIPTS", "DATAFILES"):
        path = EXTERNAL / ("blender-" + suffix.lower())
        path.mkdir(parents=True, exist_ok=True)
        env["BLENDER_USER_" + suffix] = str(path)
    return env


def package_paths(pak: Path) -> set[str]:
    listing = divine("-a", "list-package", "-s", pak.resolve())
    return {line.split("\t")[0].replace("\\", "/") for line in listing.splitlines()
            if "\t" in line}
