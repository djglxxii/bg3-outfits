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
bones = {n["name"]: conv(world(i)[:3, 3]) for i, n in enumerate(nodes) if n.get("name") in ("Ankle_L", "Knee_L", "Toes_L", "ToesEnd_L_endBone", "Hip_L", "Pelvis")}
V = conv(P)
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
E0 = E
def setE(mask): 
    global E
    E = E0[mask[E0[:, 0]] & mask[E0[:, 1]]]
def plane_cut(o, n):
    n = np.asarray(n, float); n /= np.linalg.norm(n)
    a, b = V[E[:, 0]], V[E[:, 1]]; da, db = (a - o) @ n, (b - o) @ n
    m = da * db < 0; t = da[m] / (da[m] - db[m]); return a[m] + (b[m] - a[m]) * t[:, None]
def girth(p2):
    H = hull2d(p2); return float(np.sum(np.linalg.norm(H - np.roll(H, -1, 0), axis=1))), H
floor = V[:, 2].min(); torso = np.abs(V[:, 0]) < 0.30
print("bones cm:", {k: np.round(v * 100, 2).tolist() for k, v in bones.items()}, "floor", round(floor * 100, 2))
mid = V[(np.abs(V[:, 0]) < 0.004) & (V[:, 2] > 0.5) & (V[:, 2] < 1.0)]
crotch = mid[:, 2].min() - floor; print("crotch height cm %.1f" % (crotch * 100))
setE(torso)
rows = []
print("\nheight above sole: tape girth | width | depth | front y | back y | side x   (cm; y forward of the ankle line, + = front)")
for h in np.arange(0.70, 1.361, 0.01):
    P = plane_cut(np.array([0, 0, floor + h]), [0, 0, 1])
    if len(P) < 6: continue
    g, H = girth(P[:, :2]); rows.append((h, g, np.ptp(H[:, 0]), np.ptp(H[:, 1]), H[:, 1].max(), H[:, 1].min(), H[:, 0].max()))
R = np.array(rows)
for r in R[::2]: print("  %5.1f  %6.1f | %5.1f | %5.1f | %5.1f | %6.1f | %5.1f" % tuple(x * 100 for x in r))
def at(h): return R[np.argmin(np.abs(R[:, 0] - h))]
w = R[(R[:, 0] > crotch + 0.12)]; wi = w[w[:, 1].argmin()]; print("\nnatural waist (smallest): girth %.1f at %.1f" % (wi[1] * 100, wi[0] * 100))
hp = R[(R[:, 0] > crotch - 0.02) & (R[:, 0] < wi[0])]; hi = hp[hp[:, 1].argmax()]; print("fullest hip: girth %.1f at %.1f" % (hi[1] * 100, hi[0] * 100))
bk = hp[hp[:, 5].argmin()]; print("seat most prominent (back): y %.1f at height %.1f" % (bk[5] * 100, bk[0] * 100))
# surface drops from the waist down: centre front, centre back, side
def arc(col, h0, h1, sign):
    seg = R[(R[:, 0] <= h0 + 1e-6) & (R[:, 0] >= h1 - 1e-6)][::-1]   # top to bottom
    pts = np.c_[sign * seg[:, col], seg[:, 0]]
    H = hull2d(pts); # outer chain only: tape laid on the body bridges hollows
    top, bot = pts[0], pts[-1]
    # walk hull between top and bottom on the outer (max) side
    order = H[np.argsort(-H[:, 1])]
    chain = [p for p in order if p[0] >= np.interp(p[1], [bot[1], top[1]], [bot[0], top[0]]) - 1e-9]
    chain = np.array(chain); return float(np.sum(np.linalg.norm(np.diff(chain, axis=0), axis=1)))
for name, h0 in (("natural waist", wi[0]),):
    for drop_to in (hi[0], crotch, crotch - 0.03, crotch - 0.06):
        print("  from %s (%.1f) down to height %.1f: straight %.1f | along centre back %.1f | centre front %.1f | side %.1f" % (name, h0 * 100, drop_to * 100, (h0 - drop_to) * 100, arc(5, h0, drop_to, -1) * 100, arc(4, h0, drop_to, 1) * 100, arc(6, h0, drop_to, 1) * 100))
# one thigh
setE(V[:, 0] > 0.0)
print("\none thigh, by height: girth | width | depth")
for h in np.arange(crotch - 0.10, crotch + 0.001, 0.02):
    P = plane_cut(np.array([0, 0, floor + h]), [0, 0, 1]); P = P[P[:, 0] < 0.30]
    g, H = girth(P[:, :2]); print("  %5.1f  %5.1f | %5.1f | %5.1f" % (h * 100, g * 100, np.ptp(H[:, 0]) * 100, np.ptp(H[:, 1]) * 100))
