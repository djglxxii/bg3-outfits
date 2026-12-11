"""Shared paths and readers for the garment catalogue (tools/catalog/).

The catalogue reads third-party outfit mods that are already extracted under the ignored reference/game/ and writes
everything it makes under reference/game/catalog/ (also ignored). Nothing here writes to a tracked path.
"""
from __future__ import annotations

import json
import re
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "reference" / "game" / "catalog"
WORK = CATALOG / "_work"
REFERENCE = ROOT / "reference" / "game"
EXTERNAL = ROOT / "tools" / "external"
DIVINE = EXTERNAL / "lslib" / "Packed" / "Tools" / "Divine.exe"
TEXCONV = EXTERNAL / "texconv.exe"
BLENDER_CMD = ROOT / "tools" / "bin" / "blender.cmd"
BODY_GLTF = REFERENCE / "bodies" / "HUM_F" / "HUM_F_NKD_Body_A.gltf"

HUM_F_RACE = "71180b76-5752-4a97-b71f-911a69197f58"   # EquipmentRaces.lsx: Human female (Body Type 1)

# HUM_F body hide regions: COLOR_0 green x 255 per VertexColorMaskSlots name
# (docs/outfit-art-workflow.md, "Body hide regions (HUM_F)"). decolletage_01/02 are 110 and 130 there, but which
# name is which code is not recorded, so either name hides both (said so in facts.json).
HIDE_CODES = {"thighs": [185], "knees": [15], "shins": [36], "feet": [150], "torso": [50], "shoulders": [30],
              "upperarm": [65], "lowerarm": [80], "wrists": [58], "hands": [95],
              "decolletage_01": [110, 130], "decolletage_02": [110, 130]}

# MSK dye cones (docs/outfit-art-workflow.md, "Dye masks").
DYE_CONES = {"Cloth_Primary": (1, .5, 0), "Cloth_Secondary": (1, 0, 0), "Cloth_Tertiary": (1, .5, .5),
             "Accent_Color": (1, 0, .5), "Leather_Primary": (.5, 0, 1), "Leather_Secondary": (0, 0, 1),
             "Leather_Tertiary": (.5, .5, 1), "Custom_1": (0, .5, 1), "Metal_Primary": (0, 1, .5),
             "Metal_Secondary": (0, 1, 0), "Metal_Tertiary": (.5, 1, .5), "Custom_2": (.5, 1, 0)}

DXGI_NAMES = {70: "BC1_TYPELESS", 71: "BC1_UNORM", 72: "BC1_UNORM_SRGB", 73: "BC2_TYPELESS", 74: "BC2_UNORM",
              75: "BC2_UNORM_SRGB", 76: "BC3_TYPELESS", 77: "BC3_UNORM", 78: "BC3_UNORM_SRGB", 79: "BC4_TYPELESS",
              80: "BC4_UNORM", 81: "BC4_SNORM", 82: "BC5_TYPELESS", 83: "BC5_UNORM", 84: "BC5_SNORM",
              94: "BC6H_TYPELESS", 95: "BC6H_UF16", 96: "BC6H_SF16", 97: "BC7_TYPELESS", 98: "BC7_UNORM",
              99: "BC7_UNORM_SRGB", 28: "R8G8B8A8_UNORM", 87: "B8G8R8A8_UNORM"}


def log(*a):
    print(*a, flush=True)


def safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", s)


def run(args, timeout=600) -> subprocess.CompletedProcess:
    return subprocess.run([str(a) for a in args], capture_output=True, text=True, errors="replace",
                          timeout=timeout, shell=False)


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


def read_json(path: Path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


# ---------- LSX ----------

def attrs(node) -> dict:
    """Direct attributes of an LSX node: id -> value (TranslatedString -> its handle)."""
    out = {}
    for a in node.findall("attribute"):
        out[a.get("id")] = a.get("value") if a.get("value") is not None else a.get("handle")
    return out


def children(node, nid=None):
    ch = node.find("children")
    if ch is None:
        return []
    return [n for n in ch.findall("node") if nid is None or n.get("id") == nid]


def lsx_regions(path: Path):
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return []
    return root.findall("region")


# ---------- DDS ----------

def dds_info(path: Path) -> dict:
    """Pixel size, mip count and format of a DDS, from its header."""
    data = path.read_bytes()[:148]
    if data[:4] != b"DDS ":
        return {"width": None, "height": None, "format": None, "why": "not a DDS header"}
    height, width = struct.unpack_from("<II", data, 12)
    mips = struct.unpack_from("<I", data, 28)[0] or 1
    pf_flags = struct.unpack_from("<I", data, 80)[0]
    fourcc = data[84:88]
    if pf_flags & 0x4:
        if fourcc == b"DX10":
            dxgi = struct.unpack_from("<I", data, 128)[0]
            fmt = DXGI_NAMES.get(dxgi, f"DXGI {dxgi}")
        else:
            fmt = fourcc.decode("ascii", "replace")
    else:
        bits = struct.unpack_from("<I", data, 88)[0]
        fmt = f"uncompressed {bits}-bit"
    return {"width": width, "height": height, "mips": mips, "format": fmt}


def find_case_insensitive(base: Path, rel: str) -> Path | None:
    """A path under base, matched part by part without regard to case (mods mix 'DDS' and 'dds')."""
    p = base
    for part in Path(rel.replace("\\", "/")).parts:
        cand = p / part
        if cand.exists():
            p = cand
            continue
        if not p.is_dir():
            return None
        low = part.lower()
        hit = next((c for c in p.iterdir() if c.name.lower() == low), None)
        if hit is None:
            return None
        p = hit
    return p
