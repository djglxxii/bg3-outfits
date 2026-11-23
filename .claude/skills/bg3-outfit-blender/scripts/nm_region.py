"""Measure a garment NM's folds over one body region, picked in 3D on the garment's own mesh.

System Python (numpy, Pillow). Read-only. Built 2026-11-22 to compare torso wrinkles across mods
(docs/third-party-mod-study.md, "Torso wrinkles"). nm_bands.py does the measuring; this script finds the texels:
it reads the garment's glTF/GLB, keeps the triangles in a HUM_F body region that lie on the body, rasterises their
UVs into a mask at the NM's size and works out the texels per metre from those triangles' UV and 3D areas.

  python nm_region.py --mesh=<.glb|.gltf> --nm=<NM.dds|.png|.tif> [--region=upper-abdomen]
                      [--mesh-filter=<substring of the mesh name>] [--packing=auto|bg3-ag|directx]
                      [--max-off-mm=25] [--body=<HUM_F body .gltf>] [--preview=<png>] [--mask-out=<png>]
                      [--json=<out>]

Regions (HUM_F heights in metres, REGIONS below) [mine]:
- upper-abdomen: front, 1.225-1.31 (above the natural waist, under the bust)
- lower-abdomen: front, 1.06-1.18 (under the waist, above the pubis)
- back: back, 1.225-1.36
- bust: front, 1.33-1.42
"front" keeps faces whose normal points forward (cos > 0.6) within 10 cm of the midline. The distance filter
measures to the nearest body vertex (about 1-2 cm apart), so it reads a few mm high.

--max-off-mm drops faces further from the skin than that (loose skirts, aprons, collars). --preview writes the
region's NM as shaded relief at 2 px/mm, lit from the top left, for looking at the folds side by side.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nm_bands  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
BODY = ROOT / "reference/game/bodies/HUM_F/HUM_F_NKD_Body_A.gltf"
CTYPE = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def read_gltf(path):
    """[(mesh name, positions, normals, uv0, triangles)] in the file's world frame (node transforms applied)."""
    path = Path(path)
    raw = path.read_bytes()
    if raw[:4] == b"glTF":
        n = struct.unpack_from("<I", raw, 12)[0]
        doc = json.loads(raw[20:20 + n])
        off = 20 + n
        bins = [raw[off + 8:off + 8 + struct.unpack_from("<I", raw, off)[0]]]
    else:
        doc = json.loads(raw)
        bins = [(path.parent / b["uri"]).read_bytes() for b in doc["buffers"]]

    def acc(i):
        a = doc["accessors"][i]
        bv = doc["bufferViews"][a["bufferView"]]
        dt, nc = np.dtype(CTYPE[a["componentType"]]), NCOMP[a["type"]]
        start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride") or dt.itemsize * nc
        buf = bins[bv.get("buffer", 0)]
        out = np.ndarray((a["count"], nc), dt, buf, start, (stride, dt.itemsize)).astype(np.float64)
        if a.get("normalized"):
            out /= np.iinfo(dt).max
        return out

    def local(node):
        if "matrix" in node:
            return np.array(node["matrix"], float).reshape(4, 4).T
        t = np.eye(4)
        x, y, z, w = node.get("rotation", [0, 0, 0, 1])
        r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        t[:3, :3] = r * np.array(node.get("scale", [1, 1, 1]))[None, :]
        t[:3, 3] = node.get("translation", [0, 0, 0])
        return t

    out = []

    def walk(i, parent):
        node = doc["nodes"][i]
        m = parent @ local(node)
        if "mesh" in node:
            mesh = doc["meshes"][node["mesh"]]
            mm = np.eye(4) if "skin" in node else m        # glTF ignores a skinned mesh node's own transform
            for p in mesh["primitives"]:
                at = p["attributes"]
                if "TEXCOORD_0" not in at:
                    continue
                pos = acc(at["POSITION"]) @ mm[:3, :3].T + mm[:3, 3]
                nrm = acc(at["NORMAL"]) @ mm[:3, :3].T if "NORMAL" in at else None
                tri = acc(p["indices"]).astype(np.int64).reshape(-1, 3) if "indices" in p \
                    else np.arange(len(pos)).reshape(-1, 3)
                out.append((mesh.get("name", node.get("name", "?")), pos, nrm, acc(at["TEXCOORD_0"]), tri))
        for c in node.get("children", []):
            walk(c, m)

    scene = doc["scenes"][doc.get("scene", 0)]
    for i in scene["nodes"]:
        walk(i, np.eye(4))
    return out


# HUM_F heights (m) [mine]: the body's waist is narrowest at about 1.19-1.215 (where the Aerobics belt sits), the
# breasts start at about 1.32 and peak at about 1.38, the front of the body is -z (the bust reaches z -0.160).
REGIONS = {"upper-abdomen": (1.225, 1.31, +1), "lower-abdomen": (1.06, 1.18, +1),
           "back": (1.225, 1.36, -1), "bust": (1.33, 1.42, +1)}
FORWARD = np.array([0.0, 0.0, -1.0])


def body_verts(body_path):
    """The HUM_F body's vertices (LOD0 only), for the distance filter."""
    parts = [p for p in read_gltf(body_path) if "LOD" not in p[0]]
    return np.concatenate([p[1] for p in parts])


