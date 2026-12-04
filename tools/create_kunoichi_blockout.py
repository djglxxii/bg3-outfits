"""Kunoichi Outfit: rough block-out of the skirt's panels, the cord belt and the fan (reference-pack workflow, step 6).

Plain shells from the traced edges (projects/kunoichi/reference/pack/objects.md, "Edge table"), to check what the
pictures can't show: how far the panels stand off the hips and thighs, and where the fan meets the back.
The skirt hangs: at each angle round the body its radius is the widest the body reaches between the belt and that
height, plus OFF (cloth hangs from the hips and is taut over hollows; never stuck to the thigh). Panels are cut from
that one tube by their hem lines. Nothing is skinned; nothing is saved without --save.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/create_kunoichi_blockout.py [--python tools/refpack_clay.py] -- [--save]
      [--clay-pack=projects/kunoichi/reference/pack --clay-out=... --clay-pieces=KN_Apron,KN_SidePanels,KN_BackPanel,KN_Belt,KN_Fan]

Blender axes: x side, +y front, z up, metres above the sole (the body's sole sits 6.8 mm under z 0).
Angles: 0 at the front, 90 at +x. Numbers marked [pack] are the traced edges, [mine] are my choices.
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OFF = 0.006                      # cloth off the widest body below the belt [mine; skill: 4-7 mm]
DTH, DZ = 2.5, 0.005             # grid: degrees round, metres down [mine]
ZLOW = 0.60
APEX = 1.030                     # slit tops, where the apron, side panels and back panel meet [pack: front/back views]
X_APRON, X_BACK = 0.082, 0.115   # half-width of the apron and the back panel at the apex, in the front/back view [pack]
Z_APRON, Z_BACK, Z_SIDE = 0.736, 0.683, 0.630   # the points: apron, back panel, side panels (at 90 degrees) [pack]
BELT_F, BELT_S, BELT_B = 1.073, 1.105, 1.092    # cord belt: front centre, sides, back centre [pack]
TOP_ABOVE_BELT = 0.020           # the skirt's top edge above the cord [pack: red above the white at the front, 1.5-2.5 cm]
FAN_Z, FAN_LEN, FAN_W, FAN_T = 0.98, 0.27, (0.040, 0.060), 0.025  # bottom, length, width pivot->tip, thickness [mine]

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
for ob in bpy.data.objects:
    if ob.name.endswith("_LOD1"):
        ob.hide_render = ob.hide_viewport = True
dg = bpy.context.evaluated_depsgraph_get()
bm = body.evaluated_get(dg).to_mesh()
BP = [body.matrix_world @ v.co for v in bm.vertices]
tree = BVHTree.FromPolygons(BP, [tuple(p.vertices) for p in bm.polygons])


def body_r(z, th):
    """The body's outer radius at height z, angle th (degrees), from a ray coming in from outside (arms excluded)."""
    d = Vector((math.sin(math.radians(th)), math.cos(math.radians(th)), 0))
    hit = tree.ray_cast(Vector((0, 0, z)) + d * 0.40, -d, 0.40)
    return 0.40 - hit[3] if hit[0] is not None else 0.0


def belt(th):
    s2 = math.sin(math.radians(th)) ** 2
    return (BELT_F if math.cos(math.radians(th)) >= 0 else BELT_B) * (1 - s2) + BELT_S * s2


TH = np.arange(0, 360, DTH)
Z = np.round(np.arange(belt(90) + TOP_ABOVE_BELT + DZ, ZLOW - 1e-9, -DZ), 4)
RB = np.array([[body_r(z, t) for t in TH] for z in Z])
R = np.maximum.accumulate(RB, axis=0) + OFF          # widest from the top down: hangs plumb below the hips


def pos(i, k, extra=0.0):
    t = math.radians(TH[k])
    r = R[i, k] + extra
    return (r * math.sin(t), r * math.cos(t), Z[i])


def panel_of(z, th):
    """Which panel a point of the tube belongs to, or None (above the top edge, in a slit, below a hem)."""
    if z > belt(th) + TOP_ABOVE_BELT:
        return None
    t = math.radians(th)
    r = R[np.argmin(np.abs(Z - z)), int(round(th / DTH)) % len(TH)]
    x = abs(r * math.sin(t))
    front = math.cos(t) >= 0
    if front and x <= X_APRON:
        return "KN_Apron" if z >= Z_APRON + (APEX - Z_APRON) * (x / X_APRON) ** 1.2 else None
    if not front and x <= X_BACK:
        return "KN_BackPanel" if z >= Z_BACK + (APEX - Z_BACK) * (x / X_BACK) ** 1.3 else None
    a = abs(((th + 180) % 360) - 180)                 # 0 front .. 180 back, either side
    af = math.degrees(math.asin(min(1, X_APRON / r)))
    ab = 180 - math.degrees(math.asin(min(1, X_BACK / r)))
    u = (a - af) / (90 - af) if a <= 90 else (ab - a) / (ab - 90)
    hem = Z_SIDE + (APEX - Z_SIDE) * (1 - max(0.0, min(1.0, u)))
    return "KN_SidePanels" if z >= hem else None


