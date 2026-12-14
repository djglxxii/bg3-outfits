"""Write a neutrally named OBJ fitting figure for Marvelous Designer: the HUM_F body and a head, bind pose, metres,
y up, facing +z. Usage: python tools/make_fitting_figure.py <out.obj>. For the blind MD agent
(docs/pattern-from-description.md): nothing in the file or its name says where the body comes from."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1] / "reference/game"
SRC = [ROOT / "bodies/HUM_F/HUM_F_NKD_Body_A.gltf", ROOT / "vanilla/monocles/heads/HUM_F_NKD_Head_B/HUM_F_NKD_Head_B.gltf"]
def load(path):
    g = json.load(open(path)); buf = open(path.parent / g["buffers"][0]["uri"], "rb").read()
    def acc(i):
        a = g["accessors"][i]; bv = g["bufferViews"][a["bufferView"]]
        n = {"VEC3": 3, "SCALAR": 1}[a["type"]]; dt = {5126: "f4", 5123: "u2", 5125: "u4"}[a["componentType"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0); stride = bv.get("byteStride", 0); item = np.dtype(dt).itemsize * n
        if stride and stride != item:
            raw = np.frombuffer(buf, np.uint8, count=stride * (a["count"] - 1) + item, offset=off)
            idx = (np.arange(a["count"])[:, None] * stride + np.arange(item)[None]).ravel()
            return np.frombuffer(raw[idx].tobytes(), dt).reshape(-1, n)
        return np.frombuffer(buf, dt, count=a["count"] * n, offset=off).reshape(-1, n)
    m = next(m for m in g["meshes"] if "LOD" not in m["name"]); out = []
    for p in m["primitives"]: out.append((acc(p["attributes"]["POSITION"]).astype(float), acc(p["indices"]).reshape(-1, 3).astype(int)))
    return m["name"], out
V, F = [], []; n = 0
for path in SRC:
    name, prims = load(path)
    for P, T in prims:
        print(name, len(P), "vertices; y", P[:, 1].min().round(3), "to", P[:, 1].max().round(3), "z", P[:, 2].min().round(3), P[:, 2].max().round(3))
        V.append(P * [1, 1, -1]); F.append(T[:, ::-1] + n); n += len(P)
V = np.vstack(V); F = np.vstack(F); V[:, 1] -= V[:, 1].min()      # stand it on the floor
with open(sys.argv[1], "w", newline="\n") as o:
    o.write("o fitting_figure\n")
    for v in V: o.write("v %.6f %.6f %.6f\n" % tuple(v))
    for f in F + 1: o.write("f %d %d %d\n" % tuple(f))
print(len(V), "vertices", len(F), "triangles; height %.3f m; toes at z %.3f" % (V[:, 1].max(), V[V[:, 1] < 0.03][:, 2].max()))