def nearest_dist(points, verts, chunk=512):
    d = np.empty(len(points))
    for i in range(0, len(points), chunk):
        p = points[i:i + chunk]
        d[i:i + chunk] = np.sqrt(((p[:, None, :] - verts[None, :, :]) ** 2).sum(-1).min(1))
    return d


def raster(mask, uv_px):
    """Fill each UV triangle (pixel coordinates, rows down) into mask."""
    H, W = mask.shape
    for t in uv_px:
        c0, r0 = np.floor(t.min(0)).astype(int)
        c1, r1 = np.ceil(t.max(0)).astype(int)
        c0, r0, c1, r1 = max(c0, 0), max(r0, 0), min(c1, W - 1), min(r1, H - 1)
        if c1 < c0 or r1 < r0:
            continue
        cc, rr = np.meshgrid(np.arange(c0, c1 + 1) + 0.5, np.arange(r0, r1 + 1) + 0.5)
        (x0, y0), (x1, y1), (x2, y2) = t
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue
        a = ((y1 - y2) * (cc - x2) + (x2 - x1) * (rr - y2)) / den
        b = ((y2 - y0) * (cc - x2) + (x0 - x2) * (rr - y2)) / den
        inside = (a >= -1e-6) & (b >= -1e-6) & (a + b <= 1 + 1e-6)
        mask[r0:r1 + 1, c0:c1 + 1] |= inside


def load_nm(path, packing):
    im = Image.open(path)
    a = np.asarray(im.convert("RGBA")).astype(np.float64) / 255
    if packing == "auto":
        packing = "bg3-ag" if im.mode == "RGBA" and a[..., 3].std() > 0.02 else "directx"
    if packing == "bg3-ag":
        x, y = 2 * a[..., 3] - 1, 1 - 2 * a[..., 1]
    else:
        x, y = 2 * a[..., 0] - 1, 1 - 2 * a[..., 1]
    return x, y, packing


def preview(x, y, mask, tpm, out, px_per_mm=2.0):
    rows, cols = np.nonzero(mask)
    r0, r1, c0, c1 = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
    X, Y, M = x[r0:r1, c0:c1], y[r0:r1, c0:c1], mask[r0:r1, c0:c1]
    Z = np.sqrt(np.clip(1 - X * X - Y * Y, 0, 1))
    L = np.array([-0.45, 0.55, 0.70])
    L /= np.linalg.norm(L)
    shade = np.clip(X * L[0] + Y * L[1] + Z * L[2], 0, 1)
    ref = L[2]                                       # a flat texel's shade
    img = np.clip(0.55 + 2.2 * (shade - ref), 0, 1)
    img = np.where(M, img, 0.15)
    s = px_per_mm * 1000 / tpm
    im = Image.fromarray((img * 255).astype(np.uint8)).resize(
        (max(1, int(img.shape[1] * s)), max(1, int(img.shape[0] * s))), Image.BILINEAR)
    im.save(out)


def main(argv):
    o = dict(a[2:].split("=", 1) for a in argv if a.startswith("--") and "=" in a)
    region = o.get("region", "upper-abdomen")
    bv = body_verts(o.get("body", BODY))
    h0, h1, side = REGIONS[region]
    fwd = FORWARD * side
    x, y, packing = load_nm(o["nm"], o.get("packing", "auto"))
    H, W = x.shape
    mask = np.zeros((H, W), bool)
    uv_area = area3 = 0.0
    picked, offs = 0, []
    for name, pos, nrm, uv, tri in read_gltf(o["mesh"]):
        if "mesh-filter" in o and o["mesh-filter"] not in name:
            continue
        p = pos[tri]
        cen = p.mean(1)
        fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        a3 = 0.5 * np.linalg.norm(fn, axis=1)
        if nrm is not None:
            n = nrm[tri].mean(1)
        else:
            n = fn
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        keep = (cen[:, 1] >= h0) & (cen[:, 1] <= h1) & (n @ fwd > 0.6) & (np.abs(cen[:, 0]) < 0.10) & (a3 > 0)
        if not keep.any():
            continue
        d = nearest_dist(cen[keep], bv)
        idx = np.nonzero(keep)[0][d * 1000 <= float(o.get("max-off-mm", 25))]
        if not len(idx):
            continue
        offs.append(nearest_dist(cen[idx], bv))
        t = uv[tri[idx]] * np.array([W, H])
        raster(mask, t)
        e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        uv_area += 0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum()
        area3 += a3[idx].sum()
        picked += len(idx)
    if not picked:
        raise SystemExit(f"no faces in {region} ({h0:.3f}-{h1:.3f} m)")
    tpm = float(np.sqrt(uv_area / area3))
    rep = nm_bands.measure(x, y, mask, tpm, float(o.get("band-mm", 3)), float(o.get("detrend-mm", 40)))
    off = np.concatenate(offs) * 1000
    rep.update(region=region, heights_m=[round(h0, 3), round(h1, 3)], faces=picked, packing=packing,
               off_body_vertex_mm_median=round(float(np.median(off)), 1), mesh=str(o["mesh"]), nm=str(o["nm"]))
    if "preview" in o:
        preview(x, y, mask, tpm, o["preview"])
    if "mask-out" in o:
        Image.fromarray((mask * 255).astype(np.uint8)).save(o["mask-out"])
    print(json.dumps(rep))
    if "json" in o:
        Path(o["json"]).write_text(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
