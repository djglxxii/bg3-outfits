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
E0 = E
def cut(mask, o, n):
    Em = E0[mask[E0[:, 0]] & mask[E0[:, 1]]]; n = np.asarray(n, float); n /= np.linalg.norm(n)
    a, b = V[Em[:, 0]], V[Em[:, 1]]; da, db = (a - o) @ n, (b - o) @ n
    m = da * db < 0; t = da[m] / (da[m] - db[m]); return a[m] + (b[m] - a[m]) * t[:, None]
def girth(p2):
    H = hull2d(p2); return float(np.sum(np.linalg.norm(H - np.roll(H, -1, 0), axis=1))), H
floor = V[:, 2].min(); up = lambda z: (z - floor) * 100
B = lambda n: bones[n]
for n in ("Neck_M", "Head_M", "Chest_M", "Scapula_L", "Shoulder_L", "Elbow_L", "Wrist_L"): print(n, "x %.1f  y %.1f  height %.1f" % (B(n)[0] * 100, B(n)[1] * 100, up(B(n)[2])))
ax = B("Elbow_L") - B("Shoulder_L"); L = np.linalg.norm(ax); ax /= L
print("upper arm length joint to joint %.1f; arm points %.0f deg below level; forearm %.1f" % (L * 100, np.degrees(np.arcsin(-ax[2])), np.linalg.norm(B("Wrist_L") - B("Elbow_L")) * 100))
print("mesh top (neck cut) height %.1f" % up(V[:, 2].max()))
torso = armw < 0.5
print("\ntorso by height (arms left out): girth | width | depth | front | back | half width")
rows = []
for h in np.arange(1.10, 1.56, 0.01):
    P = cut(torso, np.array([0, 0, floor + h]), [0, 0, 1])
    if len(P) < 6: continue
    gi, H = girth(P[:, :2]); rows.append((h, gi, np.ptp(H[:, 0]), np.ptp(H[:, 1]), H[:, 1].max(), H[:, 1].min(), H[:, 0].max()))
R = np.array(rows)
for r in R[::2]: print("  %5.1f  %6.1f | %5.1f | %5.1f | %5.1f | %6.1f | %5.1f" % tuple(x * 100 for x in r))
bz = R[(R[:, 0] > 1.26) & (R[:, 0] < 1.50)]; b = bz[bz[:, 4].argmax()]; print("bust most forward at height %.1f: girth %.1f" % (b[0] * 100, b[1] * 100))
ub = R[(R[:, 0] > 1.22) & (R[:, 0] < b[0])]; u = ub[ub[:, 1].argmin()]; print("smallest girth under the bust (waist): %.1f at %.1f" % (u[1] * 100, u[0] * 100))
left = V[(V[:, 0] > 0) & torso & (V[:, 2] > floor + 1.25) & (V[:, 2] < floor + 1.50)]; bp = left[left[:, 1].argmax()]
print("bust point: %.1f from centre, height %.1f; bust points apart %.1f" % (bp[0] * 100, up(bp[2]), 2 * bp[0] * 100))
print("\nshoulder line seen from the front: distance from centre -> height of the top of the body")
for x in np.arange(0, 0.24, 0.02):
    m = (np.abs(V[:, 0] - x) < 0.006); print("  %4.1f -> %.1f" % (x * 100, up(V[m, 2].max())), end="")
print("\n\nneck, level sections: height: girth, width, depth")
for h in np.arange(up(V[:, 2].max()) / 100 - 0.005, 1.44, -0.02):
    P = cut(np.abs(V[:, 0]) < 0.12, np.array([0, 0, floor + h]), [0, 0, 1]); 
    if len(P) < 6: continue
    gi, H = girth(P[:, :2]); print("  %.1f: %.1f, %.1f, %.1f (front %.1f back %.1f)" % (h * 100, gi * 100, np.ptp(H[:, 0]) * 100, np.ptp(H[:, 1]) * 100, H[:, 1].max() * 100, H[:, 1].min() * 100))
