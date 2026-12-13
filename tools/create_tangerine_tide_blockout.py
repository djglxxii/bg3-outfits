"""Tangerine Tide Outfit, reference-pack step 6: a rough, throwaway block-out from the stations in
projects/tangerine-tide/reference/pack/pieces.json (version 4). Plain shells, not the garment: the skirt will be drafted
in Marvelous Designer and the tee cut from an existing mesh. Modelled on tools/create_gladiatrix_blockout.py.

  tools/bin/blender.cmd --background reference/game/workbench/tangerine-tide.blend
      --python tools/create_tangerine_tide_blockout.py -- [--blk-save=1] [--blk-flare=<mm>]
      [--python tools/refpack_clay.py -- --clay-pack=projects/tangerine-tide/reference/pack ...]

Pieces (BLK_): Tee, Skirt, Ring_L_Upper/_L_Lower/_R_Upper/_R_Lower, Boot_L, Boot_R. Each is built as its own object and
then placed. Hanging cloth stands on the tape-measure line (the convex hull of the body's slice at each height); below
its fullest point it hangs straight down (a running maximum of the hull from the waist down), so it bridges the seat and
never tucks under it. Throwaway weights: nearest visible skin, spatially smoothed; rings take one set each (the skirt's
at their centre), so they move rigidly with what they sit on. The workbench is mirror-handed: +x is the rig's _L side.

--blk-save=1 removes earlier BLK_ objects first and saves the workbench. Prints "OUT blk {...}" with the choices made.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in argv if a.startswith("--blk-") and "=" in a)
PIECES = json.loads((ROOT / "projects/tangerine-tide/reference/pack/pieces.json").read_text(encoding="utf-8"))
ST = PIECES["stations"]
WAIST_LO, WAIST_HI = ST["waistband"]
TEE_HEM, HEM, SLIT_TOP, BOOT_TOP = ST["tee_hem"], ST["skirt_hem"], ST["slit_top"], ST["boot_top"]
RING_Z = (ST["upper_ring_centre"], ST["lower_ring_centre"])
MM = 0.001

scene = bpy.context.scene
for o in [o for o in scene.objects if o.name.startswith("BLK_")]:
    bpy.data.objects.remove(o, do_unlink=True)
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
for o in scene.objects:
    if o.type == "MESH" and o is not body:
        o.hide_render = True
V_ALL = np.array([body.matrix_world @ v.co for v in body.data.vertices])
ARM_KEYS = ("Shoulder", "Elbow", "Wrist", "Finger")
ARMG = {g.index for g in body.vertex_groups if any(k in g.name for k in ARM_KEYS)}
IS_ARM = np.array([sum(e.weight for e in v.groups if e.group in ARMG) > 0.5 for v in body.data.vertices])
V = V_ALL[~IS_ARM]
SOLE = V_ALL[:, 2].min()
N = 96
TH = np.linspace(0, 2 * math.pi, N, endpoint=False)          # 0 = front (+y), 90 deg = +x (the rig's _L side)
CHOICES = {}


def zw(cm): return SOLE + cm / 100


def hull(p):
    p = np.unique(p.round(5), axis=0)
    p = p[np.lexsort((p[:, 1], p[:, 0]))]

    def half(pts):
        h = []
        for q in pts:
            while len(h) >= 2 and np.cross(h[-1] - h[-2], q - h[-2]) <= 0:
                h.pop()
            h.append(q)
        return h
    lo, up = half(p), half(p[::-1])
    return np.array(lo[:-1] + up[:-1])


def ray_hull(h, c, d):
    """Distance from c along unit d to the hull polygon h."""
    best = None
    for a, b in zip(h, np.roll(h, -1, 0)):
        e = b - a
        m = np.array([[d[0], -e[0]], [d[1], -e[1]]])
        if abs(np.linalg.det(m)) < 1e-12:
            continue
        r, u = np.linalg.solve(m, a - c)
        if r > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = r if best is None else max(best, r)
    return best if best is not None else float(np.max((h - c) @ d))


def slice_pts(P, zcm, tols=(0.006, 0.012, 0.02)):
    for tol in tols:
        s = P[np.abs(P[:, 2] - zw(zcm)) < tol]
        if len(s) >= 12:
            return s
    return s


_E = np.array(sorted({tuple(sorted(e)) for e in body.data.edge_keys}))
_E = _E[~IS_ARM[_E].any(1)]                                    # the trunk and legs' edges


def cut(z):
    """The body's exact section at height zcm (edges crossing the plane): the vertex rows are up to 2 cm apart on the
    thighs, so a window of vertices missed the outer thigh at z 90 (pass 2, 30 mm short)."""
    a_, b_ = V_ALL[_E[:, 0]], V_ALL[_E[:, 1]]
    h = zw(z)
    m = (a_[:, 2] - h) * (b_[:, 2] - h) <= 0
    a_, b_ = a_[m], b_[m]
    t = (h - a_[:, 2]) / np.where(np.abs(b_[:, 2] - a_[:, 2]) < 1e-9, 1e-9, b_[:, 2] - a_[:, 2])
    return a_ + (b_ - a_) * t[:, None]


def radius_table(z0, z1, c0, step=0.5):
    """Torso hull radius by (height, angle) from one fixed centre, smoothed over 3 cm and 15 degrees."""
    zs = np.arange(z0, z1 + step / 2, step)
    T = []
    for z in zs:
        s = cut(z)
        s = s[np.abs(s[:, 0]) < 0.30]
        h = hull(s[:, :2])
        T.append([ray_hull(h, c0, np.array([math.sin(t), math.cos(t)])) for t in TH])
    T = raw = np.array(T)
    k = np.ones(7) / 7
    T = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, mode="edge"), k, "valid"), 0, T)
    T = np.apply_along_axis(lambda r: np.convolve(np.r_[r[-2:], r, r[:2]], np.ones(5) / 5, "valid"), 1, T)
    return zs, np.maximum(T, raw)                              # smoothed, but never inside the hull


def mesh_obj(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


def grid_into(bm, P, closed=True, skip=None):
    R, C = P.shape[:2]
    vs = [[bm.verts.new(P[i, j]) for j in range(C)] for i in range(R)]
    for i in range(R - 1):
        for j in range(C if closed else C - 1):
            if skip is not None and skip(i, j):
                continue
            k = (j + 1) % C
            bm.faces.new((vs[i][j], vs[i][k], vs[i + 1][k], vs[i + 1][j]))
    return vs


_h = hull(slice_pts(V, 100)[:, :2])
c0 = (_h.min(0) + _h.max(0)) / 2                               # the middle of the hip slice's box
RZ, RT = radius_table(80, 146, c0)
CHOICES["hull_centre_xy_m"] = [round(float(x), 4) for x in c0]


def r_at(z, j):
    return float(np.interp(z, RZ, RT[:, j]))


# --------------------------------------------------------------------------------------------- the skirt
# Widest hip (largest hull girth) and fullest seat (furthest back) between z 88 and 110: from the body.
zs = np.arange(88, 110.01, 0.5)
girth = [sum(np.linalg.norm(np.diff(np.r_[pts, pts[:1]], axis=0), axis=1))
         for pts in [np.array([c0 + r_at(z, j) * np.array([math.sin(t), math.cos(t)]) for j, t in enumerate(TH)]) for z in zs]]
Z_HIP = float(zs[int(np.argmax(girth))])
J_BACK = N // 2
Z_SEAT = float(zs[int(np.argmax([r_at(z, J_BACK) for z in zs]))])
CHOICES.update(z_hip_widest_cm=Z_HIP, z_seat_fullest_cm=Z_SEAT)
SK_TOP = WAIST_HI
SK_Z = np.round(np.arange(SK_TOP, HEM - 0.01, -0.5), 2)
if SK_Z[-1] != HEM:
    SK_Z = np.r_[SK_Z, HEM]
# hang: the running maximum of the hull radius from the skirt's top down (cloth falls from what holds it)
HANG = np.zeros((len(SK_Z), N))
for j in range(N):
    m = 0.0
    for i, z in enumerate(SK_Z):
        m = max(m, r_at(z, j))
        HANG[i, j] = m
EASE_WAIST, EASE_HIP = 3 * MM, 6 * MM                         # mine: a waistband on the waist, skimming the hips


def ease(z): return EASE_WAIST + (EASE_HIP - EASE_WAIST) * min(1.0, max(0.0, (WAIST_LO - z) / 6.0))


SIDE_OFF = float(opt.get("blk-side", 6)) * MM                   # pass 2: the sides close (6-10 mm off the hip and outer thigh)
SIDE_FULL, SIDE_ZERO = 25.0, 60.0                              # mine: degrees from the side line, all side / all front-back


def side_share(t):
    d = min(abs(math.degrees(t) - 90), abs(math.degrees(t) - 270))
    return sl.smooth((SIDE_ZERO - d) / (SIDE_ZERO - SIDE_FULL))


def skirt_points(flare, side=True):
    """Front and back: the tape-measure line (hanging from the seat and belly) + ease + flare. Sides (pass 2): the body's
    own hull + SIDE_OFF, no flare, following the outer thigh in; blended by angle."""
    P = np.zeros((len(SK_Z), N, 3))
    for i, z in enumerate(SK_Z):
        f = flare * min(1.0, max(0.0, (Z_HIP - z) / (Z_HIP - HEM)))
        so = EASE_WAIST + (SIDE_OFF - EASE_WAIST) * min(1.0, max(0.0, (WAIST_LO - z) / 6.0))
        for j, t in enumerate(TH):
            d = np.array([math.sin(t), math.cos(t)])
            r_fb = HANG[i, j] + ease(z) + f
            w = side_share(t) if side else 0.0
            q = c0 + d * (r_fb * (1 - w) + (r_at(z, j) + so) * w)
            P[i, j] = (q[0], q[1], zw(z))
    return P


# leg skin below the seat, for the hem's stand-off (x, y, z), arms excluded
LEGS = V[(V[:, 2] < zw(HEM + 6)) & (V[:, 2] > zw(HEM - 6))]


def hem_standoff(P):
    """Per hem column: horizontal distance to the nearest leg skin within 2 cm of the hem's height (m)."""
    near = LEGS[np.abs(LEGS[:, 2] - P[-1, 0, 2]) < 0.02][:, :2]
    return np.array([np.min(np.linalg.norm(near - p[:2], axis=1)) for p in P[-1]])


