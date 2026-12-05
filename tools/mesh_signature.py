"""Usage: python tools/mesh_signature.py <glob of .gltf/.glb>...

Per mesh: share of triangle corners near 90 deg (quads split in two), near 60 deg, and the spread of edge lengths.
A Marvelous Designer drape is an even mesh of near-equilateral triangles; a hand-modelled garment is mostly quads."""
import json, struct, sys, glob
from pathlib import Path
import numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def load(p):
    p = Path(p)
    if p.suffix == ".glb":
        b = p.read_bytes(); n = struct.unpack_from("<I", b, 12)[0]
        J = json.loads(b[20:20 + n]); bin_ = b[20 + n + 8:]
    else:
        J = json.loads(p.read_text()); bin_ = (p.parent / J["buffers"][0]["uri"]).read_bytes()
    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]
        off = v.get("byteOffset", 0) + a.get("byteOffset", 0); dt = CT[a["componentType"]]; k = NC[a["type"]]
        stride = v.get("byteStride", 0); item = np.dtype(dt).itemsize * k
        if stride and stride != item:
            raw = np.frombuffer(bin_, np.uint8, count=stride * a["count"], offset=off).reshape(a["count"], stride)[:, :item]
            return np.frombuffer(raw.tobytes(), dt).reshape(a["count"], k)
        return np.frombuffer(bin_, dt, count=a["count"] * k, offset=off).reshape(a["count"], k)
    for m in J["meshes"]:
        for pr in m["primitives"]:
            if "indices" not in pr: continue
            yield m["name"], acc(pr["attributes"]["POSITION"]).astype(float), acc(pr["indices"]).reshape(-1, 3).astype(int)
def sig(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    def ang(p, q, r):
        u, w = q - p, r - p
        cos = (u * w).sum(1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(w, axis=1), 1e-12)
        return np.degrees(np.arccos(np.clip(cos, -1, 1)))
    A = np.concatenate([ang(a, b, c), ang(b, c, a), ang(c, a, b)])
    E = np.concatenate([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1)])
    E = E[E > 0]
    tri_max = np.max(np.stack([ang(a, b, c), ang(b, c, a), ang(c, a, b)]), axis=0)
    return dict(tris=len(F), right=np.mean(np.abs(A - 90) < 5), sixty=np.mean(np.abs(A - 60) < 10),
                maxang_med=np.median(tri_max), edge_cv=np.std(E) / np.mean(E), edge_med_mm=1000 * np.median(E))
for pat in sys.argv[1:]:
    for f in sorted(glob.glob(pat)):
        for name, V, F in load(f):
            if len(F) < 300 or "NKD_Body" in name: continue
            s = sig(V, F)
            print(f"{Path(f).stem[:38]:38s} {name[:34]:34s} {s['tris']:6d} right {s['right']:.2f} ~60 {s['sixty']:.2f} "
                  f"max-angle median {s['maxang_med']:5.1f} edge cv {s['edge_cv']:.2f} edge {s['edge_med_mm']:.1f} mm")
