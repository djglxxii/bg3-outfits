"""Y2K Street Outfit, sunglasses and waist chain, stage 3: the model (projects/y2k/review/stage1-plan.md §26, §27).

Objects (collection Y2K_AccessoriesItem):
  Y2K_GlassesFrame  wire rims, bridge, end pieces, arms, nose pads: a mirrored pair, left first (region tags below)
  Y2K_GlassesLenses the two lenses, a pair, each a front and a back sheet (the back one turned to face the eye)
  Y2K_WaistChain    a closed two-strand rope chain, whole (its twist doesn't mirror)

One pair of glasses is worn by the 31 female heads that take HUM_F's fit, so the fit is read off all of them:
tools/measure_y2k_heads.py caches their depth maps, and this script reports how every part stands on them.
Lengths are the sheet's at 0.206 mm a pixel in the face tile unless marked [heads] (fitted to the 31 heads) or [mine].

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/create_y2k_accessories.py -- [--save] [--save-as=<blend>] [--name=value of a constant]

On another body (tools/refit_y2k.py, 2026-12-15): --body=HUM_FS --chain-only rebuilds only the chain, on that body and its
carried waistband, with the same strand, pitch and rise, so its links keep their size and it grows longer; the glasses
are left as they are. --second=<glTF> also keeps the chain over a second body that wears the same mesh (strong tieflings'
TIF_FS, whose lower spine stands outside the human back), where that body is within SECOND_NEAR of the first.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
MM = 0.001
num = lambda k, d: float(OPT.get(k, d))   # noqa: E731
COLL, MAT, ATTR = "Y2K_AccessoriesItem", "Y2K_Accessories", "Y2K_Region"
BODY = OPT.get("body", "HUM_F")
CHAIN_ONLY = "--chain-only" in ARGS
REPORT = ROOT / "projects/y2k-accessories/review" / ("stage3-model.json" if BODY == "HUM_F" else f"stage3-model-{BODY.lower()}.json")
SECOND_NEAR = 0.020                  # --second: its skin counts only this near the body's own; the tail's root stands further out [mine]
HEADS = ROOT / OPT.get("heads", "reference/game/workbench/build-y2k-accessories/heads.npz")   # --heads=<npz>: report on another set
TAGS = dict(rim=80, bridge=81, end=82, knob=83, arm=84, tip=85, padarm=86, pad=87, lens=90, lens_back=91, chain=95)

# ------------------------------------------------------------------------------------------------ glasses: numbers
EYE_Z = 1.7174                       # the median pupil's height [heads]
LZ = EYE_Z - 9.0 * MM                # lens centre under it [sheet: 45 px]
LX = num("lx", 35.0) * MM             # lens centre from the middle [sheet 34.5; half a millimetre out, the rims' lower inner sides cut fewer noses: heads]
HW, HH, POWER = 25.1 * MM, 16.1 * MM, 2.12      # half width and height of the wire's middle line; superellipse power [sheet, mine]
PLANE = num("plane", 98.5) * MM      # the lens centre's y: 3.8 mm nearer than the test, whose plane was set at the eyes [heads]
WRAP, TILT, BASE = math.radians(num("wrap", 9)), math.radians(num("tilt", 8)), 88 * MM     # wrap round the face, lean (top forward), base curve [mine; the wrap frees the nose: heads]
WIRE = 0.85 * MM                     # rim and bridge wire radius [sheet: 8-9 px across]
LENS_T, SEAT = 1.0 * MM, 0.30 * MM   # lens thickness; how far inside the wire's middle its edge ends [mine]: a lens sits in a groove, and the 0.05 mm gap
                                      # drawn first showed as a light line of skin all round (stage 6)
HINGE = Vector((LX + 31.8 * MM, PLANE - 8.0 * MM, LZ + 3.9 * MM))            # the second knob's middle [sheet, end piece 19 px over the lens centre]
BRIDGE_Y, BRIDGE_Z = num("bridge", 101.2) * MM, EYE_Z - 2.0 * MM  # the arch's middle [heads: clear of 90% of the ridges; with pads, real frames stand 2-4 mm off too]
PAD = Vector((8.6 * MM, num("pad", 95.2) * MM, EYE_Z - 11.0 * MM))               # the pad's middle [heads]
PAD_N = Vector((.81, .51, .28)).normalized()                      # the nose's side on the median head
# the arm, (x, y, z over the eye line) in mm [heads: over the ear's root, 4-10 mm between ear and skull, down behind it]
ARM = [(68.6, 78, -3.6), (70.8, 60, -1.0), (73.7, 25, 4.6), (75.5, 6, 7.9), (76.4, -4, 9.6), (76.7, -10, 9.7), (76.3, -15, 7.6), (75.7, -18.4, 3.4),
       (75.0, -20.6, -2.0), (74.2, -22.4, -8.5)]
ARM_R, TIP_R = 0.75 * MM, 1.15 * MM  # wire, and the sleeve on its end [mine]

# ------------------------------------------------------------------------------------------------ chain: numbers
STRAND = num("strand", 0.80) * MM    # strand radius: two strands make 3.2 mm [sheet: about 3 mm]
PITCH = num("pitch", 8.0) * MM       # one full twist of the two strands; the sheet's diagonals repeat every 4-6 mm
RINGS = int(num("rings", 8))         # rings per twist
CHAIN_GAP = 0.15 * MM                # least gap to the skin [mine]
RISE = dict(front=30 * MM, side=47 * MM, back=42 * MM)            # over the waistband's top [sheet: 30 front, 45-54 sides]
SMOOTH = num("smooth", 16) * MM      # the curve is smoothed over this along its length, so it doesn't follow the body's facets [mine]


def superellipse(t, a, b):
    c, s = math.cos(t), math.sin(t)
    return math.copysign(abs(c) ** (2 / POWER), c) * a, math.copysign(abs(s) ** (2 / POWER), s) * b


def lens_point(u, w, sx=1):
    """A point of the lens's middle surface: u outward and w up from the lens centre."""
    y = -(u * u + w * w) / (2 * BASE) - u * math.tan(WRAP) + w * math.tan(TILT)
    return Vector((sx * (LX + u), PLANE + y, LZ + w))