print("\nupper arm, sections square to the arm, distance from the shoulder joint: girth")
u1 = np.cross(ax, [0, 1, 0]); u1 /= np.linalg.norm(u1); u2 = np.cross(ax, u1)
for t in np.arange(0.0, L + 0.001, 0.02):
    o = B("Shoulder_L") + ax * t; P = cut((armw > 0.3) & (V[:, 0] > 0), o, ax)
    if len(P) < 6: continue
    q = np.c_[(P - o) @ u1, (P - o) @ u2]; q = q[np.linalg.norm(q, axis=1) < 0.12]
    gi, H = girth(q); low = (o + 0)[2]; print("  %4.1f: %.1f" % (t * 100, gi * 100), end="")
# armpit: lowest point of the arm-torso join: verts with armw between .35 and .65 on the underside
mix = V[(armw > 0.35) & (armw < 0.65) & (V[:, 0] > 0)]; print("\narmpit height about %.1f (lowest of the arm-body join), at %.1f from centre; top of the join %.1f" % (up(mix[:, 2].min()), mix[mix[:, 2].argmin(), 0] * 100, up(mix[:, 2].max())))
# armhole girth: loop of the join
c = mix.mean(0); nrm = np.linalg.svd(mix - c)[2][2]; print("armhole (the arm-body join) girth about %.1f" % (girth(np.c_[(mix - c) @ np.linalg.svd(mix - c)[2][0], (mix - c) @ np.linalg.svd(mix - c)[2][1]])[0] * 100))
print("\ncentre line profile (within 0.6 cm of centre): height: front y, back y")
for h in np.arange(1.58, 1.40, -0.01):
    m = (np.abs(V[:, 0]) < 0.006) & (np.abs(V[:, 2] - (floor + h)) < 0.006)
    if m.sum(): print("  %.0f: %.1f, %.1f" % (h * 100, V[m, 1].max() * 100, V[m, 1].min() * 100), end="")
print("\nneck stub alone (within 7.5 cm of centre), level sections:")
for h in (1.575, 1.565, 1.555, 1.545, 1.535):
    P = cut(np.abs(V[:, 0]) < 0.075, np.array([0, 0, floor + h]), [0, 0, 1])
    if len(P) >= 6: gi, H = girth(P[:, :2]); print("  %.1f: girth %.1f width %.1f depth %.1f" % (h * 100, gi * 100, np.ptp(H[:, 0]) * 100, np.ptp(H[:, 1]) * 100))
# lengths over the body
def prof(col, h0, h1, sign):
    seg = R[(R[:, 0] <= h0 + 1e-6) & (R[:, 0] >= h1 - 1e-6)]; pts = np.c_[sign * seg[:, col], seg[:, 0]]; H = hull2d(pts)
    a, b_ = pts[-1], pts[0]; ch = np.array(sorted([q for q in H if q[0] >= np.interp(q[1], [b_[1], a[1]], [b_[0], a[0]]) - 1e-9], key=lambda q: -q[1]))
    return float(np.sum(np.linalg.norm(np.diff(ch, axis=0), axis=1))) * 100
print("front, height 152 down to the waist 123, over the bust: %.1f (straight 29.0); back, 152 to 123: %.1f; side, armpit 141 to waist 123: %.1f" % (prof(4, 1.52, 1.23, 1), prof(5, 1.52, 1.23, -1), prof(6, 1.41, 1.23, 1)))
print("waist 123 down to height 112 at the side: %.1f" % prof(6, 1.23, 1.12, 1))
print("\nshoulder line, every cm from centre: height of the top of the body, and how far forward of the ankle line that top point is")
for x in np.arange(0.04, 0.225, 0.01):
    m = np.abs(V[:, 0] - x) < 0.005; q = V[m][V[m, 2].argmax()]; print("  %4.1f: %.1f (y %.1f)" % (x * 100, up(q[2]), q[1] * 100), end="")
print()
print("shoulder line by plane cuts: distance from centre: top height (y of the top)")
allv = np.ones(len(V), bool)
for x in np.arange(0.05, 0.225, 0.01):
    P = cut(allv, np.array([x, 0, 0]), [1, 0, 0]); P = P[P[:, 2] > floor + 1.40]; q = P[P[:, 2].argmax()]; print("  %4.1f: %.1f (%.1f)" % (x * 100, up(q[2]), q[1] * 100), end="")
print()
