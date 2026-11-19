"""Dorothy clothes v2, stage 3b: belt, belt loops, buckle and fly buttons.

Redo of v1 (review/stage1-redo-plan.md, approved 2026-11-18). v1 also placed the vest studs here; they come
with the vest at stage 3d, and this script leaves DOR_Studs alone.

From the photo, the turnaround and the craft tile (art/source/reference/):
- a thin brown belt over the top of the shorts' waistband, 13-14 mm wide
- a small rounded-rectangle metal buckle at the centre front with a prong; the tip comes round from the
  wearer's left, through the buckle, and lies over the belt toward the wearer's right
- five denim loops: two at the front (x +-77 mm, 50 deg either side of centre) and three at the back, at the
  centre and 27 deg either side (x +-45 mm) [prelim: belt crops of the turnaround's front and back views; v1 had
  seven]
- six domed shank buttons down the placket (create_dorothy_shorts.py), about 17 mm across: a waistband button
  just under the buckle, then five fly buttons 33.4 mm apart, as the turnaround's front view has them (the photo
  and craft tile show five; the user chose six, 2026-11-18)
No keeper loop shows in the photo, so there is none.

The belt is taut: each edge ring is the convex hull of the shorts (both halves, so the belt is symmetric) at
that height, and its width is a straight line pushed out wherever the shorts bulge between the edges. Its
section is a rounded rectangle (45 deg corners, smooth-shaded). Rigid parts stand off the cloth: the
buttons on base rings that follow the placket (ml.dome), the buckle and prong over the tip, the loops' ends
LOOP_LIFT short of the shorts.

Face order, left first (uvlib.mirror_uvs): the belt's left half, its mirror, then the tip (unique); the loops
at +27 and +130 deg, their mirrors, then the centre-back loop (unique). Buckle and buttons are unique.
Region tags (DOR_Region): belt 1, tip 2; loops 1, centre loop 2; buckle frame 1, prong 2; buttons 1.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_hardware.py -- [--save]
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = 0.001

# --- belt -----------------------------------------------------------------------------------------
BELT_DROP = 3.5 * MM     # belt top under the waistband top: room for the loops to fold over it
BELT_W, BELT_T = 13.5 * MM, 2.2 * MM       # [prelim: turnaround and photo 13-14 mm; thickness mine]
BELT_GAP = 1.1 * MM      # off the shorts (gate: >= 1 mm; the flat width dips 0.06 mm over the curve)
CHAMFER = 0.6 * MM       # the section's rounded corners [mine]
N_BELT = 96              # stations round the waist (about 7.5 mm apart)
NS = 360                 # dense samples on each half ring
# The tip, from where it rises off the belt under the buckle's far bar to its rounded point (x along the
# front, mm): (x, gap over the belt, thickness, width) [v1 shape, shortened to the smaller buckle].
TIP = ((+14, 0.15, 0.6, 13.3), (+11, 0.25, 1.4, 13.3), (+8, 0.4, 2.2, 13.3), (+3, 0.4, 2.2, 13.3),
       (-3, 0.4, 2.2, 13.3), (-9, 0.4, 2.2, 13.3), (-16, 0.4, 2.2, 13.3), (-24, 0.4, 2.2, 13.3),
       (-32, 0.4, 2.2, 13.3), (-40, 0.4, 2.2, 13.3), (-45, 0.4, 2.2, 12.4), (-49, 0.4, 2.2, 9.6),
       (-51.5, 0.4, 2.2, 6.0), (-53, 0.4, 2.2, 2.4))
TIP_FULL = 0.4 * MM + 2.2 * MM
# Buckle frame: a rounded rectangle of wire round the belt's front centre, over the tip. Outer 21 x 19 mm, so
# the opening (14.2 mm) clears the belt [prelim: photo about 20 x 18].
BUCKLE = dict(hx=9.3 * MM, hy=8.3 * MM, rc=3.0 * MM, a=1.2 * MM, b=0.9 * MM, sides=8, gap=0.5 * MM,
              corner_steps=4)
PRONG = dict(u0=-7.6 * MM, u1=7.6 * MM, w0=1.5 * MM, w1=0.9 * MM, t=1.2 * MM, gap=0.3 * MM)
# Around the waist: 0 back, 90 left, 180 front. Left loops; the right mirror them; the centre-back loop last.
LOOP_PSI_LEFT = (27, 130)
LOOP_W, LOOP_T, LOOP_GAP, LOOP_LIFT = 9 * MM, 1.5 * MM, 0.5 * MM, 0.35 * MM
OVER = BELT_GAP / MM + BELT_T / MM + LOOP_GAP / MM + LOOP_T / MM / 2     # mm off the shorts over the belt
# Loop centre line (mm): r off the shorts, v from the belt's centre line. It leaves the waistband 2 mm above
# the belt (1.5 mm under the waistband's top edge), folds over the belt's top edge, runs down its face and
# tucks flat under it.
LOOP_PATH = ((0.0, 8.75), (2.6, 8.5), (3.9, 7.7), (OVER, 6.6), (OVER, -6.6), (3.9, -8.9), (2.2, -10.5),
             (0.0, -13.5))

# --- buttons --------------------------------------------------------------------------------------
# On the placket at x = 0. The waistband button sits 3 mm under the buckle's lower edge (1.205) and 4 mm
# over the waistband seam (1.181); five fly buttons follow 33.4 mm apart down to 1.036, the turnaround's
# lowest. The turnaround's pitch: about 22 mm for the top pair, 33 mm below [read on an 8x crop; the user
# asked for its sixth button 2026-11-18].
BUTTON_Z = (1.1935, 1.1695, 1.1361, 1.1028, 1.0694, 1.036)
BUTTON = dict(r=8.5 * MM, sides=20, profile=((1.0, 0.9), (0.94, 1.55), (0.84, 1.7), (0.74, 1.45), (0.62, 1.75),
                                             (0.40, 2.25), (0.0, 2.45)))   # rim, groove, dome [mine]
LIFT = 0.25 * MM

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
shorts_obj = bpy.data.objects["DOR_Shorts"]
assert shorts_obj.get("dor_v2"), "build the v2 shorts first (create_dorothy_shorts.py)"
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
BV, BF = ml.world_mesh(body, triangles=True)
bvh = BVHTree.FromPolygons(BV, BF, all_triangles=True)
SV, SF = ml.world_mesh(shorts_obj)
s_any, _ = ml.tree_any(SV, SF)       # every split of every quad: the belt and the domes clear them all


def archive_v1(name):
    obj = bpy.data.objects.get(name)
    if obj is None or obj.get("dor_v2"):
        return False
    coll = bpy.data.collections.get("DOR_Garment_v1") or bpy.data.collections.new("DOR_Garment_v1")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    mw = obj.matrix_world.copy()
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    for m in [m for m in obj.modifiers if m.type == "ARMATURE"]:
        obj.modifiers.remove(m)
    obj.parent = None
    obj.matrix_world = mw
    obj.name = obj.data.name = "v1_" + name
    obj.hide_render = obj.hide_viewport = True
    return True


archived = [n for n in ("DOR_Belt", "DOR_BeltLoops", "DOR_Buckle", "DOR_Buttons") if archive_v1(n)]


def mirror(v):
    return Vector((-v.x, v.y, v.z))


def z_top(psi):
    """The shorts' waistband top (create_dorothy_shorts.py): 1.225 at the front, 1.235 at the back."""
    return 1.230 + 0.005 * math.cos(psi)