s0 = hem_standoff(skirt_points(0.0, side=False))
front = [j for j in range(N) if abs(((TH[j] + math.pi) % (2 * math.pi)) - math.pi) < math.radians(25)]
side = [j for j in range(N) if abs(abs(((TH[j] + math.pi) % (2 * math.pi)) - math.pi) - math.pi / 2) < math.radians(15)]
TARGET = 18 * MM                                               # mine, in the orchestrator's 15-25 mm band
if "blk-flare" in opt:
    FLARE = float(opt["blk-flare"]) * MM
else:
    FLARE = max(0.0, TARGET - min(float(s0[front].min()), float(s0[side].min())))   # pass 1's rule (6.2 mm), kept for front/back
SP = skirt_points(FLARE)
s1 = hem_standoff(SP)
CHOICES.update(skirt_ease_mm=dict(waist=EASE_WAIST / MM, hips_and_below=EASE_HIP / MM),
               skirt_flare_at_hem_mm=round(FLARE / MM, 1), side_standoff_mm=SIDE_OFF / MM,
               side_blend_deg_from_side_line=dict(all_side_within=SIDE_FULL, all_front_back_beyond=SIDE_ZERO), hem_target_standoff_mm=TARGET / MM,
               hem_standoff_no_flare_mm=dict(front_min=round(float(s0[front].min()) / MM, 1), side_min=round(float(s0[side].min()) / MM, 1)))
