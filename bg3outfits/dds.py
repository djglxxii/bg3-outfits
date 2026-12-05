"""Cap a block-compressed DDS texture's size by dropping its largest mip levels.

A texture with a full mip chain already holds every smaller size, so a 4096 texture capped at 2048 keeps its own
2048 level byte for byte: nothing is decoded or compressed again. Used by collections that ship lighter textures
than the outfits' own mods (the Outfit Pack at 2K, the user 2026-12-04)."""
from __future__ import annotations

import struct
from pathlib import Path

MAGIC = b"DDS "
HEADER = 4 + 124
DX10_HEADER = 20
FOURCC_BLOCK = {b"DXT1": 8, b"DXT2": 16, b"DXT3": 16, b"DXT4": 16, b"DXT5": 16, b"ATI1": 8, b"BC4U": 8,
                b"BC4S": 8, b"ATI2": 16, b"BC5U": 16, b"BC5S": 16}
DXGI_BLOCK = {**{n: 8 for n in (70, 71, 72, 79, 80, 81)},                          # BC1, BC4
              **{n: 16 for n in (73, 74, 75, 76, 77, 78, 82, 83, 84, 94, 95, 96, 97, 98, 99)}}   # BC2/3/5/6H/7
DDPF_FOURCC = 0x4
DDSD_MIPMAPCOUNT = 0x20000
DDSD_LINEARSIZE = 0x80000
CUBEMAP = 0x200
VOLUME = 0x200000


def level_size(width: int, height: int, block: int) -> int:
    return max(1, (width + 3) // 4) * max(1, (height + 3) // 4) * block


def texture_info(data: bytes) -> tuple[int, int, int, int, int]:
    """Width, height, mip count, bytes per 4x4 block and the offset of the first level."""
    if data[:4] != MAGIC or len(data) < HEADER:
        raise ValueError("not a DDS file")
    height, width = struct.unpack_from("<II", data, 12)
    mips = struct.unpack_from("<I", data, 28)[0] or 1
    pf_flags = struct.unpack_from("<I", data, 80)[0]
    fourcc = data[84:88]
    caps2 = struct.unpack_from("<I", data, 112)[0]
    if caps2 & (CUBEMAP | VOLUME):
        raise ValueError("cube and volume textures are not capped")
    if not pf_flags & DDPF_FOURCC:
        raise ValueError("an uncompressed DDS is not capped")
    if fourcc == b"DX10":
        dxgi, dimension, _, array_size = struct.unpack_from("<IIII", data, HEADER)
        if dxgi not in DXGI_BLOCK or dimension != 3 or array_size != 1:
            raise ValueError(f"DX10 format {dxgi} (dimension {dimension}, array {array_size}) is not capped")
        return width, height, mips, DXGI_BLOCK[dxgi], HEADER + DX10_HEADER
    if fourcc not in FOURCC_BLOCK:
        raise ValueError(f"format {fourcc!r} is not capped")
    return width, height, mips, FOURCC_BLOCK[fourcc], HEADER


def cap_texture(path: Path, limit: int) -> bool:
    """Drop `path`'s mip levels larger than `limit` on either side, in place. Returns whether it changed.
    Refuses a texture it can't cap exactly: no mip chain to fall back on, or a size the chain doesn't reach."""
    data = path.read_bytes()
    width, height, mips, block, offset = texture_info(data)
    if max(width, height) <= limit:
        return False
    drop = 0
    while max(width >> drop, 1) > limit or max(height >> drop, 1) > limit:
        drop += 1
    if drop >= mips:
        raise ValueError(f"{path.name} is {width}x{height} with {mips} mip level(s): no level fits {limit}")
    sizes = [level_size(max(width >> i, 1), max(height >> i, 1), block) for i in range(mips)]
    if len(data) < offset + sum(sizes):
        raise ValueError(f"{path.name} is shorter than its mip chain")
    header = bytearray(data[:offset])
    new_width, new_height = max(width >> drop, 1), max(height >> drop, 1)
    flags = struct.unpack_from("<I", header, 8)[0] | DDSD_MIPMAPCOUNT | DDSD_LINEARSIZE
    struct.pack_into("<I", header, 8, flags)
    struct.pack_into("<II", header, 12, new_height, new_width)
    struct.pack_into("<I", header, 20, sizes[drop])                 # pitchOrLinearSize: the top level's bytes
    struct.pack_into("<I", header, 28, mips - drop)
    start = offset + sum(sizes[:drop])
    path.write_bytes(bytes(header) + data[start:offset + sum(sizes)] + data[offset + sum(sizes):])
    return True
