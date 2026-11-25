"""Read back what stages 7-9 produced: exported GLBs, built DDS textures and the deployed pak. Plain Python
with numpy (not Blender). Read-only: it never writes into the project, the game folder or the profile.

  glb         <file.glb> [...]
              Per primitive: vertices and triangles as exported (the glTF exporter splits vertices at UV seams
              and hard normals, so Blender's count is lower), vertices per triangle, attributes, index type.
              Flags more than 65,535 vertices without 32-bit indices (5125); with them Divine keeps the mesh.
  glb-compare <a.glb> <b.glb>
              Same content? With the same vertex order, compares each attribute within a tolerance (1 um for
              positions and UVs, 1e-3 for normals and tangents) and prints the largest differences; otherwise
              compares every triangle's corner attributes regardless of order. Also skins and nodes. Exit code
              1 when they differ. A re-export of an unchanged item can differ in bytes: the Dorothy boots' did
              (2026-11-18), by one tangent component 1e-4 apart.
  dds         <file.DDS | folder> [...]
              Width, height, format and mip count of each DDS (a folder: every *.DDS in it).
  deployed    <project or bundle folder> [--root=<repo>]
              Compares the installed pak with dist/<Module>.pak by SHA-256, and reads modsettings.lsx: the
              entries with the module's UUID (expect one) and their version, and how many other mods are
              listed. Paths come from the repo's dirs.json.
"""
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np

COMPONENT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
TOLERANCE = {"POSITION": 1e-6, "TEXCOORD_0": 1e-6, "NORMAL": 1e-3, "TANGENT": 1e-3, "WEIGHTS_0": 1e-4, "JOINTS_0": 0}
DXGI = {71: "BC1", 72: "BC1_SRGB", 74: "BC2", 75: "BC2_SRGB", 77: "BC3", 78: "BC3_SRGB", 80: "BC4", 83: "BC5",
        95: "BC6H_UF16", 98: "BC7", 99: "BC7_SRGB", 28: "RGBA8", 29: "RGBA8_SRGB", 87: "BGRA8"}


def opts(args):
    return {a[2:].split("=", 1)[0]: a.split("=", 1)[1] if "=" in a else "1" for a in args if a.startswith("--")}


def pos(args):
    return [a for a in args if not a.startswith("--")]


def load_glb(path):
    b = Path(path).read_bytes()
    if b[:4] != b"glTF":
        raise ValueError(f"{path} is not a GLB")
    jl = struct.unpack_from("<I", b, 12)[0]
    js = json.loads(b[20:20 + jl])
    bl = struct.unpack_from("<I", b, 20 + jl)[0]
    blob = b[28 + jl:28 + jl + bl]

    def accessor(i):
        a = js["accessors"][i]
        view = js["bufferViews"][a["bufferView"]]
        dt, n = COMPONENT[a["componentType"]], WIDTH[a["type"]]
        stride = view.get("byteStride", 0)
        if stride and stride != n * np.dtype(dt).itemsize:
            raise ValueError("interleaved buffer views are not supported")
        off = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(blob, dt, a["count"] * n, off).reshape(a["count"], n)

    prims = []
    for mesh in js["meshes"]:
        for p in mesh["primitives"]:
            prims.append((mesh.get("name", "?"), {k: accessor(v) for k, v in p["attributes"].items()},
                          accessor(p["indices"]).ravel(), js["accessors"][p["indices"]]["componentType"]))
    return js, prims


def glb(args):
    for path in pos(args):
        _, prims = load_glb(path)
        print(path)
        for name, attrs, idx, kind in prims:
            v, t = len(attrs["POSITION"]), len(idx) // 3
            flag = "  OVER 65,535 VERTICES WITHOUT 32-BIT INDICES" if v > 65535 and kind != 5125 else ""
            print(f"  {name}: {v} vertices, {t} triangles ({v / max(t, 1):.2f} per triangle), "
                  f"{'16' if kind == 5123 else '32' if kind == 5125 else '8'}-bit indices, "
                  f"attributes {sorted(attrs)}{flag}")