# slits: the front-outer thigh, at the column whose hem lies |x| = 0.160 out on the front (the painted slit's middle,
# read from front.png at z 86-92: 145-177 mm out each side)
SLIT_X = 0.160
J_SLIT = {}
for sx, s in ((1, "L"), (-1, "R")):
    cand = [j for j in range(N) if SP[-1, j, 1] > c0[1] and SP[-1, j, 0] * sx > 0]
    J_SLIT[s] = min(cand, key=lambda j: abs(SP[-1, j, 0] * sx - SLIT_X))
CHOICES["slit"] = dict(column_x_at_hem_m={s: round(float(SP[-1, j, 0]), 3) for s, j in J_SLIT.items()},
                       angle_from_front_deg={s: round(math.degrees(min(TH[j], 2 * math.pi - TH[j])), 1) for s, j in J_SLIT.items()},
                       gap="one column of faces removed (about 12 mm)", top_cm=SLIT_TOP)
bm = bmesh.new()
grid_into(bm, SP, skip=lambda i, j: j in J_SLIT.values() and SK_Z[i] <= SLIT_TOP + 1e-6)
skirt = mesh_obj("BLK_Skirt", bm)
CHOICES["skirt_rows_cm"] = [float(SK_Z[0]), float(SK_Z[-1])]

