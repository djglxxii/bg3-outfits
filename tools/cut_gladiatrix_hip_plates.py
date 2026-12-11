"""Gladiatrix hip plates, modelled to the pack (route C, user 2026-12-10: "try B but go with C if it looks weird").

  blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1
      --python tools/cut_gladiatrix_hip_plates.py -- [--save]

Tried first: Larian's PlateMail A tasset lame (stood off the hip like a wing, crumpled when laid on it) and the HalfPlate
A shoulder pad (a cap curved for an 8 cm arm; laid on a 16 cm hip it loses its own shape). A hip plate is a rigid
pressed-metal piece, not cloth, so it is modelled here (the cut-or-MD rule is for cloth).
The object: a shield of sheet metal, broad round top, point at the foot (targets-costume.json hip_plates: top 116,
point 98, half width 28 deg), laid on the hip's tape line (the most of the mini, the drapes and the body within 3 cm
and 10 deg, smoothed) plus CLEAR, swelling SWELL in its middle, THICK thick with a rolled rim RIM proud of the face,
the face and back joined round the edge. Engraving is painted later. Her right plate is the left mirrored.
Skinned with the mini's weights under it, smoothed across the plate; held on the sash belt (built next).
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a.split("=", 1) for a in ARGS if "=" in a)
NAME, COLL, MAT = "GX_HipPlates", "GX_CostumeItem", "GX_Costume"
TOP, POINT, HALF = 1.16, .98, 28.0           # the pack's hip plate [targets-costume.json]
CENTRE = float(OPTS.get("centre", -12))       # deg; the plate's middle, 0 = her side line; 12 back clears the idle forearm (poses, 2026-12-10)
CLEAR = .003                                  # m outside what lies under it [mine]
THICK, SWELL, RIM = .003, .007, .004          # m: sheet, middle swell, rolled rim proud of the face [mine]
NU, NV = 20, 18                              # grid across and down


def out(*a):
    print("OUT", *a, flush=True)


rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
SOLE = min((body.matrix_world @ v.co).z for v in body.data.vertices)
sl0 = [body.matrix_world @ v.co for v in body.data.vertices]
sl0 = [q for q in sl0 if abs(q.z - SOLE - 1.0) < .01 and abs(q.x) < .12]
CY = (max(q.y for q in sl0) + min(q.y for q in sl0)) / 2
if bpy.data.objects.get(NAME):
    bpy.data.objects.remove(bpy.data.objects[NAME], do_unlink=True)
# what lies under it: the tape line of the mini, the drapes and the body, by (height, angle), her left side
dg = bpy.context.evaluated_depsgraph_get()
TV, TF = [], []
for nm in ("GX_Mini", "GX_DrapesNS", "HUM_F_NKD_Body_A_Mesh"):
    ob = bpy.data.objects[nm]
    e = ob.evaluated_get(dg); me_ = e.to_mesh(); n0 = len(TV)
    TV += [ob.matrix_world @ v.co for v in me_.vertices]
    TF += [tuple(n0 + i for i in p_.vertices) for p_ in me_.polygons]
    e.to_mesh_clear()
TU = BVHTree.FromPolygons(TV, TF)
zg = np.arange(SOLE + POINT - .05, SOLE + TOP + .051, .01); ag = np.arange(-70, 71, 2.0)
H = np.zeros((len(zg), len(ag)))
for i, z in enumerate(zg):
    for j, a in enumerate(ag):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        o_ = Vector((0, CY, z))
        hit = TU.ray_cast(o_ + d * .35, -d, .35)
        H[i, j] = (hit[0] - o_).length if hit[0] is not None else 0
# the plate rests on ONE smooth surface (garment-reviewer, hip-plates2: a plate that followed every bump of the drape
# tops kinked in profile, its back went lumpy, and a height-dilated hull stood its top off the waist like a fin):
# the surface under it taken as the most within 6 deg round the hip (not up and down), then fitted by a quadratic in
# (height, angle) over the plate's own patch; the whole-plate push below clears whatever still crosses
G = np.maximum.reduce([np.roll(H, da_, 1) for da_ in (-3, -2, -1, 0, 1, 2, 3)])
mz = (zg >= SOLE + POINT - .01) & (zg <= SOLE + TOP + .01); ma = np.abs(ag - CENTRE) <= HALF + 4
ZZ, AA = np.meshgrid(zg[mz] - SOLE - 1.07, ag[ma] - CENTRE, indexing="ij")
Gm = G[np.ix_(mz, ma)]
ok = Gm > 0
Xf = np.c_[np.ones(ok.sum()), ZZ[ok], AA[ok], ZZ[ok] ** 2, AA[ok] ** 2, ZZ[ok] * AA[ok]]
CF, *_ = np.linalg.lstsq(Xf, Gm[ok], rcond=None)
res = Gm[ok] - Xf @ CF
out(f"hip surface under the plate: quadratic fit, residual {1000 * res.min():.1f}..{1000 * res.max():.1f} mm")


# the lower half rests on the skirt (garment-reviewer, hip-plates5: an even shadow gap along the inner edge, the fit
# up to 11.5 mm above the skirt there): the fit drawn most of the way down to the skirt blurred 2 cm and 6 deg
Gb = G.copy()
for ax, sg in ((0, 2.0), (1, 3.0)):
    kk = np.exp(-.5 * (np.arange(-10, 11) / sg) ** 2); kk /= kk.sum()
    Gb = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 10, mode="edge"), kk, mode="valid"), ax, Gb)
DRAW = float(OPTS.get("draw", .75))             # [mine]


def hull(z, a):
    zz, aa = z - SOLE - 1.07, a - CENTRE
    fit = float(CF @ [1, zz, aa, zz * zz, aa * aa, zz * aa])
    zf = np.clip((z - zg[0]) / .01, 0, len(zg) - 1.001); af = np.clip((a - ag[0]) / 2, 0, len(ag) - 1.001)
    z0_, a0_ = int(zf), int(af); fz, fa = zf - z0_, af - a0_
    sk = (Gb[z0_, a0_] * (1 - fz) * (1 - fa) + Gb[z0_ + 1, a0_] * fz * (1 - fa) + Gb[z0_, a0_ + 1] * (1 - fz) * fa
          + Gb[z0_ + 1, a0_ + 1] * fz * fa)
    return fit + DRAW * (sk - fit) if sk > 0 else fit


# the shield: param u across (-1 back .. 1 front), v down (0 top .. 1 point)
R_mid = float(np.mean([hull(SOLE + z, CENTRE) for z in np.linspace(POINT, TOP, 9)]))


def ztop(u):
    return TOP - .022 * u * u - .035 * u ** 10  # the top edge arches, its corners rounded down (garment-reviewer, hip-plates5)


def half(v):
    w = HALF * max(1 - (v / .97) ** 1.7, 0) ** .75 + 2.0   # sides fall, then run in to a blunt point (2 deg, ~6 mm)
    return w


VS = np.linspace(0, .97, NV + 1); US = np.linspace(-1, 1, NU + 1)
Vt, edge = [], []
for v in VS:
    for u in US:
        a = CENTRE + u * half(v)
        z = SOLE + ztop(u) - v * (ztop(u) - POINT)
        d_side = (1 - abs(u)) * math.radians(half(v)) * R_mid
        d_top = v * (ztop(u) - POINT)
        dd = min(d_side, d_top, (.97 - v) * (TOP - POINT) + .004)
        sw = SWELL * (1 - u * u) * 4 * v * (1 - v) ** 1.3 / .53
        rim = RIM * math.exp(-((dd - .002) / .0035) ** 2)       # a rolled bead just inside the edge
        rim *= min(1, (.97 - v) / .12) ** .5 * .5 + .5           # half as proud at the point, where both sides meet
        Vt.append((z, a, sw, rim))
NG = len(Vt)
V = []
for z, a, sw, rim in Vt:                       # the face
    r = hull(z, a) + CLEAR + THICK + max(sw, rim)
    V.append(Vector((r * math.cos(math.radians(a)), CY + r * math.sin(math.radians(a)), z)))
for z, a, sw, rim in Vt:                       # the back, THICK under the face's swell
    r = hull(z, a) + CLEAR + sw + .5 * rim     # the roll turns under at the back too
    V.append(Vector((r * math.cos(math.radians(a)), CY + r * math.sin(math.radians(a)), z)))
W_ = NU + 1
F = []
for j in range(NV):
    for i in range(NU):
        q = j * W_ + i
        F.append((q, q + 1, q + W_ + 1, q + W_)[::-1])                 # face, normals out
        F.append(tuple(NG + x for x in (q, q + 1, q + W_ + 1, q + W_)))  # back, normals in
ring = [i for i in range(W_)] + [j * W_ + NU for j in range(1, NV + 1)] + \
       [NV * W_ + i for i in range(NU - 1, -1, -1)] + [j * W_ for j in range(NV - 1, 0, -1)]
for k_ in range(len(ring)):                    # the edge closed between face and back
    a_, b_ = ring[k_], ring[(k_ + 1) % len(ring)]
    F.append((a_, b_, NG + b_, NG + a_)[::-1])
me = bpy.data.meshes.new(NAME)
n = len(V)
Vall = V + [Vector((-q.x, q.y, q.z)) for q in V]
Fall = F + [tuple(n + i for i in reversed(f)) for f in F]
me.from_pydata([tuple(q) for q in Vall], [], Fall)
me.validate(); me.update()
# outward normals check: the face's mean normal on her left should point out (+x)
me.calc_loop_triangles()
nx = np.mean([p.normal.x for p in list(me.polygons)[0:NU * NV * 2:2]])
if nx < 0:
    for p in me.polygons:
        p.flip()
    me.update()
o = bpy.data.objects.new(NAME, me)
bpy.data.collections[COLL].objects.link(o)
if bpy.data.materials.get(MAT):
    me.materials.append(bpy.data.materials[MAT])
for p in me.polygons:
    p.use_smooth = True
o["source"] = "modelled to the pack (tools/cut_gladiatrix_hip_plates.py)"

# clear of what is under it: a whole-plate push in 1 mm steps while anything crosses
under = {nm: ml.world_mesh(bpy.data.objects[nm], True) for nm in ("GX_Mini", "GX_DrapesNS")}
Ft = [(f[0], f[j], f[j + 1]) for f in Fall for j in range(1, len(f) - 1)]
dirs = [Vector((q.x, q.y - CY, 0)).normalized() for q in Vall]
push = 0.0
while push < .03:
    Vt = [q + d * push for q, d in zip(Vall, dirs)]
    _, pairs = ml.crossings({"p": (Vt, Ft), **under})
    if not any(v for k_, v in pairs.items() if "p" in k_):
        break
    push += .001
for v, q, d in zip(me.vertices, Vall, dirs):
    v.co = q + d * push
out(f"pushed {1000 * push:.0f} mm more to clear the mini and drapes")

mini = bpy.data.objects["GX_Mini"]
msrc = sl.SkinSource(mini)
Vw = [o.matrix_world @ v.co for v in me.vertices]
W = [sl.finish(msrc.weights_at(q)) for q in Vw]
W = sl.spatial_smooth(Vw, W, .06)
sl.bind(o, rig, W)
Zs = np.array([q.z - SOLE for q in Vw])
Aa = np.degrees(np.arctan2([q.y - CY for q in Vw], np.abs([q.x for q in Vw])))
out(f"{NAME}: {len(Vw)} vertices, {sum(len(p.vertices) - 2 for p in me.polygons)} triangles, z {Zs.min():.3f}..{Zs.max():.3f}, "
    f"angle {Aa.min():.0f}..{Aa.max():.0f}")
meshes = {NAME: ml.world_mesh(o, True), "GX_Mini": ml.world_mesh(mini, True),
          "GX_DrapesNS": ml.world_mesh(bpy.data.objects["GX_DrapesNS"], True), "body": ml.world_mesh(body, True)}
own, pairs = ml.crossings(meshes)
out(f"crossings: self {own}; with the others {pairs}")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
