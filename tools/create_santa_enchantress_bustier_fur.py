"""Santa's Enchantress bustier: the white fur band along its whole top edge (SE_BustierFur). Stage 3.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_bustier_fur.py -- [--save]

Route (pieces.json bustier_fur): the Sock Hop collar fur (tools/create_sock_hop_top.py's collar, a plush roll of fur
fabric with real thickness; tools/create_sock_hop_collar_fur.py, its cards, passed in game), as the skirt's band
(tools/create_santa_enchantress_skirt_fur.py). This script makes the roll; the cards follow it.

The object: a roll of fur fabric sewn over the bustier's piped top edge, DEPTH deep (30 mm [pack, the user: "follow the
painting for fur"]): half of it lies on the velvet below the edge, half stands above it, as the painting shows. Per
station along the edge (every STEP of angle round the torso), a closed section in the plane of the surface's upward
direction u and its outward normal n: the inner face straight along u (IN off the velvet below the edge, the same line
carried on above it, never nearer the skin than SKIN_MIN), the outer face a rounded bulge over it, T thick at the
middle and rounded down to the velvet at the bottom and over the top. Split at the centre back, each end sewn to its
side of the zip (pieces.json: "split at centre back; each end sewn to its side of the zip, butting when closed"),
closed by a cap.

Numbers [mine] unless marked: T 10 mm (pieces.json 8-15 mm), IN 2.0 mm (over the piping bead), SKIN_MIN 3 mm, STEP 1.5
degrees, END_GAP 0.4 mm either side of the centre back.
"""
import json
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
NAME, BUST, COLL, MAT, ATTR = "SE_BustierFur", "SE_Bustier", "SE_ClothesItem", "SE_Clothes", "SE_Region"
TAG_FUR = 68
MM = .001
DEPTH, T, IN, SKIN_MIN = 30 * MM, 10 * MM, 2.0 * MM, 3.0 * MM
STEP = 1.5
TILT_MAX = .30                          # sin of the band's greatest outward lean [mine]
T_SIDE, SIDE_DEG = 5 * MM, 22.0          # the band's thickness under the arms, and over how many degrees it blends [mine]
END_GAP = .4 * MM
NPROF = 9                       # points along each face of the section
SOLE = -0.00676
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-bustier-fur.json"


def out(*a):
    print("OUT", *a, flush=True)


rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
bo = bpy.data.objects[BUST]
BV, BF = ml.world_mesh(bo, True)
BT = BVHTree.FromPolygons(BV, BF, all_triangles=True)
KV, KF = ml.world_mesh(body, True)
KT = BVHTree.FromPolygons(KV, KF, all_triangles=True)
P = np.array([tuple(v) for v in BV])
band = P[(P[:, 2] > SOLE + 1.25) & (P[:, 2] < SOLE + 1.35)]
CY = float((band[:, 1].min() + band[:, 1].max()) / 2)
out(f"torso axis y {CY * 1000:.1f} mm")


def hit(deg, z):
    """The bustier's outer face from outside at angle deg (0 her left, 90 front) and height z, or None."""
    d = Vector((math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0))
    o = Vector((0, CY, z)) + d * .4
    loc, nrm, _, _ = BT.ray_cast(o, -d, .4)
    return loc


def top_z(deg):
    z = SOLE + 1.48
    while z > SOLE + 1.30 and hit(deg, z) is None:
        z -= .001
    lo, hi = z, z + .001
    for _ in range(8):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if hit(deg, m) is not None else (lo, m)
    return lo


# --- stations along the edge, from just past the centre back on her left, round the front, to just before it ---------
angles = [270.25] + list(np.arange(270 + STEP, 270 + 360 - STEP / 2, STEP)) + [629.75]   # the ends butt at the zip
stations = []
for a in angles:
    zt = top_z(a)
    pe = hit(a, zt - .0015)                          # the edge (just under the bead's top)
    pl = hit(a, zt - DEPTH / 2)                     # the bottom of the band on the velvet
    stations.append((a % 360, zt, pe, pl))
# the ends: move the first/last station to END_GAP off the midline (x = 0 at the centre back)
pts_e = [s[2] for s in stations]
tang = []
for k in range(len(stations)):
    a_, b_ = pts_e[max(k - 1, 0)], pts_e[min(k + 1, len(stations) - 1)]
    tang.append((b_ - a_).normalized())