# --------------------------------------------------------------------------------------------- the tee
# lower part: a hull tube from the hem to under the arms (bridges the cleavage and the hollow under the bust)
TEE_OFF = 4 * MM                                               # mine: a close jersey
TEE_TUBE_TOP = 143.0
tz = np.arange(TEE_TUBE_TOP, TEE_HEM - 0.01, -0.5)
P = np.zeros((len(tz), N, 3))
for i, z in enumerate(tz):
    for j, t in enumerate(TH):
        q = c0 + np.array([math.sin(t), math.cos(t)]) * (r_at(z, j) + TEE_OFF)
        P[i, j] = (q[0], q[1], zw(z))
bm = bmesh.new()
grid_into(bm, P)
# upper part: the body's own skin above z 141 and the sleeves, pushed out (shoulders, upper back, sleeve caps), with a
# V-neck (point at z 143.5, read from front.png's blue band: 145.1 at its outer edge) and the neck left open
sh = {s: np.array(rig.matrix_world @ rig.data.bones["Shoulder_" + s].head_local) for s in "LR"}
el = {s: np.array(rig.matrix_world @ rig.data.bones["Elbow_" + s].head_local) for s in "LR"}
V_POINT, NECK_R = 143.5, 0.068                                 # mine (neck radius from the body's neck, 5 cm, + 1.8)
neck_c = V_ALL[V_ALL[:, 2] > zw(150)][:, :2].mean(0)


def keep_upper(p, arm):
    if np.linalg.norm(p[:2] - neck_c) < NECK_R and p[2] > zw(149):
        return False
    if p[1] > 0.0 and abs(p[0]) < 0.075 and p[2] > zw(V_POINT + 110 * abs(p[0])):
        return False
    if arm:
        s = "L" if p[0] > 0 else "R"
        a = el[s] - sh[s]
        t = float((p - sh[s]) @ a / (a @ a))
        return t < 0.5                                         # sleeve cut by a plane at mid upper arm
    return p[2] > zw(141)


me = body.data.copy()
bmu = bmesh.new()
bmu.from_mesh(me)
bpy.data.meshes.remove(me)
bmesh.ops.remove_doubles(bmu, verts=bmu.verts, dist=1e-5)
bmu.verts.ensure_lookup_table()
mw = body.matrix_world
from mathutils.kdtree import KDTree  # noqa: E402
kd = KDTree(len(V_ALL))
for i, p in enumerate(V_ALL):
    kd.insert(p, i)