_axis = {}


def waist_axis(z):
    """Halfway between the shorts' front and back on the midline. The waistband slopes up to the back, so
    above the front's top this keeps the axis found 3 mm under it."""
    key = round(min(z, z_top(math.pi) - 3 * MM), 4)
    if key not in _axis:
        f, _ = ml.from_outside(s_any, Vector((0, 0, key)), Vector((0, 1, 0)))
        b, _ = ml.from_outside(s_any, Vector((0, 0, key)), Vector((0, -1, 0)))
        _axis[key] = 0.5 * (f.y + b.y)
    return Vector((0.0, _axis[key], z))


def shorts_r(psi, z):
    """Horizontal distance from the waist axis to the shorts' outer surface, the larger of the two sides."""
    a = waist_axis(z)
    out = 0.0
    for s in (1, -1):
        d = ml.pdir(s * psi)
        loc, _ = ml.from_outside(s_any, a, d)
        out = max(out, (loc - a).dot(d))
    return out


def z_belt_top(psi):
    return z_top(psi) - BELT_DROP


def z_belt_bottom(psi):
    return z_top(psi) - BELT_DROP - BELT_W


PS = np.linspace(0.0, math.pi, NS + 1)          # left half: back (0) .. front (pi)


def edge_ring(zfun):
    """Each edge of the belt follows the convex hull of the shorts at its height (both halves, mirrored into
    one symmetric hull), BELT_GAP outside."""
    pts = []
    for psi in PS:
        a = waist_axis(zfun(psi))
        for s in (1, -1):
            loc, _ = ml.from_outside(s_any, a, ml.pdir(s * psi))
            pts += [(loc.x, loc.y), (-loc.x, loc.y)]
    hull = ml.hull2d(pts)
    out = []
    for psi in PS:
        a, d = waist_axis(zfun(psi)), ml.pdir(psi)
        out.append(ml.ray_poly((a.x, a.y), (d.x, d.y), hull) + BELT_GAP)
    return np.array(out)