rings = []
inner_skin = []
for k, (a, zt, pe, pl) in enumerate(stations):
    # each section lies in its own radial plane (both points were hit at angle a): sections at different angles meet
    # only at the torso axis, so the band can't fold over itself at the neckline's V or the cups' corners (v1 built
    # them square to the edge: 486 self crossings at the V, the sides and the back)
    u = (pe - pl).normalized()
    radial = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
    # never leaning out more than TILT_MAX from plumb: at the sides the bust's flank below the edge leans out, and the
    # band carried on along it stood off the side as a flat tab (review 1)
    u_up = u                                        # above the edge (below it the band lies on the velvet along u)
    if u.dot(radial) > TILT_MAX:
        u_up = (Vector((0, 0, 1)) * math.sqrt(1 - TILT_MAX ** 2) + radial * TILT_MAX).normalized()
    n = (radial - u * radial.dot(u)).normalized()
    base = pl + n * IN                              # the inner face's foot, on the velvet
    ring_in, ring_out = [], []
    for i in range(NPROF):
        v = DEPTH * i / (NPROF - 1)                 # 0 at the bottom .. DEPTH at the top, along u
        q = base + u * min(v, DEPTH / 2) + u_up * max(0.0, v - DEPTH / 2)
        hl, _, _, dist = KT.find_nearest(q)
        if v > DEPTH / 2 - .002 and hl is not None:  # above the edge: keep off the skin
            out_skin = (q - hl).dot(n)
            if out_skin < SKIN_MIN:
                q = q + n * (SKIN_MIN - out_skin)
        inner_skin.append((q - hl).length if hl is not None else 1)
        s_ = v / DEPTH
        # under the arms the band is flatter (T_SIDE): the crouch folds the armpit onto it (sneak 108 pairs, 11.6 mm
        # into the body at 10 mm, v2) and the hanging arm presses it
        side = math.exp(-((min(abs(a - 0), abs(a - 360), abs(a - 180))) / SIDE_DEG) ** 2)
        Tt = T + (T_SIDE - T) * side
        th = Tt * math.sin(math.pi * s_) ** .55 if 0 < s_ < 1 else 0.0
        ring_in.append(q)
        ring_out.append(q + n * max(th, .0012))
    # close the section: the bottom and top points shared (rounded ends: the outer face meets the inner there)
    ring_out[0] = ring_in[0] + n * .0012
    ring_out[-1] = ring_in[-1] + n * .0012 + u * .0015
    rings.append(ring_out + ring_in[::-1])          # loop: outer bottom->top, inner top->bottom

M = len(rings[0])
verts = [p for r in rings for p in r]
faces = []
for k in range(len(rings) - 1):
    for i in range(M):
        a0, a1 = k * M + i, k * M + (i + 1) % M
        b0, b1 = (k + 1) * M + i, (k + 1) * M + (i + 1) % M
        faces.append((a0, b0, b1, a1))
# end caps at the centre back (fans from a centre point)
for k, flip in ((0, True), (len(rings) - 1, False)):
    c = sum(rings[k], Vector()) / M
    ci = len(verts)
    verts.append(c)
    for i in range(M):
        f = (k * M + i, k * M + (i + 1) % M, ci)
        faces.append(f[::-1] if flip else f)
# winding: the outer face of a middle station must face along n (outward)
k = len(rings) // 2
f0 = faces[k * M + M // 4]
if ml.newell(verts, f0).dot(Vector((verts[f0[0]].x, verts[f0[0]].y - CY, 0))) < 0:
    faces = [f[::-1] for f in faces]
part = ml.Part()
part.add(verts, faces, [TAG_FUR] * len(faces))
o_, tris_n = ml.make_object(NAME, part, COLL, MAT, tag_attr=ATTR)
o_.parent = rig
o_.modifiers.new("Armature", "ARMATURE").object = rig
out(f"{NAME}: {tris_n} triangles, {len(rings)} stations")

# --- checks ------------------------------------------------------------------------------------------------------------
meshes = {NAME: ml.world_mesh(o_, True), BUST: (BV, BF), "body": (KV, KF)}
for extra in ("SE_Skirt", "SE_Belt"):
    if bpy.data.objects.get(extra):
        meshes[extra] = ml.world_mesh(bpy.data.objects[extra], True)
own, pairs = ml.crossings(meshes, against=[NAME])
out(f"crossings: self {own}; between {pairs}")
FP = np.array([tuple(v) for v in verts])
zs = (FP[:, 2] - SOLE) * 100
zt_ = [(s[1] - SOLE) * 100 for s in stations]
out(f"height {zs.min():.1f}-{zs.max():.1f} cm; edge {min(zt_):.1f}-{max(zt_):.1f} cm; inner face to skin min "
    f"{1000 * min(inner_skin):.1f} mm; ends at x {1000 * verts[0].x:+.1f} / {1000 * verts[(len(rings) - 1) * M].x:+.1f} mm")
REPORT.write_text(json.dumps(dict(triangles=tris_n, crossings_self=own, crossings={'+'.join(k): v for k, v in pairs.items()},
                                  height_cm=[round(float(zs.min()), 1), round(float(zs.max()), 1)]), indent=1))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)

if "where=1" in ARGS:
    from collections import Counter
    V_, F_ = ml.world_mesh(o_, True)
    tr = BVHTree.FromPolygons(V_, F_, all_triangles=True)
    cnt = Counter()
    for a, b in tr.overlap(tr):
        if a < b and not set(F_[a]) & set(F_[b]):
            c = sum((V_[i] for i in F_[a]), Vector()) / 3
            cnt[(round(math.degrees(math.atan2(c.y - CY, c.x)) / 5) * 5, round(100 * (c.z - SOLE)))] += 1
    out("self by (deg, cm):", sorted(cnt.items()))
    cnt = Counter()
    for a, b in BT.overlap(tr):
        c = sum((V_[i] for i in F_[b]), Vector()) / 3
        cnt[(round(math.degrees(math.atan2(c.y - CY, c.x)) / 5) * 5, round(100 * (c.z - SOLE)))] += 1
    out("with bustier by (deg, cm):", sorted(cnt.items()))