kd.balance()
pos = {v: np.array(mw @ v.co) for v in bmu.verts}
armv = {v: bool(IS_ARM[kd.find(pos[v])[1]]) for v in bmu.verts}   # by position: remove_doubles leaves stale indices
bmesh.ops.delete(bmu, geom=[v for v in bmu.verts if not keep_upper(pos[v], armv[v])], context="VERTS")
bmu.normal_update()
for v in bmu.verts:
    v.co = mw.inverted() @ (mw @ v.co + (mw.to_3x3() @ v.normal).normalized() * (8 * MM if armv[v] else 5 * MM))
for _ in range(6):
    bmesh.ops.smooth_vert(bmu, verts=bmu.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
tmp = bpy.data.meshes.new("tmp_upper")
bmu.to_mesh(tmp)
bmu.free()
for v in tmp.vertices:
    bm.verts.new(mw @ v.co)
bm.verts.ensure_lookup_table()
base = len(bm.verts) - len(tmp.vertices)
for poly in tmp.polygons:
    try:
        bm.faces.new([bm.verts[base + i] for i in poly.vertices])
    except ValueError:
        pass
bpy.data.meshes.remove(tmp)
tee = mesh_obj("BLK_Tee", bm)
CHOICES["tee"] = dict(offset_mm=TEE_OFF / MM, tube_cm=[TEE_HEM, TEE_TUBE_TOP], upper_offset_mm=dict(torso=5, sleeve=8),
                      v_point_cm=V_POINT, sleeve_end="plane at half the shoulder-elbow length")

# --------------------------------------------------------------------------------------------- rings
# Pass 2 (the user, via the orchestrator): a FLAT ring, a washer like a large grommet rim, 70 mm outside, rim 11 mm
# (48 mm hole), 2.5 mm thick with rounded edges, lying on the skirt and bent to its curve; built in the skirt's own
# surface coordinates (arc round the skirt, height) at the ring's place, then pushed off the cloth's outer face.
R_OUT, RIM, THICK, CLOTH, GAP = 0.035, 0.011, 0.0025, 0.003, 0.0002   # metres; cloth = the skirt's solidify
ARC = float(opt.get("blk-ring-arc", 30)) * MM                    # rings moved this far round the hip toward the front
PROFILE = [(R_OUT - RIM + 0.0004, 0), (R_OUT - 0.0004, 0), (R_OUT, 0.0006), (R_OUT, THICK - 0.0006), (R_OUT - 0.0004, THICK),
           (R_OUT - RIM + 0.0004, THICK), (R_OUT - RIM, THICK - 0.0006), (R_OUT - RIM, 0.0006)]   # (radius, height) mm-rounded
NSEG = 48
RINGS = []
RING_PLACE = {}
ih = int(np.argmin(np.abs(SK_Z - Z_HIP)))


def row_arc(i, j0, step):
    js = [(j0 + step * k) % N for k in range(N // 2 + 1)]
    row = SP[i, js]
    return js, np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(row, axis=0), axis=1))]


def surf(sx, arc, zcm):
    """A point on the skirt's base surface: arc (m) round it from the side line (+ toward the front), height zcm."""
    jside = int(np.argmax(SP[ih, :, 0] * sx))
    fwd = -1 if sx > 0 else 1
    zi = np.interp(-zcm, -SK_Z, np.arange(len(SK_Z)))
    out = []
    for i in (int(math.floor(zi)), min(int(math.floor(zi)) + 1, len(SK_Z) - 1)):
        js, acc = row_arc(i, jside, fwd if arc >= 0 else -fwd)
        k = int(np.clip(np.searchsorted(acc, abs(arc)) - 1, 0, len(js) - 2))
        f = (abs(arc) - acc[k]) / (acc[k + 1] - acc[k])
        out.append(SP[i, js[k]] * (1 - f) + SP[i, js[k + 1]] * f)
    g = zi - math.floor(zi)
    q = out[0] * (1 - g) + out[1] * g
    return np.array([q[0], q[1], zw(zcm)])


