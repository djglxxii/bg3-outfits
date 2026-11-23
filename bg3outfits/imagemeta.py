"""Strip metadata from PNG and JPEG images: content credentials (C2PA), generator records, EXIF, XMP, text
chunks and comments. Pixels and colour information stay byte for byte.

PNG keeps its critical chunks, any unknown critical chunk, the colour and display chunks (gAMA, cHRM, sRGB, iCCP,
sBIT, tRNS, bKGD, pHYs) and APNG's animation chunks; it drops every other ancillary chunk (tEXt, zTXt, iTXt,
eXIf, caBX, tIME...). Blender's renders carry tEXt with the .blend path; generated art carries caBX or tEXt.

JPEG keeps the JFIF APP0, the ICC profile (APP2) and Adobe's APP14 (it sets the colour transform), and drops the
other APPn segments (EXIF and XMP in APP1, C2PA in APP11...) and comments. A JPEG whose EXIF turns it (orientation
other than 1) is refused: without the tag it would show sideways.
"""
from __future__ import annotations

import io
import os
import struct
from pathlib import Path

PNG = b"\x89PNG\r\n\x1a\n"
PNG_KEEP = {b"gAMA", b"cHRM", b"sRGB", b"iCCP", b"sBIT", b"tRNS", b"bKGD", b"pHYs", b"acTL", b"fcTL", b"fdAT"}
JPEG_KEEP = {0xE0: (b"JFIF\0", b"JFXX\0"), 0xE2: (b"ICC_PROFILE\0",), 0xEE: (b"Adobe",)}
SUFFIXES = {".png", ".jpg", ".jpeg"}


def strip_png(data: bytes) -> tuple[bytes, list[tuple[str, int]]]:
    if not data.startswith(PNG):
        raise ValueError("not a PNG")
    kept, dropped, i = [PNG], [], len(PNG)
    while i < len(data):
        if i + 8 > len(data):
            raise ValueError("truncated PNG chunk")
        size, kind = struct.unpack(">I", data[i:i + 4])[0], data[i + 4:i + 8]
        end = i + 12 + size
        if end > len(data):
            raise ValueError(f"truncated PNG chunk {kind!r}")
        if kind[0:1].isupper() or kind in PNG_KEEP:
            kept.append(data[i:end])
        else:
            dropped.append((kind.decode("latin1"), size))
        i = end
        if kind == b"IEND":
            break
    return b"".join(kept), dropped


def strip_jpeg(data: bytes) -> tuple[bytes, list[tuple[str, int]]]:
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("not a JPEG")
    kept, dropped, i = [data[:2]], [], 2
    while i < len(data):
        if data[i] != 0xFF:
            raise ValueError(f"bad JPEG marker at byte {i}")
        while data[i + 1] == 0xFF:          # fill bytes
            i += 1
        marker = data[i + 1]
        if marker in (0x01, *range(0xD0, 0xD8)):
            kept.append(data[i:i + 2])
            i += 2
            continue
        if marker == 0xD9:
            kept.append(data[i:i + 2])
            break
        size = struct.unpack(">H", data[i + 2:i + 4])[0]
        segment = data[i:i + 2 + size]
        if marker == 0xDA:                  # start of scan: the rest is image data
            kept.append(data[i:])
            break
        body = segment[4:]
        if marker == 0xFE or (0xE0 <= marker <= 0xEF and not body.startswith(JPEG_KEEP.get(marker, ()))):
            name = "COM" if marker == 0xFE else f"APP{marker - 0xE0}"
            label = body[:body.find(b"\0")].decode("latin1", "replace") if b"\0" in body[:40] else ""
            dropped.append((f"{name} {label}".strip(), size))
        else:
            kept.append(segment)
        i += 2 + size
    return b"".join(kept), dropped


def _pixels(data: bytes):
    from PIL import Image
    with Image.open(io.BytesIO(data)) as image:
        image.load()
        return image.mode, image.size, image.tobytes()


def _orientation(data: bytes) -> int:
    from PIL import Image
    with Image.open(io.BytesIO(data)) as image:
        return image.getexif().get(0x0112, 1)


def strip(data: bytes, suffix: str) -> tuple[bytes, list[tuple[str, int]]]:
    """The image without its metadata, and what was dropped (name, bytes). Checks that the pixels are unchanged."""
    suffix = suffix.lower()
    if suffix == ".png":
        clean, dropped = strip_png(data)
    elif suffix in (".jpg", ".jpeg"):
        if _orientation(data) != 1:
            raise ValueError("its EXIF orientation turns it; rotate the pixels first")
        clean, dropped = strip_jpeg(data)
    else:
        raise ValueError(f"unsupported image type {suffix}")
    if dropped and _pixels(clean) != _pixels(data):
        raise ValueError("stripping changed the pixels")
    return clean, dropped


def strip_file(path: Path, check: bool = False) -> list[tuple[str, int]]:
    """Strip one file in place (or, with check, only report). Returns what was (or would be) dropped."""
    data = path.read_bytes()
    clean, dropped = strip(data, path.suffix)
    if dropped and not check:
        temporary = path.with_name(f"build-strip-{path.name}")
        temporary.write_bytes(clean)
        os.replace(temporary, path)
    return dropped


def clean_bytes(path: Path) -> bytes:
    """A file's bytes without metadata, for copying art into a build."""
    data = path.read_bytes()
    return strip(data, path.suffix)[0] if path.suffix.lower() in SUFFIXES else data


def images(paths: list[Path]) -> list[Path]:
    found = []
    for path in paths:
        if path.is_dir():
            found += sorted(p for p in path.rglob("*") if p.is_file() and p.suffix.lower() in SUFFIXES)
        else:
            found.append(path)
    return found
