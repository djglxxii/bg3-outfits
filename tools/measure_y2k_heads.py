"""Y2K Street Outfit, sunglasses: the 31 female heads that wear HUM_F's fit, as depth maps (plan §26.2, §27).

One rigid pair of glasses is worn by every one of these heads, so the fit is read off all of them: where the skin's front is
in front of each point of the face, where the sides of the head are along the arms, and where the ears stand.
Reads the vanilla heads' glTF conversions in reference/game/workbench/build-aerobics-sweatbands/heads (ignored) and caches
reference/game/workbench/build-y2k-accessories/heads.npz. World metres, the workbench's axes (x left, y forward, z up).

  blender.cmd --background --python-exit-code 1 --python tools/measure_y2k_heads.py

Arrays, all over the 31 heads in `names`:
  X, Z, skin[h, iz, ix], lash[h, iz, ix], eye[h, iz, ix]: the largest y a ray from the front meets (NaN: none)
  SY, SZ, side[h, iz, iy], sideR: the largest |x| a ray from the side meets on head and scalp, left and right
  ear[h, iz, iy], earin[h, iz, iy]: the outermost |x| of the left ear, and its innermost (NaN where it has none)
  eye_x, eye_y, eye_z: each head's pupils' |x|, front and height
"""
import json
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
HEADS = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads"
OUT = ROOT / "reference/game/workbench/build-y2k-accessories/heads.npz"
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def load(path):
    g = json.loads(path.read_text())
    buf = (path.parent / g["buffers"][0]["uri"]).read_bytes()

    def acc(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        d, k = np.dtype(CT[a["componentType"]]), NC[a["type"]]
        off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        st = v.get("byteStride", d.itemsize * k)
        raw = np.frombuffer(buf, np.uint8, count=st * (a["count"] - 1) + d.itemsize * k, offset=off)
        return np.lib.stride_tricks.as_strided(raw, (a["count"], d.itemsize * k), (st, 1)).copy().reshape(-1).view(d).reshape(a["count"], k)
    out = {}
    for m in g["meshes"]:
        if "_LOD" in m["name"]:
            continue
        p = m["primitives"][0]
        P = acc(p["attributes"]["POSITION"]).astype(float)
        out[m["name"].replace(path.stem + "_", "").replace("_Mesh", "")] = (
            np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), acc(p["indices"]).reshape(-1, 3).astype(int))
    return out


def tree(*meshes):
    V, F, n = [], [], 0
    for P, I in meshes:
        V += [tuple(p) for p in P]
        F += [tuple(int(i) + n for i in t) for t in I]
        n += len(P)
    return BVHTree.FromPolygons(V, F, all_triangles=True)


X = np.arange(-.072, .07201, .001)
Z = np.arange(1.676, 1.75001, .001)
SY = np.arange(-.050, .11001, .001)
SZ = np.arange(1.690, 1.76001, .001)


def front(t):
    out = np.full((len(Z), len(X)), np.nan)
    for i, z in enumerate(Z):
        for j, x in enumerate(X):
            h = t.ray_cast(Vector((x, .25, z)), Vector((0, -1, 0)), .3)[0]
            if h is not None:
                out[i, j] = h.y
    return out


def sides(t, sx=1, inward=True):
    """|x| of the first hit: from outside inward, or from the middle plane outward (the near face of an ear)."""
    out = np.full((len(SZ), len(SY)), np.nan)
    for i, z in enumerate(SZ):
        for j, y in enumerate(SY):
            o, d = (Vector((.2 * sx, y, z)), Vector((-sx, 0, 0))) if inward else (Vector((.045 * sx, y, z)), Vector((sx, 0, 0)))
            h = t.ray_cast(o, d, .2 if inward else .12)[0]
            if h is not None and h.x * sx > 0:
                out[i, j] = h.x * sx
    return out


data = {k: [] for k in ("skin", "lash", "eye", "side", "sideR", "ear", "earin", "eye_x", "eye_y", "eye_z")}
names = []
for f in sorted(HEADS.glob("*.gltf")):
    M = load(f)
    names.append(f.stem.replace("_NKD_Head_", "_"))
    E = M["Eyes"][0]
    L, R = E[E[:, 0] > 0], E[E[:, 0] < 0]
    cl, cr = (L.max(0) + L.min(0)) / 2, (R.max(0) + R.min(0)) / 2
    data["eye_x"].append((cl[0] - cr[0]) / 2)
    data["eye_y"].append((L[:, 1].max() + R[:, 1].max()) / 2)
    data["eye_z"].append((cl[2] + cr[2]) / 2)
    head = M["Mesh"] if "Mesh" in M else M[""]
    data["skin"].append(front(tree(head)))
    data["lash"].append(front(tree(M["Eyelashes"])))
    data["eye"].append(front(tree(M["Eyes"])))
    t = tree(head, M["Scalp"]) if "Scalp" in M else tree(head)
    data["side"].append(sides(t))
    data["sideR"].append(sides(t, -1))
    e = tree(M["Ears"])
    data["ear"].append(sides(e))
    data["earin"].append(sides(e, 1, False))
    print("OUT", names[-1], sorted(M))
OUT.parent.mkdir(parents=True, exist_ok=True)
np.savez_compressed(OUT, names=np.array(names), X=X, Z=Z, SY=SY, SZ=SZ, **{k: np.array(v) for k, v in data.items()})
print("OUT", len(names), "heads to", OUT)
