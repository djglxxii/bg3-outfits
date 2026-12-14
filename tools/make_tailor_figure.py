"""Write the figure file the tailor's tape measure reads (tools/tailor_tape.py): the Body Type 1 body in cm,
floor at 0, x to the wearer's left, y forward of a plumb line through the ankle, with which points belong to the arms.
Nothing in the file says where the body comes from. Usage: python tools/make_tailor_figure.py <out.npz>"""
import json, sys, math, struct
import numpy as np
def hull2d(P):
    P = np.unique(np.round(np.asarray(P, float), 7), axis=0)
    P = P[np.lexsort((P[:, 1], P[:, 0]))]
    cr = lambda o, a, b: (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    def half(pts):
        out = []
        for p in pts:
            while len(out) >= 2 and cr(out[-2], out[-1], p) <= 0: out.pop()
            out.append(p)
        return out
    lo, hi = half(P), half(P[::-1]); return np.array(lo[:-1] + hi[:-1])
D = "C:/src/Outfits/reference/game/bodies/HUM_F/"
g = json.load(open(D + "HUM_F_NKD_Body_A.gltf"))
buf = open(D + g["buffers"][0]["uri"], "rb").read()
def acc(i):
    a = g["accessors"][i]; bv = g["bufferViews"][a["bufferView"]]
    n = {"VEC3": 3, "SCALAR": 1, "VEC4": 4, "VEC2": 2}[a["type"]]
    dt = {5126: "f4", 5123: "u2", 5125: "u4", 5121: "u1"}[a["componentType"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0); stride = bv.get("byteStride", 0)
    item = np.dtype(dt).itemsize * n
    if stride and stride != item:
        raw = np.frombuffer(buf, np.uint8, count=stride * (a["count"] - 1) + item, offset=off)
        idx = (np.arange(a["count"])[:, None] * stride + np.arange(item)[None]).ravel()
        return np.frombuffer(raw[idx].tobytes(), dt).reshape(-1, n)
    return np.frombuffer(buf, dt, count=a["count"] * n, offset=off).reshape(-1, n)
p = g["meshes"][0]["primitives"][0]
P = acc(p["attributes"]["POSITION"]).astype(float); F = acc(p["indices"]).reshape(-1, 3).astype(int)
# bones
nodes = g["nodes"]; parent = {}
for i, n in enumerate(nodes):
    for c in n.get("children", []): parent[c] = i
def local(n):
    M = np.eye(4)
    if "matrix" in n: return np.array(n["matrix"]).reshape(4, 4).T
    q = n.get("rotation", [0, 0, 0, 1]); x, y, z, w = q
    R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
    M[:3, :3] = R * np.array(n.get("scale", [1, 1, 1])); M[:3, 3] = n.get("translation", [0, 0, 0]); return M
def world(i):
    M = local(nodes[i])
    while i in parent: i = parent[i]; M = local(nodes[i]) @ M
    return M
conv = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)   # x left, y forward, z up
bones = {n["name"]: conv(world(i)[:3, 3]) for i, n in enumerate(nodes) if n.get("name")}
V = conv(P)
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
J = acc(p["attributes"]["JOINTS_0"]).astype(int); Wt = acc(p["attributes"]["WEIGHTS_0"]).astype(float)
if Wt.max() > 1.5: Wt = Wt / Wt.sum(1, keepdims=True)
jn = [nodes[j].get("name") for j in g["skins"][0]["joints"]]
isarm = np.array([any(k in n for k in ("Shoulder", "Elbow", "Wrist", "Finger")) for n in jn])
armw = (Wt * isarm[J]).sum(1)
floor = V[:, 2].min(); C = (V - [0, 0, floor]) * 100
names = ("Shoulder_L", "Elbow_L", "Wrist_L", "Knee_L", "Ankle_L", "Hip_L")
J3 = {n: ((bones[n] - [0, 0, floor]) * 100).tolist() for n in names if n in bones}
print({k: [round(x, 1) for x in v] for k, v in J3.items()})
np.savez_compressed(sys.argv[1], V=C.astype(np.float32), E=E.astype(np.int32), arm=armw.astype(np.float32), joints=json.dumps(J3))
print("wrote", sys.argv[1], len(C), "points")
