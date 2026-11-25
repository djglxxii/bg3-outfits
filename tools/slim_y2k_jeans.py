"""Y2K jeans, after the UV stage: make the legs slimmer by a warp of the finished mesh (plan §38, mock-up B).

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1 --python tools/slim_y2k_jeans.py -- [--save]

The user found the legs inflated ("They sort of look inflated", 2026-11-24) and picked B: one leg 640 mm round the calf,
straight from the thigh down. Drawing the jeans again would redo the cloth drop, the trims, the weights, the UVs and the
maps; the warp keeps all of them. At each height every point of the item's cloth pieces moves toward the leg by nearly the
same distance delta(z), less where it is already close to the leg or the shoe:

- points keep their height and their order outward, so no layer can pass another;
- delta(z) is solved every 20 mm so that the hull girth of one leg of the shell reaches the target, then smoothed over
  30 mm (sigma) and drawn as a curve on a 1 mm grid, so the outline has no straight segments;
  it fades to nothing between z 0.825 and 0.885, so the hips, seat, crotch, waist and everything the tee and the chain meet
  stay, and between z 0.165 and 0.095, where the gathered cloth lies on the shoe (without that it met the laces as the toes lift);
- the topology, UVs, weights and face attributes stay; the sneakers don't move.

The solved delta(z) goes to projects/y2k-jeans/art/source/slim.json, and the numbers to projects/y2k/review/slim-jeans.json.
Run it once, on the jeans as tools/create_y2k_jeans.py, create_y2k_trims.py, skin_y2k_jeans.py and uv_y2k_jeans.py leave
them: the script marks each piece and refuses a second run. The gate is 0 crossings within and between the item's pieces.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

SAVE = "--save" in sys.argv
GIRTH = .640                # one leg round the calf, m: the user's pick
MARK = "Y2K_slim"
# The leg and shoe the cloth stays outside of: z (m), centre x, centre y, half width, half depth (mm). The body's and the
# sneakers' sections at these heights, 8 mm added [mine].
CORE = np.array([
    (.05, 103, 20, 62, 140), (.09, 100, 0, 54, 108), (.12, 99, -15, 48, 96), (.16, 98, -48, 42, 62), (.20, 98, -58, 42, 52),
    (.25, 100, -59, 49, 56), (.30, 100, -59, 57, 64), (.35, 99, -59, 64, 70), (.40, 98, -57, 67, 72), (.45, 98, -51, 62, 68),
    (.50, 95, -38, 56, 63), (.55, 90, -18, 55, 65), (.65, 92, -11, 64, 72), (.75, 97, -6, 74, 84), (.85, 98, -2, 88, 95),
    (.95, 98, -10, 92, 106)])

FINE = np.round(np.arange(0, 1.2, .001), 3)


def curve(z, v, sigma=10):
    """v(z) on the 1 mm grid, smoothed over sigma mm: no kinks at the keys."""
    k = np.exp(-.5 * (np.arange(-4 * sigma, 4 * sigma + 1) / sigma) ** 2)
    return np.convolve(np.pad(np.interp(FINE, z, v), 4 * sigma, mode="edge"), k / k.sum(), "valid")


CENTRE_HALF = [curve(CORE[:, 0], CORE[:, i]) / 1000 for i in (1, 2, 3, 4)]


def target(z, now):
    """Wanted hull girth of one leg at height z. The thigh keeps a little more; the hem keeps its own."""
    top = np.interp(z, [.55, .70, .86], [GIRTH, .665, .9])
    low = np.interp(z, [.08, .14, .26], [.62, GIRTH * .985, GIRTH])
    return min(now, top if z > .40 else low)


def ease(e, d):
    """e - d far from the leg, less near it: rising everywhere (slope at least 0.23), and the identity at d = 0."""
    length = np.maximum(1.3 * d, .010)
    return e - d * (1 - np.exp(-np.maximum(e, 0) / length))


def warp(P, delta):
    """P moved toward the leg's core by delta(z) metres."""
    P = np.asarray(P, float)
    side = np.where(P[:, 0] < 0, -1.0, 1.0)
    cx, cy, rx, ry = (np.interp(P[:, 2], FINE, c) for c in CENTRE_HALF)
    dx, dy = np.abs(P[:, 0]) - cx, P[:, 1] - cy
    r = np.hypot(dx, dy)
    far = r > 1e-6
    ux, uy = np.where(far, dx / np.maximum(r, 1e-9), 1), np.where(far, dy / np.maximum(r, 1e-9), 0)
    r0 = 1 / np.sqrt((ux / rx) ** 2 + (uy / ry) ** 2)
    d = delta(P[:, 2])
    new = np.where(r > r0, r0 + ease(r - r0, d), r)
    Q = np.stack([side * (cx + ux * new), cy + uy * new, P[:, 2]], 1)
    return np.where((d > 1e-9)[:, None], Q, P)