RT, RB = edge_ring(z_belt_top), edge_ring(z_belt_bottom)
pushes = []
for k, psi in enumerate(PS):
    d = ml.pdir(psi)
    T3 = waist_axis(z_belt_top(psi)) + d * RT[k]
    B3 = waist_axis(z_belt_bottom(psi)) + d * RB[k]
    need = 0.0
    for f in (0.2, 0.4, 0.6, 0.8):         # the width is straight: clear the shorts between the edges
        L = T3 + (B3 - T3) * f
        need = max(need, shorts_r(psi, L.z) + BELT_GAP - (L - waist_axis(L.z)).dot(d))
    RT[k] += need
    RB[k] += need
    pushes.append(need)

T_L = [waist_axis(z_belt_top(p)) + ml.pdir(p) * r for p, r in zip(PS, RT)]
B_L = [waist_axis(z_belt_bottom(p)) + ml.pdir(p) * r for p, r in zip(PS, RB)]
# Signed arc length sigma along the belt from the front centre: + toward the wearer's left (+x).
order = list(range(NS, -1, -1))                  # front .. back
TA = np.array([tuple(T_L[k]) for k in order])
BA = np.array([tuple(B_L[k]) for k in order])
SIG = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff((TA + BA) / 2, axis=0), axis=1))])
L_HALF = float(SIG[-1])


def lerp3(arr, s):
    return Vector([float(np.interp(s, SIG, arr[:, c])) for c in range(3)])


def frame(sig):
    """Belt at sigma: inner top and bottom corners, outward face normal n, width direction w (up), and t, the
    direction of increasing sigma. Negative sigma mirrors the left half."""
    s = min(abs(sig), L_HALF)
    T, B = lerp3(TA, s), lerp3(BA, s)
    e = 0.5 * MM
    s0, s1 = max(s - e, 0.0), min(s + e, L_HALF)
    t = ((lerp3(TA, s1) + lerp3(BA, s1)) - (lerp3(TA, s0) + lerp3(BA, s0))).normalized()
    w = (T - B).normalized()
    n = t.cross(w).normalized()
    a = waist_axis(T.z)
    if n.dot(Vector((T.x, T.y - a.y, 0.0))) < 0:
        n = -n
    if sig < 0:
        return mirror(T), mirror(B), mirror(n), mirror(w), -mirror(t)
    return T, B, n, w, t


def section(mid_in, n, w, width, thick):
    """A rounded-rectangle section: 8 points round it from the inner face (on mid_in), across w, out along n."""
    hw = width / 2
    ch = min(CHAMFER, 0.3 * thick, 0.3 * width)
    pts = ((-hw + ch, 0.0), (hw - ch, 0.0), (hw, ch), (hw, thick - ch), (hw - ch, thick), (-hw + ch, thick),
           (-hw, thick - ch), (-hw, ch))
    return [mid_in + w * a + n * b for a, b in pts], mid_in + n * (thick / 2)