def make(name, verts, faces):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


nk = len(TH)
groups = {}
for i in range(len(Z) - 1):
    for k in range(nk):
        k2 = (k + 1) % nk
        p = panel_of((Z[i] + Z[i + 1]) / 2, (TH[k] + DTH / 2) % 360)
        if p:
            groups.setdefault(p, []).append((i * nk + k, i * nk + k2, (i + 1) * nk + k2, (i + 1) * nk + k))
V = [pos(i, k) for i in range(len(Z)) for k in range(nk)]
for name, faces in groups.items():
    used = sorted({v for f in faces for v in f})
    idx = {v: n for n, v in enumerate(used)}
    make(name, [V[v] for v in used], [tuple(idx[v] for v in f) for f in faces])
    zs = [V[v][2] for v in used]
    print(f"OUT {name}: {len(faces)} faces, z {min(zs):.3f}..{max(zs):.3f}")

# cord belt: a 4 mm round cord lying on the skirt at the belt line [pack: white run 4-8 mm tall]
ring, seg = [], 10
for k in range(nk):
    zb = belt(TH[k])
    i = int(np.argmin(np.abs(Z - zb)))
    t = math.radians(TH[k])
    c = Vector(pos(i, k, 0.004))
    c.z = zb
    out = Vector((math.sin(t), math.cos(t), 0))
    for s in range(seg):
        a = 2 * math.pi * s / seg
        ring.append(c + out * 0.004 * math.cos(a) + Vector((0, 0, 0.004 * math.sin(a))))
make("KN_Belt", ring, [(k * seg + s, k * seg + (s + 1) % seg, ((k + 1) % nk) * seg + (s + 1) % seg, ((k + 1) % nk) * seg + s)
                       for k in range(nk) for s in range(seg)])

# fan: a closed fan upright at the back's centre, its front face on whatever lies behind it there
# (the skirt below its top edge, else the bare back + 4 mm), the straight line touching that profile from behind
kb = int(round(180 / DTH))
zz = np.linspace(FAN_Z, FAN_Z + FAN_LEN, 28)


def behind(z):
    if z <= belt(180) + TOP_ABOVE_BELT:
        i = int(np.argmin(np.abs(Z - z)))
        return -(R[i, kb] + 0.003)
    return -(body_r(z, 180) + 0.004)


prof = np.array([behind(z) for z in zz])         # y of the surface it rests on (negative: behind)
best = None
for a in range(len(zz)):
    for b in range(a + 1, len(zz)):
        slope = (prof[b] - prof[a]) / (zz[b] - zz[a])
        line = prof[a] + slope * (zz - zz[a])
        if np.all(line <= prof + 1e-6):
            gap = float(np.mean(prof - line))
            if best is None or gap < best[0]:
                best = (gap, slope, prof[a] - slope * zz[a])
gap, slope, y0 = best
fv, ff = [], []
for j, z in enumerate((zz[0], zz[-1])):
    w = FAN_W[j] / 2
    yf = y0 + slope * z
    for x, y in ((-w, yf), (w, yf), (w, yf - FAN_T), (-w, yf - FAN_T)):
        fv.append((x, y, z))
ff = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
make("KN_Fan", fv, ff)
print(f"OUT fan: z {zz[0]:.3f}..{zz[-1]:.3f}, tilt {math.degrees(math.atan(-slope)):.1f} deg from upright (top leaning back "
      f"{'out' if slope < 0 else 'in'}), mean gap to what it rests on {gap * 1000:.0f} mm, largest "
      f"{float(np.max(prof - (y0 + slope * zz))) * 1000:.0f} mm")

# stand-off: the skirt off the body, per panel, at a few heights [the check this block-out is for]
for z in (1.00, 0.90, 0.80, 0.70):
    i = int(np.argmin(np.abs(Z - z)))
    row = []
    for th in (0, 45, 90, 135, 180):
        k = int(round(th / DTH)) % nk
        row.append(f"{th:3d} deg {1000 * (R[i, k] - RB[i, k]):4.0f} mm")
    print(f"OUT stand-off z {z:.2f}: " + ", ".join(row))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