def lens_normal(u, w):
    e = 1e-5
    n = (lens_point(u + e, w) - lens_point(u - e, w)).cross(lens_point(u, w + e) - lens_point(u, w - e)).normalized()
    return n if n.y > 0 else -n


def resample(pts, n, closed=False):
    P = np.array([tuple(p) for p in pts] + ([tuple(pts[0])] if closed else []))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    q = np.linspace(0, s[-1], n + (1 if closed else 0))[:n]
    return [Vector(p) for p in np.stack([np.interp(q, s, P[:, k]) for k in range(3)], 1)]


def spline(pts, n):
    """A smooth open curve through the points (centripetal Catmull-Rom), n samples at even arc length."""
    P = [2 * pts[0] - pts[1]] + list(pts) + [2 * pts[-1] - pts[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
        t1 = math.sqrt((b - a).length)
        t2 = t1 + math.sqrt((c - b).length)
        t3 = t2 + math.sqrt((d - c).length)
        for k in range(32):
            t = t1 + (t2 - t1) * k / 32
            A1 = a * ((t1 - t) / t1) + b * (t / t1)
            A2 = b * ((t2 - t) / (t2 - t1)) + c * ((t - t1) / (t2 - t1))
            A3 = c * ((t3 - t) / (t3 - t2)) + d * ((t - t2) / (t3 - t2))
            B1 = A1 * ((t2 - t) / t2) + A2 * (t / t2)
            B2 = A2 * ((t3 - t) / (t3 - t1)) + A3 * ((t - t1) / (t3 - t1))
            out.append(B1 * ((t2 - t) / (t2 - t1)) + B2 * ((t - t1) / (t2 - t1)))
    out.append(P[-2])
    return resample(out, n)


def frames(path, closed, up=None):
    """Tangent, normal and binormal at each station, transported without twist; a closed path's leftover turn is spread out."""
    n = len(path)
    T = [(path[(i + 1) % n] - path[i - 1]).normalized() if closed or 0 < i < n - 1
         else (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized() for i in range(n)]
    a = up.copy() if up is not None else T[0].orthogonal()
    out = []
    for i in range(n):
        a = (a - T[i] * a.dot(T[i])).normalized()
        out.append((T[i], a.copy(), T[i].cross(a)))
    if closed:
        b = (a - T[0] * a.dot(T[0])).normalized()
        turn = math.atan2(b.dot(out[0][2]), b.dot(out[0][1]))
        for i, (t, p, q) in enumerate(out):
            w = -turn * i / n
            out[i] = (t, p * math.cos(w) + q * math.sin(w), q * math.cos(w) - p * math.sin(w))
    return out


def pipe(path, radii, sides, closed=False, up=None, caps=(True, True), section=None, spin=None):
    """A tube along path. radii: one per station or one for all. section(k) -> (a, b) multipliers for a section that isn't a
    circle; spin(i): its turn at station i. Returns verts, faces."""
    n = len(path)
    r = [radii] * n if isinstance(radii, float) else list(radii)
    V, F = [], []
    for i, (t, p, q) in enumerate(frames(path, closed, up)):
        w = spin(i) if spin else 0.0
        p, q = p * math.cos(w) + q * math.sin(w), q * math.cos(w) - p * math.sin(w)
        for k in range(sides):
            a, b = section(k) if section else (math.cos(math.tau * k / sides), math.sin(math.tau * k / sides))
            V.append(path[i] + (p * a + q * b) * r[i])
    for i in range(n if closed else n - 1):
        for k in range(sides):
            k1 = (k + 1) % sides
            j = (i + 1) % n
            F.append((i * sides + k, i * sides + k1, j * sides + k1, j * sides + k))
    if not closed:
        for end, i in ((0, 0), (1, n - 1)):
            if not caps[end]:
                continue
            t = (path[1] - path[0]).normalized() if end == 0 else (path[-1] - path[-2]).normalized()
            V.append(path[i] + t * (r[i] * (.45 if end else -.45)))
            for k in range(sides):
                f = (i * sides + k, i * sides + (k + 1) % sides, len(V) - 1)
                F.append(f if end else f[::-1])
    return V, F


def oriented(V, F):
    """Faces of a closed or tube-like part turned outward: the part's own signed volume says which way they face."""
    vol = 0.0
    for f in F:
        for k in range(1, len(f) - 1):
            vol += V[f[0]].dot(V[f[k]].cross(V[f[k + 1]]))
    return F if vol > 0 else [tuple(reversed(f)) for f in F]


def add(part, VF, tag, closed_volume=True):
    V, F = VF
    part.add(V, oriented([v - V[0] for v in V], F) if closed_volume else F, [TAGS[tag]] * len(F))


# ------------------------------------------------------------------------------------------------ glasses: the left half
frame = ml.Part()
pieces = {}                                       # each joint's two pieces overlap on purpose: kept apart for the crossing check


def piece(name, VF, tag):
    pieces[name] = (VF[0], oriented([v - VF[0][0] for v in VF[0]], VF[1]))
    frame.add(pieces[name][0], pieces[name][1], [TAGS[tag]] * len(VF[1]))


N_RIM = 72
rim = resample([lens_point(*superellipse(math.tau * k / 720, HW, HH)) for k in range(720)], N_RIM, True)
# every ring's first vertex points at the lens's middle, so the lens's edge meets a straight row of vertices
piece("rim", pipe(rim, WIRE, 10, True, up=(lens_point(0, 0) - rim[0]).normalized()), "rim")

# the bridge: from the rim's upper inner side, forward and over the nose, its middle on x = 0 (open there; the pair is welded)
w_b = 6.0 * MM
u_b = -HW * (1 - (w_b / HH) ** POWER) ** (1 / POWER)
b0 = lens_point(u_b, w_b)
half = [Vector((b0.x * f, BRIDGE_Y + (b0.y - BRIDGE_Y) * f * f, BRIDGE_Z + (b0.z - BRIDGE_Z) * f * f)) for f in np.linspace(1.04, 0, 13)]      # one plain arch
half[-1].x = 0.0
Vb, Fb = pipe(half, .80 * MM, 10, up=Vector((0, 0, 1)), caps=(True, False))
ring = range(12 * 10, 13 * 10)
for i in ring:
    Vb[i].x = 0.0
pieces["bridge"] = (Vb, Fb if (Vb[Fb[0][0]] - half[0]).dot(ml.newell(Vb, Fb[0])) > 0 else [tuple(reversed(f)) for f in Fb])
frame.add(*pieces["bridge"], [TAGS["bridge"]] * len(Fb))
# the solder joint round the bridge's end
arch = lambda f: Vector((b0.x * f, BRIDGE_Y + (b0.y - BRIDGE_Y) * f * f, BRIDGE_Z + (b0.z - BRIDGE_Z) * f * f))   # noqa: E731
piece("joint", pipe([arch(f) for f in (.99, .945, .89, .83, .775)], [.80 * MM, 1.06 * MM, 1.12 * MM, 1.0 * MM, .83 * MM], 10), "bridge")

# the end piece: a knob on the rim, a neck and a second knob, where the arm starts [sheet: two bright knobs, 5.6 mm from rim to the second]
w_e = HINGE.z - LZ - .3 * MM
u_e = HW * (1 - (w_e / HH) ** POWER) ** (1 / POWER)
e0 = lens_point(u_e, w_e)
axis = (HINGE - e0)
L = axis.length
axis.normalize()
prof = [(-.2, .9), (.35, 1.25), (.9, 1.45), (1.9, 1.5), (2.5, 1.35), (2.85, .95), (3.2, .78), (3.9, .78), (4.2, 1.0), (4.6, 1.4), (5.3, 1.62), (6.1, 1.68), (6.9, 1.6), (7.5, 1.3), (7.9, .75)]
scale = L / (6.1 * MM)
piece("end", pipe([e0 + axis * (d * MM * scale) for d, _ in prof], [r * MM for _, r in prof], 14, up=Vector((0, 0, 1))), "knob")

# the arm, and the sleeve on its end
arm_pts = [HINGE + Vector((.25 * MM, -.6 * MM, 0))] + [Vector((x * MM, y * MM, EYE_Z + z * MM)) for x, y, z in ARM]
arm = spline(arm_pts, 64)
s = np.concatenate([[0], np.cumsum([(arm[i + 1] - arm[i]).length for i in range(len(arm) - 1)])])
start = s[-1] - 34 * MM                                             # the sleeve's length [mine]
radii = [ARM_R + (TIP_R - ARM_R) * ml.smoothstep(start - .6 * MM, start + .6 * MM, float(x)) for x in s]
radii[-1], radii[-2] = TIP_R * .55, TIP_R * .9
V, F = pipe(arm, radii, 10, up=Vector((0, 0, 1)))
pieces["arm"] = (V, oriented([v - V[0] for v in V], F))
tags = []
for f in pieces["arm"][1]:
    ring_i = min(i // 10 for i in f if i < len(arm) * 10) if any(i < len(arm) * 10 for i in f) else 0
    tags.append(TAGS["tip"] if s[min(ring_i, len(s) - 1)] > start - 1e-9 and ring_i > 2 else TAGS["arm"])
frame.add(*pieces["arm"], tags)

# the nose pad on its wire
p0 = lens_point(-HW * .985, -1.2 * MM)
back = PAD + PAD_N * .9 * MM + Vector((.6 * MM, -.4 * MM, 0))
piece("padarm", pipe(spline([p0 + Vector((.1 * MM, -.5 * MM, 0)), p0 + Vector((.5 * MM, -2.2 * MM, -.2 * MM)), p0.lerp(back, .6) + Vector((.9 * MM, -1.0 * MM, 0)), back], 14), .42 * MM, 8), "padarm")
up_ = (Vector((0, 0, 1)) - PAD_N * PAD_N.z).normalized()
side_ = PAD_N.cross(up_)
NP, MP = 16, 8
Vp, Fp = [PAD - PAD_N * .75 * MM], []
for m in range(1, MP):
    a = math.pi * m / MP
    for k in range(NP):
        t = math.tau * k / NP
        h = 4.3 * (1 + .12 * math.sin(t)) if math.sin(t) > 0 else 4.3
        Vp.append(PAD - PAD_N * (.75 * math.cos(a) * MM) + (side_ * (2.35 * math.cos(t)) + up_ * (h * math.sin(t))) * (math.sin(a) ** .75 * MM))
Vp.append(PAD + PAD_N * .75 * MM)
Fp = [(0, 1 + k, 1 + (k + 1) % NP) for k in range(NP)]
for m in range(MP - 2):
    Fp += [(1 + m * NP + k, 1 + (m + 1) * NP + k, 1 + (m + 1) * NP + (k + 1) % NP, 1 + m * NP + (k + 1) % NP) for k in range(NP)]
Fp += [(1 + (MP - 2) * NP + k, len(Vp) - 1, 1 + (MP - 2) * NP + (k + 1) % NP) for k in range(NP)]
piece("pad", (Vp, Fp), "pad")

# ------------------------------------------------------------------------------------------------ the left lens
lens = ml.Part()
R, S = 4, N_RIM // 2
edge = []
for i in range(0, N_RIM, 2):                                        # square to the wire, not toward the lens's middle
    c, t = rim[i], (rim[(i + 1) % N_RIM] - rim[i - 1]).normalized()
    inward = lens_normal(c.x - LX, c.z - LZ).cross(t).normalized()
    inward = inward if inward.dot(lens_point(0, 0) - c) > 0 else -inward
    edge.append(c + inward * SEAT)
V = [lens_point(0, 0)]
for r in range(1, R + 1):
    f = r / R
    for k in range(S):
        u, w = (edge[k].x - LX) * f, (edge[k].z - LZ) * f
        V.append(lens_point(u, w))
F = [(0, 1 + k, 1 + (k + 1) % S) for k in range(S)]
F += [(1 + (r - 1) * S + k, 1 + r * S + k, 1 + r * S + (k + 1) % S, 1 + (r - 1) * S + (k + 1) % S) for r in range(1, R) for k in range(S)]
N = [lens_normal(v.x - LX, v.z - LZ) for v in V]
F = [f if ml.newell(V, f).y > 0 else tuple(reversed(f)) for f in F]
half_t = LENS_T / 2
lens.add([v + n * half_t * (1 - .6 * (i >= len(V) - S)) for i, (v, n) in enumerate(zip(V, N))], F, [TAGS["lens"]] * len(F))
lens.add([v - n * half_t * (1 - .6 * (i >= len(V) - S)) for i, (v, n) in enumerate(zip(V, N))], [tuple(reversed(f)) for f in F], [TAGS["lens_back"]] * len(F))

# ------------------------------------------------------------------------------------------------ the chain's line
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body)
BT = ml.tree(BV, BF)
BT2 = None
if "second" in OPT:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(Path(OPT["second"]).resolve()))
    sec = next(o for o in bpy.data.objects if o not in before and o.type == "MESH" and "_LOD" not in o.name)
    BT2 = ml.tree(*ml.world_mesh(sec))
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
wb = np.array([bpy.data.objects["Y2K_Waistband"].matrix_world @ v.co for v in bpy.data.objects["Y2K_Waistband"].data.vertices])
CY = .005
wang = np.arctan2(wb[:, 1] - CY, wb[:, 0])
NA = 720
th = np.linspace(0, math.tau, NA, endpoint=False)                   # 0 = the body's left, pi/2 = front
top = np.array([wb[np.abs((wang - a + math.pi) % math.tau - math.pi) < .05, 2].max() for a in th])
sn = np.sin(th)
f_front, f_back = np.clip(sn, 0, 1), np.clip(-sn, 0, 1)
rise = RISE["side"] + (RISE["front"] - RISE["side"]) * f_front ** 1.5 + (RISE["back"] - RISE["side"]) * f_back ** 1.5
# a few harmonics of the angle from the front: smooth all round and the same on both sides
psi = th - math.pi / 2
A = np.stack([np.cos(k * psi) for k in range(int(num("harmonics", 4)))], 1)
height = A @ np.linalg.lstsq(A, top + rise, rcond=None)[0]


def body_radius(a, z):
    """The skin's distance from the middle line at this angle, the largest within 1.5 mm of this height (the chain's own thickness)."""
    best = 0.0
    d = Vector((math.cos(a), math.sin(a), 0))
    for dz in (-1.5 * MM, 0, 1.5 * MM):
        o = Vector((0, CY, z + dz))
        hit = BT.ray_cast(o + d * .25, -d, .25)[0]
        if hit is not None:
            best = max(best, (hit - o).length)
            if BT2 is not None:
                hit2 = BT2.ray_cast(o + d * .25, -d, .25)[0]
                if hit2 is not None and 0 < (hit2 - o).length - (hit - o).length < SECOND_NEAR:
                    best = max(best, (hit2 - o).length)
    return best


rad = np.array([body_radius(a, z) for a, z in zip(th, height)])
rad = np.maximum(rad, rad[(NA // 2 - np.arange(NA)) % NA])          # the same on both sides: the larger


def taut_line(r):
    """The convex line round the radii r: a taut chain bridges hollows and never bends inward."""
    hull = [np.array(h) for h in ml.hull2d([(x * math.cos(a), x * math.sin(a)) for x, a in zip(r, th)])]
    out = np.zeros(NA)
    for p, e in zip(hull, [k - h for h, k in zip(hull, hull[1:] + hull[:1])]):
        den = np.cos(th) * e[1] - np.sin(th) * e[0]
        ok = np.abs(den) > 1e-12
        s = np.where(ok, (p[0] * e[1] - p[1] * e[0]) / np.where(ok, den, 1), -1)
        u = np.where(ok, (p[0] * np.sin(th) - p[1] * np.cos(th)) / np.where(ok, den, 1), -1)
        out = np.where((s > 0) & (u >= -1e-9) & (u <= 1 + 1e-9), np.maximum(out, s), out)
    return out


taut = taut_line(rad)
print("OUT taut chain over the skin (mm): at most %.1f at %d degrees from the front" % ((taut - rad).max() * 1000, abs(math.degrees(psi[(taut - rad).argmax()]))))
loose = np.minimum(taut, rad + 6.0 * MM)                            # at most 6 mm off the skin [mine]; HUM_F's spine takes 4.5

ring_pts = np.stack([loose * np.cos(th), loose * np.sin(th)], 1)
STEP = np.linalg.norm(np.roll(ring_pts, -1, 0) - ring_pts, axis=1).mean()      # arc length between the ring's angles


def smooth_ring(r, sigma):
    """Gaussian round the ring, sigma in metres of its arc length."""
    n = int(4 * sigma / STEP)
    w = np.exp(-.5 * (np.arange(-n, n + 1) * STEP / sigma) ** 2)
    return np.convolve(np.concatenate([r[-n:], r, r[:n]]), w / w.sum(), "valid")


need = 2 * STRAND + CHAIN_GAP
line = smooth_ring(loose, SMOOTH)
for _ in range(60):                                                 # lift where it would cut the skin, smoothly, until it clears everywhere
    lack = rad + need - line
    if lack.max() < 1e-6:
        break
    line = line + smooth_ring(np.clip(lack, 0, None), SMOOTH) * 1.4
line = smooth_ring(taut_line(line), SMOOTH / 2)                     # no inward bend left anywhere
line = line + max(0.0, float((rad + need - line).max()))
path = [Vector((r * math.cos(a), CY + r * math.sin(a), z)) for a, r, z in zip(th, line, height)]
length = sum((path[i] - path[i - 1]).length for i in range(NA))
turns = round(length / PITCH)
n_ring = turns * RINGS
path = resample(path, n_ring, True)
SECT8 = [(2, 0), (1.45, .86), (0, .40), (-1.45, .86), (-2, 0), (-1.45, -.86), (0, -.40), (1.45, -.86)]
SECT12 = [(2, 0), (1.72, .70), (1.0, .98), (0, .42), (-1.0, .98), (-1.72, .70), (-2, 0), (-1.72, -.70), (-1.0, -.98), (0, -.42), (1.0, -.98), (1.72, -.70)]
SECT = SECT8 if OPT.get("sides") == "8" else SECT12
V, F = pipe(path, STRAND, len(SECT), True, up=Vector((0, 0, 1)), section=lambda k: SECT[k], spin=lambda i: math.tau * i / RINGS)
chain = ml.Part()
chain.add(V, F, [TAGS["chain"]] * len(F))
c0 = sum((V[k] for k in range(len(SECT))), Vector()) / len(SECT)
if ml.newell(V, F[0]).dot(sum((V[i] for i in F[0]), Vector()) / 4 - c0) < 0:
    chain.faces = [tuple(reversed(f)) for f in chain.faces]
# a quad is drawn as two triangles, split from its first corner to its third: on a twisted tube one diagonal lies on the surface (0.02 mm)
# and the other cuts 0.23 mm into the strand's crown [measured], so the faces start at the corner that gives the first
chain.faces = [f[1:] + f[:1] for f in chain.faces]

# ------------------------------------------------------------------------------------------------ objects
made = {}
for name, part, weld in (("Y2K_GlassesFrame", ml.pair(frame), True), ("Y2K_GlassesLenses", ml.pair(lens), False), ("Y2K_WaistChain", chain, False)):
    if CHAIN_ONLY and name != "Y2K_WaistChain":
        continue
    if weld:                                                        # the bridge's two halves meet at x = 0
        n = len(frame.verts)
        same = {n + i: i for i, v in enumerate(frame.verts) if abs(v.x) < 1e-9}
        part.faces = [tuple(same.get(i, i) for i in f) for f in part.faces]
        ml.tidy(part)
    made[name] = ml.make_object(name, part, COLL, MAT, tag_attr=ATTR)
print("OUT triangles", {k: n for k, (_, n) in made.items()}, "total", sum(n for _, n in made.values()))

# ------------------------------------------------------------------------------------------------ checks
report = {"triangles": {k: n for k, (_, n) in made.items()}, "chain": {"length_mm": round(length * 1000, 1), "turns": turns, "rings": n_ring}}
P = np.array([tuple(p) for p in path])
T = np.roll(P, -1, 0) - P
step = np.linalg.norm(T, axis=1)
T /= step[:, None]
turn = np.degrees(np.arccos(np.clip((T * np.roll(T, 1, 0)).sum(1), -1, 1))) / (step * 1000)   # degrees a mm: the kinks
gap = np.array([(p - BT.find_nearest(p)[0]).length for p in path]) * 1000 - 2 * STRAND * 1000
print("OUT chain: %.0f mm, %d twists, gap to the skin %.2f..%.2f mm (median %.2f), bend at most %.2f degrees a mm (median %.2f), z %.4f..%.4f, over the waistband %.1f..%.1f mm"
      % (length * 1000, turns, gap.min(), gap.max(), np.median(gap), turn.max(), np.median(turn), P[:, 2].min(), P[:, 2].max(), (height - top).min() * 1000, (height - top).max() * 1000))
rp = np.degrees(np.abs(np.arctan2(P[:, 0], P[:, 1] - CY)))
at = lambda d: int(np.abs(rp - d).argmin())    # noqa: E731
print("OUT chain by angle from the front (deg: over waistband, gap to skin, bend): " + "; ".join("%d: %.0f %.1f %.2f" % (d, 1000 * np.interp(math.pi / 2 + math.radians(d), th, height - top),
      gap[at(d)], turn[at(d)]) for d in range(0, 181, 15)))
report["chain"].update(gap_mm=[round(float(gap.min()), 2), round(float(np.median(gap)), 2), round(float(gap.max()), 2)], bend_deg_per_mm=round(float(turn.max()), 3))
if CHAIN_ONLY:
    chain_obj = made["Y2K_WaistChain"][0]
    others = {o.name: ml.world_mesh(o, True) for c in ("Y2K_TeeItem", "Y2K_JeansItem") if c in bpy.data.collections
              for o in bpy.data.collections[c].objects}
    _, vs = ml.crossings({"Y2K_WaistChain": ml.world_mesh(chain_obj, True), **others}, against=["Y2K_WaistChain"])
    print("OUT chain against the clothes", {f"{a}-{b}": n for (a, b), n in vs.items()})
    report["crossings"] = {f"{a}-{b}": n for (a, b), n in vs.items()}
    if "--save" in ARGS:
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
    raise SystemExit(0)
meshes = {k: ml.world_mesh(o, True) for k, (o, _) in made.items()}
own, pairs = ml.crossings(meshes)
print("OUT crossings own", own, "between", pairs)
ts = lambda VF: (VF[0], [t for f in VF[1] for t in ([tuple(f)] if len(f) == 3 else [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)])])   # noqa: E731
pown, ppairs = ml.crossings({k: ts(v) for k, v in pieces.items()})
lv, lf = ts((lens.verts, lens.faces))
_, vs_lens = ml.crossings({"lens": (lv, lf), **{k: ts(v) for k, v in pieces.items()}}, against=["lens"])
print("OUT parts against the lens", {a: n for (a, b), n in vs_lens.items()})
print("OUT the frame's parts (left half): own", {k: v for k, v in pown.items() if v}, "joints", {f"{a}-{b}": n for (a, b), n in ppairs.items()})
report["crossings"] = {"own": own, "between": {f"{a}-{b}": n for (a, b), n in pairs.items()}, "joints": {f"{a}-{b}": n for (a, b), n in ppairs.items()}}

# how everything stands on the 31 heads (mm): positive = in front of or outside the skin
H = np.load(HEADS)
HX, HZ, SKY, LASH = H["X"], H["Z"], np.fmax(H["skin"], H["skin"][:, :, ::-1]), np.fmax(H["lash"], H["lash"][:, :, ::-1])
SIDE = np.fmax(H["side"], H["sideR"])


def depth(D, x, z):
    i, j = np.abs(HZ - z).argmin(), np.abs(HX - x).argmin()
    return D[:, i, j]


def stand(D, pts, r):
    """For every head, the least distance in y between a part's back (its centre line minus its radius) and the surface in front of which it stands."""
    g = np.array([p.y - r - depth(D, p.x, p.z) for p in pts]) * 1000
    return np.nanmin(g, 0)


q = lambda a: "min %.1f  p10 %.1f  p25 %.1f  median %.1f  p75 %.1f  max %.1f" % tuple(np.nanpercentile(a, (0, 10, 25, 50, 75, 100)))   # noqa: E731
lens_pts = [lens_point((e.x - LX) * f, (e.z - LZ) * f) for e in edge for f in (.3, .6, .85, 1)]
rep = {"rim over skin": stand(SKY, rim, WIRE), "rim over lashes": stand(LASH, rim, WIRE), "lens over skin": stand(SKY, lens_pts, LENS_T / 2), "lens over lashes": stand(LASH, lens_pts, LENS_T / 2),
       "bridge middle over ridge": stand(SKY, [half[-1]], .80 * MM)}
pad_in = PAD - PAD_N * .75 * MM
rep["pad's inner face over skin (along its normal)"] = (pad_in.y - depth(SKY, pad_in.x, pad_in.z)) * 1000 * PAD_N.y
arm_g = []
for p in arm:
    if p.y < .07:
        i, j = np.abs(H["SZ"] - p.z).argmin(), np.abs(H["SY"] - p.y).argmin()
        arm_g.append((p.x - ARM_R - SIDE[:, i, j]) * 1000)
rep["arm over the head's side (y < 70 mm)"] = np.nanmin(np.array(arm_g), 0)
ear_g = []
for k, p in enumerate(arm):
    if p.y < .012:
        i, j = np.abs(H["SZ"] - p.z).argmin(), np.abs(H["SY"] - p.y).argmin()
        ear_g.append((H["earin"][:, i, j] - p.x - radii[k]) * 1000)
rep["ear's inner side outside the arm"] = np.nanmin(np.array(ear_g), 0)
print("OUT arm over the head's side by station, median (mm): " + " ".join("y%.0f:%.1f" % (p.y * 1000, np.nanmedian(g)) for p, g in zip([p for p in arm if p.y < .07], arm_g))[:900])
for k, v in rep.items():
    print("OUT %-48s %s" % (k, q(v)))
    report.setdefault("heads", {})[k] = [round(float(x), 2) for x in np.nanpercentile(v, (0, 10, 25, 50, 75, 100))]
worst = {k: [str(H["names"][i]) for i in np.argsort(v)[:3]] for k, v in rep.items()}
if "--per-head" in ARGS:      # each head's least standing-off among the front parts (rim, lens, bridge, pad), and the arm's
    front = np.nanmin(np.array([rep[k] for k in ("rim over skin", "lens over skin", "bridge middle over ridge",
                                                 "pad's inner face over skin (along its normal)")]), 0)
    for i in np.argsort(front):
        print("OUT head %-16s front parts %6.1f  arm %6.1f" % (H["names"][i], front[i], rep["arm over the head's side (y < 70 mm)"][i]))
print("OUT tightest heads", worst)
if "--save" in ARGS:
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
if "save-as" in OPT:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(OPT["save-as"]).resolve()), copy=True)
