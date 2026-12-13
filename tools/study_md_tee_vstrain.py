"""STUDY round 2: the cloth's stretch next to the V edge, from the drape's UVs (MD writes each vertex's flat position as
its UV; scaled here to the drafted front by the bounding box). Triangles whose flat centroid lies within BAND mm of the
V edge (flat), between 15 % and 85 % of the edge: the stretch along the edge's flat direction and square to it (median).
args: tag [band_mm=20] [round=round2]"""
import json, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1] / "reference/game/tangerine-tide/md/tee-study"
tag = sys.argv[1]
BAND = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
d = R / (sys.argv[3] if len(sys.argv) > 3 else "round2") / tag
V, VT, faces, grp = [], [], {}, None
for line in open(d / f"drape-{tag}-1200.obj"):
    if line.startswith("v "):
        V.append([float(t) for t in line.split()[1:4]])
    elif line.startswith("vt "):
        VT.append([float(t) for t in line.split()[1:3]])
    elif line[:2] in ("g ", "o "):
        grp = line.split(None, 1)[1].strip()
    elif line.startswith("f "):
        faces.setdefault(grp, []).append([(int(t.split("/")[0]) - 1, int(t.split("/")[1]) - 1) for t in line.split()[1:]])
V, VT = np.array(V), np.array(VT)
F = [f for g in faces if g.lower().startswith("front") for f in faces[g]]
pat = json.loads((d / "tee.json").read_text())
fr = next(p for p in pat["pieces"] if p["name"] == "front")
P = np.array(fr["points"])
uv_i = sorted({t for f in F for _, t in f})
U = VT[uv_i]
# MD's UV frame: x as the board (maybe mirrored), y up or down; fit scale + sign by the bounding box
su = (P[:, 0].max() - P[:, 0].min()) / (U[:, 0].max() - U[:, 0].min())
sv = (P[:, 1].max() - P[:, 1].min()) / (U[:, 1].max() - U[:, 1].min())
def flat(t):
    return np.array([(VT[t, 0] - U[:, 0].mean()) * su, (VT[t, 1] - U[:, 1].min()) * sv])
# orientation: the V point is the low notch at the top centre; try y and -y, keep the one whose hem (y min) is wide
FL = np.array([flat(t) for t in range(len(VT))])
if (FL[uv_i][:, 1] < 20).sum() < 5 or np.ptp(FL[uv_i][FL[uv_i][:, 1] < 20][:, 0]) < 200:
    sv = -sv
    FL = np.array([((VT[t, 0] - U[:, 0].mean()) * su, (VT[t, 1] - U[:, 1].max()) * sv) for t in range(len(VT))])
a, b = fr["edges"]["v_R"]
NP, VP = P[a], P[b]
L = np.linalg.norm(VP - NP)
t_ = (VP - NP) / L
n_ = np.array([-t_[1], t_[0]])
out = {}
for side, sg in (("x>0", 1), ("x<0", -1)):
    NPs, ts, ns = NP * [sg, 1], t_ * [sg, 1], n_ * [sg, 1]
    sa, sx = [], []
    for f in F:
        for k in range(1, len(f) - 1):
            tri = [f[0], f[k], f[k + 1]]
            p3 = V[[q[0] for q in tri]]
            p2 = FL[[q[1] for q in tri]]
            c = p2.mean(0) - NPs
            s, dn = c @ ts, abs(c @ ns)
            if not (0.15 * L < s < 0.85 * L and dn < BAND):
                continue
            e = np.c_[p3[1] - p3[0], p3[2] - p3[0]]
            fm = np.c_[p2[1] - p2[0], p2[2] - p2[0]]
            if abs(np.linalg.det(fm)) < 1e-6:
                continue
            G = e @ np.linalg.inv(fm)
            sa.append(np.linalg.norm(G @ ts)); sx.append(np.linalg.norm(G @ ns))
    out[side] = dict(triangles=len(sa), along_edge_p50_pct=round(100 * (np.median(sa) - 1), 1),
                     square_to_edge_p50_pct=round(100 * (np.median(sx) - 1), 1))
out["scale_check"] = dict(su=round(su, 3), sv=round(sv, 3), front_flat_size=np.ptp(FL[uv_i], 0).round(1).tolist(),
                          pattern_size=np.ptp(P, 0).round(1).tolist())
print(tag, json.dumps(out))
(d / f"vstrain-{tag}.json").write_text(json.dumps(out, indent=1))