def surf_normal(sx, arc, zcm, e=0.004):
    du = surf(sx, arc + e, zcm) - surf(sx, arc - e, zcm)
    dv = surf(sx, arc, zcm + e * 100) - surf(sx, arc, zcm - e * 100)
    n = np.cross(du, dv)
    n /= np.linalg.norm(n)
    p = surf(sx, arc, zcm)
    return n if n[:2] @ (p[:2] - c0) > 0 else -n


for s, sx in (("L", 1), ("R", -1)):
    for name, zc in (("Upper", RING_Z[0]), ("Lower", RING_Z[1])):
        bm = bmesh.new()
        loops = []
        for k in range(NSEG):
            ph = 2 * math.pi * k / NSEG
            loop = []
            for rho, h in PROFILE:
                a_, b_ = ARC + rho * math.sin(ph), zc + rho * math.cos(ph) * 100
                p = surf(sx, a_, b_) + surf_normal(sx, a_, b_) * (CLOTH + GAP + h)
                loop.append(bm.verts.new(p))
            loops.append(loop)
        for k in range(NSEG):
            A, B_ = loops[k], loops[(k + 1) % NSEG]
            for m in range(len(PROFILE)):
                m2 = (m + 1) % len(PROFILE)
                bm.faces.new((A[m], A[m2], B_[m2], B_[m]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        RINGS.append(mesh_obj(f"BLK_Ring_{s}_{name}", bm))
        i = int(np.argmin(np.abs(SK_Z - zc)))
        jside = int(np.argmax(SP[ih, :, 0] * sx))
        js, acc = row_arc(i, jside, -1 if sx > 0 else 1)
        seam = acc[js.index(J_SLIT[s])] if J_SLIT[s] in js else None
        c = surf(sx, ARC, zc)
        a0, a1 = (math.atan2(q[0] - c0[0], q[1] - c0[1]) for q in (surf(sx, 0, zc), c))
        RING_PLACE[f"{s}_{name}"] = dict(arc_from_side_mm=round(ARC / MM, 1), deg_forward=round(abs(math.degrees(a1 - a0)), 1),
                                         centre_on_cloth_xy_m=[round(float(c[0]), 4), round(float(c[1]), 4)],
                                         seam_arc_mm=None if seam is None else round(seam / MM, 1),
                                         ring_edge_to_seam_mm=None if seam is None else round((seam - ARC - R_OUT) / MM, 1))
CHOICES["rings"] = dict(kind="flat washer bent to the skirt", outer_mm=2 * R_OUT / MM, rim_mm=RIM / MM, hole_mm=2 * (R_OUT - RIM) / MM,
                        thick_mm=THICK / MM, top_above_cloth_mm=round((GAP + THICK) / MM, 1), centres_cm=list(RING_Z),
                        side_line="the skirt's column widest in x at the widest hip", arc_forward_of_side_line_mm=ARC / MM,
                        placed=RING_PLACE)

# --------------------------------------------------------------------------------------------- boots
HEEL_TOP, SOLE_TOP = 5.5, 2.0                                  # cm above the floor: block heel 55 mm, sole 20 mm
NB = 64
THB = np.linspace(0, 2 * math.pi, NB, endpoint=False)
BOOTS = {}


def boot_off(z):                                               # mine: 4 mm on the foot, 10 mm at the shaft's top
    return 4 * MM + 6 * MM * min(1.0, max(0.0, (z - 10) / (BOOT_TOP - 10)))


def width_at(poly, y):
    """x range where the closed polygon crosses the line y (None if it doesn't)."""
    xs = []
    for p_, q_ in zip(poly, np.roll(poly, -1, 0)):
        if (p_[1] - y) * (q_[1] - y) <= 0 and p_[1] != q_[1]:
            xs.append(p_[0] + (y - p_[1]) / (q_[1] - p_[1]) * (q_[0] - p_[0]))
    return (min(xs), max(xs)) if len(xs) >= 2 else None


def circ_smooth(a, k):
    return np.convolve(np.r_[a[-k:], a, a[:k]], np.ones(2 * k + 1) / (2 * k + 1), "valid")


for sx, s in ((1, "L"), (-1, "R")):
    leg = V_ALL[(V_ALL[:, 0] * sx > 0.02) & (V_ALL[:, 2] < zw(48)) & ~IS_ARM]
    foot = leg[leg[:, 2] < zw(1.5)]
    fh = hull(foot[:, :2])
    fc = (fh.min(0) + fh.max(0)) / 2
    welt = np.array([fc + (q - fc) * (1 + 5 * MM / np.linalg.norm(q - fc)) for q in fh])
    ymin, ymax = float(welt[:, 1].min()), float(welt[:, 1].max())
    y_hf, y_ball = ymin + 0.075, ymin + 0.165                   # mine: heel block 75 mm long; the ball 165 mm from the back

    def ztop(y):
        return float(np.interp(y, [y_hf, y_ball], [HEEL_TOP, SOLE_TOP]))

    def zbot(y):
        return 0.0 if y < y_hf else float(np.interp(y, [y_hf, y_ball - 0.01], [3.0, 0.0]))
    bz = np.round(np.arange(SOLE_TOP, BOOT_TOP + 0.01, 0.5), 2)
    C, R = np.zeros((len(bz), 2)), np.zeros((len(bz), NB))
    for i, z in enumerate(bz):
        zsrc = z - SOLE_TOP * max(0.0, 1 - (z - SOLE_TOP) / 10)     # the toe box reads the bare foot lifted onto the sole
        h = hull(slice_pts(leg, zsrc)[:, :2])
        C[i] = (h.min(0) + h.max(0)) / 2
        R[i] = [ray_hull(h, C[i], np.array([sx * math.sin(t), math.cos(t)])) for t in THB]
    k5 = np.ones(7) / 7                                         # smooth the sparse slices over 3 cm up the shaft
    Rs = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, mode="edge"), k5, "valid"), 0, R)
    Cs = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, mode="edge"), k5, "valid"), 0, C)
    P = np.zeros((len(bz), NB, 3))
    for i, z in enumerate(bz):
        w = min(1.0, max(0.0, (z - 6) / 4))                     # the foot keeps its own slices
        r = circ_smooth(R[i] * (1 - w) + Rs[i] * w, 2)
        c = C[i] * (1 - w) + Cs[i] * w
        for j, t in enumerate(THB):
            q = c + np.array([sx * math.sin(t), math.cos(t)]) * (r[j] + boot_off(z))
            P[i, j] = (q[0], q[1], max(zw(z), zw(ztop(q[1])) if z < HEEL_TOP + 1 else zw(z)))
    bm = bmesh.new()
    grid_into(bm, P[::-1])
    # the sole and block heel: a loft of rectangles along the foot, bottom and top by y (the arch is open underneath)
    ys = np.r_[np.linspace(ymin + 1e-4, y_hf - 1e-3, 12), np.linspace(y_hf + 1e-3, ymax - 1e-4, 40)]
    secs = []
    for y in ys:
        wx = width_at(welt, y)
        if wx is None:
            continue
        secs.append([bm.verts.new((wx[0], y, zw(zbot(y)))), bm.verts.new((wx[1], y, zw(zbot(y)))),
                     bm.verts.new((wx[1], y, zw(ztop(y)))), bm.verts.new((wx[0], y, zw(ztop(y))))])
    for A, B in zip(secs, secs[1:]):
        for a_ in range(4):
            b_ = (a_ + 1) % 4
            bm.faces.new((A[a_], A[b_], B[b_], B[a_]))
    bm.faces.new(secs[0][::-1])
    bm.faces.new(secs[-1])
    for zc in (BOOT_TOP - 3.0, 12.5):                           # strap bands: 30 mm under the top; round the ankle
        rows = [int(np.argmin(np.abs(bz - z))) for z in (zc - 1.25, zc + 1.25)]
        Q = np.zeros((2, NB, 3))
        for k, i in enumerate(rows):
            cen = P[i, :, :2].mean(0)
            for j in range(NB):
                d = np.r_[P[i, j, :2] - cen, 0]
                Q[k, j] = P[i, j] + d / np.linalg.norm(d) * 3 * MM
        grid_into(bm, Q[::-1])
    BOOTS[s] = mesh_obj("BLK_Boot_" + s, bm)