def hull(p):
    p = sorted(map(tuple, p))

    def half(q):
        h = []
        for r in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (r[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (r[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(r)
        return h
    a, b = half(p), half(p[::-1])
    return np.array(a[:-1] + b[:-1])


def section(P, E, z):
    a, b = P[E[:, 0]], P[E[:, 1]]
    m = (a[:, 2] - z) * (b[:, 2] - z) < 0
    a, b = a[m], b[m]
    s = a + (b - a) * ((z - a[:, 2]) / (b[:, 2] - a[:, 2]))[:, None]
    return s[s[:, 0] > 0]


def girth(s):
    h = hull(s[:, :2])
    return float(np.linalg.norm(np.roll(h, -1, 0) - h, axis=1).sum())


ZS = np.round(np.arange(.06, .90, .02), 2)


def solve(P, E):
    out = []
    for z in ZS:
        s = section(P, E, z)
        now = girth(s)
        want = target(z, now)
        lo, hi = 0.0, .12
        if want >= now - 1e-4:
            out.append(0.0)
            continue
        for _ in range(26):
            mid = (lo + hi) / 2
            if girth(warp(s, lambda q, m=mid: np.full(len(q), m))) > want:
                lo = mid
            else:
                hi = mid
        out.append(hi)
    d = np.array(out)
    k = np.exp(-.5 * (np.arange(-6, 7) * .02 / .03) ** 2)
    k /= k.sum()
    d = np.convolve(np.concatenate([[d[0]] * 6, d, [0] * 6]), k, "valid")
    up, low = np.clip((.885 - FINE) / .06, 0, 1), np.clip((FINE - .095) / .07, 0, 1)
    return curve(ZS, d) * (up * up * (3 - 2 * up)) * (low * low * (3 - 2 * low))


def world(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


def nearest(P, t):
    return np.array([t.find_nearest(Vector(p))[3] for p in P]) * 1000


J = [o for o in bpy.data.collections["Y2K_JeansItem"].objects if o.type == "MESH"]
S = [o for o in bpy.data.collections["Y2K_Sneakers"].objects if o.type == "MESH"]
done = [o.name for o in J if MARK in o]
if done:
    raise RuntimeError(f"already slimmed: {done}")
if any(o.data.has_custom_normals or o.data.shape_keys for o in J):
    raise RuntimeError("a piece has custom normals or shape keys; this script moves vertices only")

shell = bpy.data.objects["Y2K_Jeans"]
P0 = world(shell)
E = np.array([e.vertices[:] for e in shell.data.edges])
D = solve(P0, E)


def delta(z):
    return np.interp(z, FINE, D, right=0.0)


body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
body.data.calc_loop_triangles()
BP = world(body)
BT = [t.vertices[:] for t in body.data.loop_triangles if (np.abs(BP[list(t.vertices), 0]) < .2).all() and (BP[list(t.vertices), 2] < 1).all()]
leg = BVHTree.FromPolygons([Vector(p) for p in BP], BT)
sv, sf = [], []
for o in S:
    o.data.calc_loop_triangles()
    sf += [[i + len(sv) for i in t.vertices] for t in o.data.loop_triangles]
    sv += [Vector(p) for p in world(o)]
shoe = BVHTree.FromPolygons(sv, sf)


def clear(P):
    a = nearest(P[(P[:, 2] < .80) & (P[:, 2] > .10)], leg)
    b = nearest(P[P[:, 2] < .25], shoe)
    return dict(leg_min=round(float(a.min()), 1), leg_median=round(float(np.median(a)), 1), shoe_min=round(float(b.min()), 1))


report = dict(girth_target_mm=GIRTH * 1000, before=clear(P0), girth_mm={})
for o in J:
    P = world(o)
    Q = warp(P, delta)
    inv = o.matrix_world.inverted()
    o.data.vertices.foreach_set("co", np.array([tuple(inv @ Vector(q)) for q in Q], np.float32).ravel())
    o.data.update()
    o[MARK] = round(GIRTH * 1000)
    step = np.linalg.norm(Q - P, axis=1) * 1000
    report.setdefault("moved_mm", {})[o.name] = dict(max=round(float(step.max()), 1), mean=round(float(step.mean()), 1))
P1 = world(shell)
for z in (.85, .80, .70, .60, .50, .40, .30, .20, .10):
    report["girth_mm"][f"{z:.2f}"] = [round(1000 * girth(section(P, E, z))) for P in (P0, P1)]
report["after"] = clear(P1)
L0, L1 = (np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) for P in (P0, P1))
keep = L0 > .0015
q = L1[keep] / L0[keep]
report["edge_scale"] = dict(p1=round(float(np.percentile(q, 1)), 3), median=round(float(np.median(q)), 3), p99=round(float(np.percentile(q, 99)), 3))
own, pairs = ml.crossings({o.name: ml.world_mesh(o, True) for o in J + S})
report["crossings"] = dict(own={k: v for k, v in own.items() if v}, pairs={"-".join(k): v for k, v in pairs.items() if v})
report["delta_mm"] = {f"{z:.2f}": round(float(delta(z)) * 1000, 2) for z in ZS}
for k, v in report.items():
    print("OUT", k, v)
if report["crossings"]["own"] or report["crossings"]["pairs"]:
    raise RuntimeError("the slimmed pieces cross at rest")
if SAVE:
    (ROOT / "projects/y2k-jeans/art/source/slim.json").write_text(json.dumps(dict(
        note="delta(z) by which tools/slim_y2k_jeans.py moves the jeans toward the leg (plan 38, B); solved from the drawn jeans",
        girth_mm=GIRTH * 1000, z=[float(z) for z in FINE[::10]], delta_mm=[round(float(d) * 1000, 4) for d in D[::10]]), indent=2) + "\n", encoding="utf-8", newline="\n")
    (ROOT / "projects/y2k/review/slim-jeans.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    bpy.ops.wm.save_mainfile()
    print("OUT saved")