def sweep(sections, caps=False):
    """Faces between consecutive sections (each 8 points and a centre), outward; caps close open ends."""
    V, F = [], []
    m = len(sections[0][0])
    for pts, _ in sections:
        V += pts
    for s in range(len(sections) - 1):
        cen = (sections[s][1] + sections[s + 1][1]) / 2
        for k in range(m):
            k1 = (k + 1) % m
            q = [s * m + k, s * m + k1, (s + 1) * m + k1, (s + 1) * m + k]
            F.append(ml.orient(V, q, sum((V[i] for i in q), Vector()) / 4 - cen))
    if caps:
        for s, inner in ((0, 1), (len(sections) - 1, len(sections) - 2)):
            F.append(ml.orient(V, [s * m + k for k in range(m)], sections[s][1] - sections[inner][1]))
    return V, F


# The belt's left half, from the front centre (sigma 0) to the back centre, then its mirror.
DS = L_HALF / (N_BELT // 2)
half = ml.Part()
hv, hf = sweep([section((T + B) / 2, n, w, (T - B).length, BELT_T)
                for T, B, n, w, t in (frame(k * DS) for k in range(N_BELT // 2 + 1))])
half.add(hv, hf, [1] * len(hf))
belt = ml.pair(half)
n_belt_left = len(hf)

# The tip, rising off the belt under the buckle's far bar and lying over it to its point.
sig_probe = np.linspace(-0.12, 0.12, 961)
x_probe = np.array([((frame(s)[0] + frame(s)[1]) / 2).x for s in sig_probe])


def sig_at_x(x):
    return float(np.interp(x, x_probe, sig_probe))


tip_secs = []
for x, gap, thick, width in TIP:
    T, B, n, w, t = frame(sig_at_x(x * MM))
    tip_secs.append(section((T + B) / 2 + n * (BELT_T + gap * MM), n, w, width * MM, thick * MM))
tv, tf = sweep(tip_secs, caps=True)
belt.add(tv, tf, [2] * len(tf))

# =============================================================================== buckle
buckle = ml.Part()
T0, B0, n0, w0, t0 = frame(0.0)
C0 = (T0 + B0) / 2 + n0 * (BELT_T + TIP_FULL + BUCKLE["gap"] + BUCKLE["b"])
hx, hy, rc = BUCKLE["hx"], BUCKLE["hy"], BUCKLE["rc"]
path = []
for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
    for step in range(BUCKLE["corner_steps"] + 1):
        a = math.radians(a0 + 90 * step / BUCKLE["corner_steps"])
        m = t0 * math.cos(a) + w0 * math.sin(a)
        path.append((C0 + t0 * (cx * (hx - rc)) + w0 * (cy * (hy - rc)) + m * rc, m))
ring_v, ring_f = [], []
S = BUCKLE["sides"]
for p, m in path:
    for i in range(S):
        th = math.tau * i / S
        ring_v.append(p + m * (BUCKLE["a"] * math.cos(th)) + n0 * (BUCKLE["b"] * math.sin(th)))
for j in range(len(path)):
    j1 = (j + 1) % len(path)
    mid = (path[j][0] + path[j1][0]) / 2
    for i in range(S):
        i1 = (i + 1) % S
        q = [j * S + i, j * S + i1, j1 * S + i1, j1 * S + i]
        ring_f.append(ml.orient(ring_v, q, sum((ring_v[v] for v in q), Vector()) / 4 - mid))
buckle.add(ring_v, ring_f, [1] * len(ring_f))
# Prong: pivots by the buckle-end bar (-x) and lies on the tip toward the far bar, inside the opening.
prong_secs = []
for u in (PRONG["u0"], 0.0, PRONG["u1"]):
    T, B, n, w, t = frame(u)
    f = (u - PRONG["u0"]) / (PRONG["u1"] - PRONG["u0"])
    width = PRONG["w0"] + (PRONG["w1"] - PRONG["w0"]) * f
    # the prong runs along the belt (t); its section spans w (its width) and n (its thickness)
    prong_secs.append(section((T + B) / 2 + n * (BELT_T + TIP_FULL + PRONG["gap"]), n, w, width, PRONG["t"]))
pv, pf = sweep(prong_secs, caps=True)
buckle.add(pv, pf, [2] * len(pf))


# =============================================================================== belt loops
def strip(stations):
    """A strap with a rectangular section and hard edges (each side face has its own vertices), capped. Each
    station holds the corners iP, iM (inner face, +side and -side), oP, oM (outer face), and the directions
    out, side and along."""
    faces = (("oP", "oM", "out", 1), ("iM", "iP", "out", -1), ("iP", "oP", "side", 1), ("oM", "iM", "side", -1))
    V, F, idx = [], [], {}
    for s, st in enumerate(stations):
        for f, (c0, c1, _, _) in enumerate(faces):
            for c in (c0, c1):
                idx[s, f, c] = len(V)
                V.append(st[c])
    n = len(stations)
    for s in range(n - 1):
        for f, (c0, c1, key, sign) in enumerate(faces):
            q = [idx[s, f, c0], idx[s, f, c1], idx[s + 1, f, c1], idx[s + 1, f, c0]]
            F.append(ml.orient(V, q, (stations[s][key] + stations[s + 1][key]) * sign))
    for s, sign in ((0, -1), (n - 1, 1)):
        st = stations[s]
        q = [len(V) + i for i in range(4)]
        V += [st["iP"], st["oP"], st["oM"], st["iM"]]
        F.append(ml.orient(V, q, st["along"] * sign))
    return V, F


def station(mid_in, n, side, along, thick, width):
    h = side * (width / 2)
    return dict(iP=mid_in + h, iM=mid_in - h, oP=mid_in + n * thick + h, oM=mid_in + n * thick - h,
                out=n, side=side, along=along)


def loop(deg, s):
    """The loop at |deg| on side s (+1 left, -1 right; 0 deg is the centre back). The right loop is built in
    the mirrored frame with its across-vector mirrored too, so its face k mirrors the left's face k."""
    k = int(round(abs(deg) / 180 * NS))
    sig = s * float(SIG[NS - k])
    T, B, n, w, t = frame(sig)
    side_vec = t * s
    ref = (T + B) / 2 - n * BELT_GAP
    pts = [ref + n * (r * MM) + w * (v * MM) for r, v in LOOP_PATH]
    ends = {}
    for e in (0, len(pts) - 1):      # the ends sit on the shorts themselves
        loc, nrm = ml.from_outside(s_any, pts[e] - n * 0.01, n, 0.03)
        ends[e] = (loc, nrm)
        pts[e] = loc + nrm * (LOOP_LIFT + LOOP_T / 2)
    mid_tau = (pts[4] - pts[3]).normalized()
    flip = -1.0 if side_vec.cross(mid_tau).dot(n) < 0 else 1.0
    sts = []
    for i, p in enumerate(pts):
        tau = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        m = side_vec.cross(tau).normalized() * flip
        sts.append(station(p - m * (LOOP_T / 2), m, side_vec, tau, LOOP_T, LOOP_W))
    for e, st in ((0, sts[0]), (len(pts) - 1, sts[-1])):
        loc, nrm = ends[e]
        low = min((st[c] - loc).dot(nrm) for c in ("iP", "iM", "oP", "oM"))
        for c in ("iP", "iM", "oP", "oM"):
            st[c] = st[c] + nrm * (LOOP_LIFT - low)
    return strip(sts), ((pts[3] + pts[4]) / 2)


loops = ml.Part()
loop_at = {}
for s in (1, -1):
    for deg in LOOP_PSI_LEFT:
        (lv, lf), c = loop(deg, s)
        loops.add(lv, lf, [1] * len(lf))
        loop_at[s * deg] = c
n_loops_left = len(loops.faces) // 2
(lv, lf), c = loop(0, 1)
loops.add(lv, lf, [2] * len(lf))
loop_at[0] = c

# =============================================================================== buttons
buttons = ml.Part()
button_at = []
for z in BUTTON_Z:
    loc, nrm = ml.from_outside(s_any, Vector((0, 0, z)), Vector((0, 1, 0)))
    bv, bf, hb, axis = ml.dome([s_any], loc, nrm, BUTTON["r"], BUTTON["sides"], BUTTON["profile"], lift=LIFT)
    buttons.add(bv, bf, [1] * len(bf))
    button_at.append((loc, hb))


# =============================================================================== objects and checks
def check_mirror(part, n_left, name):
    bad = []
    for f in range(n_left):
        a, b = ml.newell(part.verts, part.faces[f]), ml.newell(part.verts, part.faces[f + n_left])
        if a.length > 1e-14 and b.length > 1e-14 and Vector((-b.x, b.y, b.z)).dot(a) <= 0:
            bad.append(f)
    assert not bad, f"{name}: {len(bad)} right faces don't mirror the left (faces {bad[:12]})"


check_mirror(belt, n_belt_left, "belt")
check_mirror(loops, n_loops_left, "loops")
NEW = {"DOR_Belt": (belt, 50), "DOR_BeltLoops": (loops, None), "DOR_Buckle": (buckle, None),
       "DOR_Buttons": (buttons, 60)}
tris = {}
for name, (part, sharp) in NEW.items():
    obj, tris[name] = ml.make_object(name, part, "DOR_Garment", "DOR_Outfit", tag_attr="DOR_Region",
                                     sharp_angle=sharp)
    obj["dor_v2"] = True

OTHERS = ["DOR_Shorts", "DOR_ShortsLace", "DOR_Garters", "DOR_GarterHardware", "DOR_Stockings", "DOR_StockingBows",
          "DOR_Corset", "DOR_CorsetLace", "DOR_Vest", "DOR_VestBows", "DOR_Studs"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in list(NEW) + OTHERS if bpy.data.objects.get(n)}
own, pairs = ml.crossings({n: meshes[n] for n in NEW})
_, pairs2 = ml.crossings(meshes, against=[n for n in OTHERS if n in meshes])
pairs.update({k: v for k, v in pairs2.items() if k[0] in NEW})
any_trees = {n: ml.tree_any(*ml.world_mesh(bpy.data.objects[n]))[0] for n in ("DOR_Shorts", "DOR_Belt")}


def clear(name, onto):
    return ml.clearance(meshes[name][0], any_trees[onto])[0]


print("OUT v1 archived:", archived or "none (already)")
print(f"OUT tris {sum(tris.values())}: " + ", ".join(f"{k} {v}" for k, v in tris.items()))
print(f"OUT belt: half length {L_HALF * 1000:.0f} mm, station spacing {DS * 1000:.1f} mm, pushed off a bulge at "
      f"{sum(p > 0 for p in pushes)} of {len(pushes)} samples (max {max(pushes) / MM:.2f} mm); front centre z "
      f"top {T0.z:.4f} bottom {B0.z:.4f} centre {((T0 + B0) / 2).z:.4f}")
print("OUT loop centres:", {k: tuple(round(c, 3) for c in v) for k, v in loop_at.items()},
      f"tip point x {TIP[-1][0] / 1000:+.3f}")
print("OUT buttons z:", [round(c.z, 4) for c, _ in button_at], "base above the placket mm:",
      [round(h / MM, 2) for _, h in button_at])
print(f"OUT self crossings {own}; pairs {pairs or 'none'}")
print(f"OUT clearance mm: belt-shorts {clear('DOR_Belt', 'DOR_Shorts'):.2f}, loops-shorts "
      f"{clear('DOR_BeltLoops', 'DOR_Shorts'):.2f}, loops-belt {clear('DOR_BeltLoops', 'DOR_Belt'):.2f}, buckle-belt "
      f"{clear('DOR_Buckle', 'DOR_Belt'):.2f}, buttons-shorts {clear('DOR_Buttons', 'DOR_Shorts'):.2f}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