CHOICES["boots"] = dict(heel_cm=HEEL_TOP, sole_cm=SOLE_TOP, shaft_top_cm=BOOT_TOP, offset_mm="4 on the foot to 10 at the top",
                        straps_centre_cm=[BOOT_TOP - 3.0, 12.5], strap_height_mm=25, heel_length_mm=75, ball_from_back_mm=165, arch_underside_cm=3.0, welt_mm=5,
                        floor="the boot stands on the bare sole's floor; the bare foot (masked) sits inside the sole and heel")

# --------------------------------------------------------------------------------------------- throwaway weights
bw = sl.vertex_weights(body)
bv = sl.world_verts(body)


TRUNK = sl.SkinSource(body, keep=lambda tri, c: not IS_ARM[list(tri.vertices)].any() and c.z < zw(150), weights=bw, verts=bv)
ALL = sl.SkinSource(body, keep=lambda tri, c: c.z < zw(155), weights=bw, verts=bv)


def weigh(ob, source, sigma):
    P = [ob.matrix_world @ v.co for v in ob.data.vertices]
    W = [sl.finish(source.weights_at(p)) for p in P]
    if sigma:
        W = sl.spatial_smooth(P, W, sigma)
    sl.bind(ob, rig, W)
    return W


WS = weigh(skirt, TRUNK, 0.04)
weigh(tee, ALL, 0.02)
for s, ob in BOOTS.items():
    sx = 1 if s == "L" else -1
    leg_src = sl.SkinSource(body, keep=lambda tri, c, sx=sx: c.x * sx > 0.01 and c.z < zw(50), weights=bw, verts=bv)
    weigh(ob, leg_src, 0.025)