def corner_rows(attrs, idx, names):
    cols = [attrs[n].astype(np.float64) for n in names]
    corner = np.round(np.concatenate(cols, axis=1)[idx].reshape(len(idx) // 3, 3, -1), 5)
    rows = []
    for t in corner:
        r = [tuple(c) for c in t]
        k = min(range(3), key=lambda i: r[i])        # rotate so the smallest corner leads; keeps winding
        rows.append(tuple(r[k:] + r[:k]))
    return sorted(rows)


def glb_compare(args):
    a, b = pos(args)[:2]
    ja, pa = load_glb(a)
    jb, pb = load_glb(b)
    same = len(pa) == len(pb)
    print(f"primitives {len(pa)} / {len(pb)}")
    for (na, aa, ia, _), (nb, ab, ib, _) in zip(pa, pb):
        names = [n for n in ("POSITION", "NORMAL", "TEXCOORD_0", "TANGENT", "JOINTS_0", "WEIGHTS_0") if n in aa]
        print(f"  {na}: {len(aa['POSITION'])} / {len(ab['POSITION'])} vertices, {len(ia) // 3} / {len(ib) // 3} triangles")
        if sorted(aa) != sorted(ab):
            print(f"  attributes differ: {sorted(aa)} / {sorted(ab)}")
            same = False
            continue
        if np.array_equal(ia, ib) and all(aa[n].shape == ab[n].shape for n in names):
            # same order: compare with a tolerance per attribute. The exporter's tangents carry float noise
            # (one component 1e-4 apart between two exports of the unchanged boots)
            equal = True
            for n in names:
                d = float(np.abs(aa[n].astype(np.float64) - ab[n].astype(np.float64)).max(initial=0))
                ok = d <= TOLERANCE.get(n, 0)
                equal &= ok
                if d:
                    print(f"  {n}: largest difference {d:.3g} ({'within' if ok else 'OVER'} {TOLERANCE.get(n, 0):g})")
            print(f"  same vertex order; attributes equal within tolerance: {equal}")
        else:
            ra, rb = corner_rows(aa, ia, names), corner_rows(ab, ib, names)
            equal = ra == rb
            print(f"  order differs; same triangles and corner attributes (rounded to 1e-5): {equal}"
                  + ("" if equal else f" ({sum(x != y for x, y in zip(ra, rb)) + abs(len(ra) - len(rb))} rows differ)"))
        same &= equal
    for key in ("skins", "nodes"):
        equal = ja.get(key) == jb.get(key)
        print(f"  {key} equal: {equal}")
        same &= equal
    print("SAME CONTENT" if same else "DIFFERENT CONTENT")
    sys.exit(0 if same else 1)


def dds(args):
    files = []
    for p in map(Path, pos(args)):
        files += sorted(f for f in p.iterdir() if f.suffix.lower() == ".dds") if p.is_dir() else [p]
    for f in files:
        h = f.read_bytes()[:148]
        height, width = struct.unpack_from("<II", h, 12)
        mips = struct.unpack_from("<I", h, 28)[0]
        fourcc = h[84:88].decode("ascii", "replace")
        fmt = DXGI.get(struct.unpack_from("<I", h, 128)[0], "DXGI?") if fourcc == "DX10" else fourcc.strip("\0") or "uncompressed"
        print(f"{width}x{height} {fmt:9s} mips {mips:2d} {f.stat().st_size / 1e6:6.1f} MB  {f}")


def version(v):
    v = int(v)
    return f"{v >> 55}.{(v >> 47) & 0xFF}.{(v >> 31) & 0xFFFF}.{v & 0x7FFFFFFF}"


def deployed(args):
    project = Path(pos(args)[0])
    root = Path(opts(args).get("root", Path(__file__).resolve().parents[4]))
    dirs = json.loads((root / "dirs.json").read_text(encoding="utf-8"))
    paks = sorted((project / "dist").glob("*.pak"))
    if len(paks) != 1:
        raise SystemExit(f"expected one pak in {project / 'dist'}, found {[p.name for p in paks]}")
    built = paks[0]
    receipt = json.loads((project / "dist/build.json").read_text(encoding="utf-8"))
    uuid = receipt["module_uuid"].lower()
    installed = Path(dirs["mod_dir"]) / built.name
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    if not installed.is_file():
        print(f"NOT INSTALLED: {installed}")
    else:
        match = digest(installed) == digest(built)
        print(f"installed pak {'matches' if match else 'DIFFERS FROM'} the build: {installed}")
    text = (Path(dirs["profile_dir"]) / "modsettings.lsx").read_text(encoding="utf-8")
    entries = re.findall(r'<node id="ModuleShortDesc">(.*?)</node>', text, re.S)
    attr = lambda e, k: (re.search(rf'id="{k}"[^>]*value="([^"]*)"', e) or [None, ""])[1]
    mine = [e for e in entries if attr(e, "UUID").lower() == uuid]
    for e in mine:
        print(f"modsettings: {attr(e, 'Name')} {attr(e, 'UUID')} version {version(attr(e, 'Version64') or 0)}")
    print(f"modsettings: {len(mine)} entr{'y' if len(mine) == 1 else 'ies'} for this module (expect 1), "
          f"{len(entries) - len(mine)} other entries")


if __name__ == "__main__":
    cmd, rest = sys.argv[1], sys.argv[2:]
    {"glb": glb, "glb-compare": glb_compare, "dds": dds, "deployed": deployed}[cmd](rest)
