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
keep = V[:, 0] > 0.0; E = E[keep[E[:, 0]] & keep[E[:, 1]]]   # her left leg
print("bones (cm):", {k: np.round(v * 100, 2).tolist() for k, v in bones.items()})
def plane_cut(o, n):
    n = np.asarray(n, float); n /= np.linalg.norm(n)
    a, b = V[E[:, 0]], V[E[:, 1]]; da, db = (a - o) @ n, (b - o) @ n
    m = da * db < 0; t = da[m] / (da[m] - db[m]); return a[m] + (b[m] - a[m]) * t[:, None], n
def girth(pts2):
    H = hull2d(pts2); return float(np.sum(np.linalg.norm(H - np.roll(H, -1, 0), axis=1))), H
leg = V[keep & (V[:, 2] < 0.55)]
floor = leg[:, 2].min(); print("sole lowest z cm", round(floor * 100, 2))
foot = leg[leg[:, 2] < floor + 0.06]
yb, yt = foot[:, 1].min(), foot[:, 1].max()
print("foot length cm", round((yt - yb) * 100, 2), "heel back y", round(yb * 100, 2), "toe tip y", round(yt * 100, 2))
print("foot x range cm", np.round([foot[:, 0].min() * 100, foot[:, 0].max() * 100], 2))
# foot: vertical sections across the foot at stations from the heel
print("\nfoot cross-sections (plane across the foot), station = cm forward of heel back: width, height, girth (cm)")
best = None
for s in np.arange(0.02, yt - yb, 0.01):
    pts, _ = plane_cut(np.array([0, yb + s, 0]), [0, 1, 0])
    pts = pts[pts[:, 2] < floor + 0.13]
    if len(pts) < 6: continue
    gi, H = girth(pts[:, [0, 2]]); w = np.ptp(H[:, 0]); h = np.ptp(H[:, 1])
    print(f"  {s*100:5.1f}  w {w*100:5.2f}  h {h*100:5.2f}  girth {gi*100:5.2f}  top z {(H[:,1].max()-floor)*100:5.2f}")
# horizontal sections
print("\nhorizontal sections, height above sole (cm): width(x), depth(y), tape girth, centre x,y, back y, front y (cm)")
rows = []
for h in list(np.arange(0.06, 0.50, 0.02)):
    pts, _ = plane_cut(np.array([0, 0, floor + h]), [0, 0, 1])
    if len(pts) < 6: continue
    gi, H = girth(pts[:, :2]); rows.append((h, gi))
    print(f"  {h*100:5.1f}  w {np.ptp(H[:,0])*100:5.2f}  d {np.ptp(H[:,1])*100:5.2f}  girth {gi*100:5.2f}  c ({(H[:,0].min()+H[:,0].max())*50:5.2f},{(H[:,1].min()+H[:,1].max())*50:5.2f})  back {H[:,1].min()*100:6.2f} front {H[:,1].max()*100:6.2f}")
fine = []
for h in np.arange(0.07, 0.50, 0.0025):
    pts, _ = plane_cut(np.array([0, 0, floor + h]), [0, 0, 1])
    if len(pts) >= 6: fine.append((h, girth(pts[:, :2])[0]))
fine = np.array(fine)
lo = fine[(fine[:, 0] > 0.08) & (fine[:, 0] < 0.22)]; i = lo[:, 1].argmin(); print("\nnarrowest ankle: girth %.2f at %.1f cm" % (lo[i, 1] * 100, lo[i, 0] * 100))
hi = fine[(fine[:, 0] > 0.2) & (fine[:, 0] < 0.45)]; i = hi[:, 1].argmax(); print("fullest calf: girth %.2f at %.1f cm" % (hi[i, 1] * 100, hi[i, 0] * 100))
# heel-instep girths: planes through the heel's back-bottom point, hinge axis x
print("\ngirth round the heel and instep: plane through the back-bottom of the heel, tilted forward from vertical by angle")
hp = np.array([0, yb + 0.004, floor + 0.004])
for ang in range(20, 75, 5):
    a = math.radians(ang); n = np.array([0, math.cos(a), -math.sin(a)])   # plane contains x axis and direction (0, sin a, cos a)
    pts, n = plane_cut(hp, n)
    if len(pts) < 6: continue
    u = np.array([0, math.sin(a), math.cos(a)]); gi, H = girth(np.stack([pts[:, 0], pts @ u], 1))
    print(f"  {ang:3d} deg  girth {gi*100:5.2f}")