pw = sl.PointWeights([skirt.matrix_world @ v.co for v in skirt.data.vertices], WS)
for ob in RINGS:
    c = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
    w = sl.finish(pw.at(c, k=10))
    sl.bind(ob, rig, [w] * len(ob.data.vertices))
CHOICES["weights"] = dict(skirt="nearest trunk skin, smoothed sigma 40 mm", tee="nearest skin incl. arms, sigma 20 mm",
                          boots="nearest skin of the same leg, sigma 25 mm", rings="one set each: the skirt's at the ring centre (10 nearest)")
# solidify after the armature, so renders show thickness; measuring scripts read the base surface
for ob, th in [(skirt, 3 * MM), (tee, 2 * MM)]:
    m = ob.modifiers.new("Thick", "SOLIDIFY")
    m.thickness, m.offset = th, 1
for ob in BOOTS.values():
    m = ob.modifiers.new("Thick", "SOLIDIFY")
    m.thickness, m.offset = 2 * MM, 1
CHOICES["hem_standoff_built_mm"] = dict(front_min=round(float(s1[front].min()) / MM, 1), side_min=round(float(s1[side].min()) / MM, 1))
skirt["blk_choices"] = json.dumps(CHOICES)                     # read back by tools/check_tangerine_tide_blockout.py
print("OUT blk " + json.dumps(CHOICES))
print("OUT pieces", sorted(o.name for o in scene.objects if o.name.startswith("BLK_")))
if opt.get("blk-save") == "1":
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
