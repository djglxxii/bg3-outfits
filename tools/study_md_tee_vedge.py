"""STUDY round 2: the V edge of a drape against its flat pattern: the free edge of the front from the V point to each
neck point (the front's boundary loop, the part between the shoulder seams' neck ends), its 3D length against the
pattern's v_R / v_L length. args: tag [round=round2]"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_md_tee_run import read_obj, SOLE
R = Path(__file__).resolve().parents[1] / "reference/game/tangerine-tide/md/tee-study"
tag = sys.argv[1]
d = R / (sys.argv[2] if len(sys.argv) > 2 else "round2") / tag
V, G = read_obj(d / f"drape-{tag}-1200.obj")
F = [f for g in G if g.lower().startswith("front") for f in G[g]]
ec = {}
for f in F:
    for a, b in zip(f, f[1:] + f[:1]):
        ec.setdefault((min(a, b), max(a, b)), 0)
        ec[(min(a, b), max(a, b))] += 1
adj = {}
for (a, b), c in ec.items():
    if c == 1:
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
zc = lambda z: (z - SOLE) * 100
# the V point: the lowest boundary vertex near the centre front above the bust
cand = [v for v in adj if abs(V[v, 0]) < 0.01 and zc(V[v, 2]) > 143 and V[v, 1] > 0]
vp = min(cand, key=lambda v: V[v, 2])
out = {}
pat = json.loads((d / "tee.json").read_text())
fr = next(p for p in pat["pieces"] if p["name"] == "front")
P = np.array(fr["points"])
def elen(name):
    a, b = fr["edges"][name]
    idx = list(range(a, b + 1)) if b >= a else list(range(a, len(P))) + list(range(0, b + 1))
    Q = P[idx]
    return float(np.linalg.norm(np.diff(Q, axis=0), axis=1).sum())
for side, sg in (("her_left(+x)", 1), ("her_right(-x)", -1)):
    prev, cur, chain = None, vp, [vp]
    nxt = [n for n in adj[vp] if V[n, 0] * sg > 0]
    cur = max(nxt, key=lambda n: V[n, 0] * sg); prev = vp; chain.append(cur)
    while True:
        nn = [n for n in adj[cur] if n != prev]
        if not nn: break
        n = nn[0]
        # stop where the boundary turns down (the shoulder seam's neck end: the edge's highest point)
        if V[n, 2] < V[cur, 2] - 1e-4 and zc(V[cur, 2]) > 150: break
        prev, cur = cur, n; chain.append(cur)
        if len(chain) > 2000: break
    C = V[chain]
    L3 = float(np.linalg.norm(np.diff(C, axis=0), axis=1).sum()) * 1000
    out[side] = dict(length_3d_mm=round(L3, 1), top_z_cm=round(zc(C[-1, 2]), 2), top_x_mm=round(C[-1, 0] * 1000, 1), points=len(chain))
out["pattern_v_edge_mm"] = dict(v_R=round(elen("v_R"), 1), v_L=round(elen("v_L"), 1))
out["drape_log_shrink_front"] = json.loads((d / f"drape-{tag}-log.json").read_text())["shrink"]["front"]
for s in ("her_left(+x)", "her_right(-x)"):
    out[s]["vs_pattern_pct"] = round(100 * (out[s]["length_3d_mm"] / out["pattern_v_edge_mm"]["v_R"] - 1), 1)
print(json.dumps(out, indent=1))
(d / f"vedge-{tag}.json").write_text(json.dumps(out, indent=1))
