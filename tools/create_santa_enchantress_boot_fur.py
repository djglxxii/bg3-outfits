"""Santa's Enchantress boots: the fur cuffs on the boots' tops and the fur bands on the stockings' tops (SE_BootFur).
Stage 3.

Route (pieces.json boot_cuffs, stocking_bands): Sock Hop fur on the shape of Hello Owlie's cuff (HO_BootFur in
tools/create_hello_owlie_boots.py): a fur band folded over the edge it trims and sewn through on both sides, its section
a closed loop (the roll, then its backing over the edge) swept round the leg.
- The boot cuff: 42.3-50.6 cm [pack: boot_cuff], about 18 mm thick at its fullest [pieces.json: 15-25], the roll's outer
  foot on the shaft 0.6 mm off it, over the shaft's rim and down inside it onto the stocking (1.2 mm off it).
- The stocking band: 73.5-78.1 cm [pack: stocking_band], 45 mm [pieces.json], about 10 mm thick [pieces.json: 8-14],
  over the stocking's welt and its top edge.
Each section point is (ref, mm out, z): ref "S" the boot shaft's outer face (above its rim, the rim's ring carried
straight up), "H" the stocking's outer face; z in metres. Section points are [mine] unless marked.

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_boot_fur.py -- [--save]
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
SAVE = "--save" in ARGS
MM = ml.MM
SOLE = -0.00676
COLL, MAT, ATTR = "SE_BootsItem", "SE_Boots", "SE_Region"
TAG_CUFF, TAG_CUFF_BACK, TAG_BAND, TAG_BAND_BACK = 110, 111, 112, 113
NC = 96
REPORT = ROOT / "projects/santa-enchantress-boots/review/stage3-boot-fur.json"


def cm(v):
    return SOLE + v / 100


def left_mesh(name):
    V, F = ml.world_mesh(bpy.data.objects[name], triangles=True)
    F = [f for f in F if all(V[i].x > 0.005 for i in f)]
    return V, F, BVHTree.FromPolygons(V, F, all_triangles=True)


UV_, UF_, UPPER = left_mesh("SE_BootUpper")
HV_, HF_, HOSE = left_mesh("SE_Stocking")
RIM = max(v.z for v in UV_ if v.x > 0.005)
# the rim's height by column: the boot stands tilted 3 degrees toe-up, so its rim is not level [measured]
_zc = SOLE + .423 + .03                                  # the cuff's axis height (the columns are taken round it)
_sel = [v for v in UV_ if v.x > .005 and abs(v.z - _zc) < .004]
_m = Vector((sum(v.x for v in _sel) / len(_sel), sum(v.y for v in _sel) / len(_sel), 0))
RIM_J = np.zeros(NC)
for j_ in range(NC):                                    # the rim in each column: the highest level ray that meets the shaft
    a_ = math.tau * j_ / NC
    d_ = Vector((math.cos(a_), math.sin(a_), 0.0))
    for z_ in np.arange(RIM + .001, RIM - .03, -.00025):
        hit_ = UPPER.ray_cast(Vector((_m.x, _m.y, z_)) + d_ * 0.15, -d_, 0.2)[0]
        if hit_ is not None:
            RIM_J[j_] = z_
            break
    # a narrow peak (the front seam's) between the rays: the highest vertex within 5 mm of the column's line
    c_ = Vector((_m.x, _m.y, 0))
    for v in UV_:
        if v.x > .005 and v.z > RIM_J[j_]:
            w = Vector((v.x - c_.x, v.y - c_.y, 0))
            if w.dot(d_) > 0 and (w - d_ * w.dot(d_)).length < 0.005:
                RIM_J[j_] = v.z
HTOP_ = max(v.z for v in HV_ if v.x > 0.005)
print(f"OUT rim by column: {RIM_J.min():.4f}..{RIM_J.max():.4f}")


class R_:
    """A height over the rim's own top in that column."""
    def __init__(self, dz):
        self.dz = dz

    def __add__(self, dz):
        return R_(self.dz + dz)

    def __sub__(self, dz):
        return R_(self.dz - dz)


def zat(z, j):
    return RIM_J[j] + z.dz if isinstance(z, R_) else z


def middle(z):
    pts = ([v for v in HV_ if abs(v.z - z) < 0.006 and v.x > 0.005]
           or [v for v in UV_ if abs(v.z - z) < 0.004 and v.x > 0.005])
    return Vector((sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), z))


def outer(tree, z, j, mid):
    """The first face met on a ray from outside toward the middle at height z, column j: (point, level outward)."""
    a = math.tau * j / NC
    d = Vector((math.cos(a), math.sin(a), 0.0))
    hit = tree.ray_cast(mid + d * 0.15, -d, 0.2)
    assert hit[0] is not None, f"nothing at z {z:.3f}, column {j}"
    return hit[0], d


AXIS = None


BACK_THIN, BACK_DROP = 0.55, 0.0     # the cuff at the back of the knee: the roll this much thinner, its top this much lower
CUFF_MODE = False                    # (fresh eyes 2026-12-14: the roll sat in the knee's crease; the user: fix it)


def back_w(j):
    """1 at the back of the leg, 0 from the sides forward."""
    s_ = -math.sin(math.tau * j / NC)
    return float(np.clip((s_ - 0.2) / 0.6, 0, 1)) ** 1.5


def ring_point(ref, mm, z, j, mids):
    if CUFF_MODE:
        w_ = back_w(j)
        mm = mm * (1 - BACK_THIN * w_) if mm > 1.5 else mm
        if not isinstance(z, R_) and z > Z0 + .03:        # the fold's top (absolute heights): lowered, kept over the rim
            z = max(z - BACK_DROP * w_, RIM_J[j] + 4.5 * MM + (z - Z1))
    z = zat(z, j)
    if ref == "S":
        # above the rim's top bead: the widest of the shaft's rings in its last 3 mm, carried up (its bead stands out)
        zz = min(z, RIM_J[j] - 3.0 * MM)
        if z > RIM_J[j] - 3.0 * MM:
            best = None
            for z_ in np.linspace(RIM_J[j] - 3.0 * MM, RIM_J[j] - 0.3 * MM, 7):
                h_ = UPPER.ray_cast(AXIS(z_) + Vector((math.cos(math.tau * j / NC), math.sin(math.tau * j / NC), 0)) * 0.15,
                                    -Vector((math.cos(math.tau * j / NC), math.sin(math.tau * j / NC), 0)), 0.2)[0]
                if h_ is not None:
                    r_ = ((h_ - AXIS(z_)) * Vector((1, 1, 0))).length
                    if best is None or r_ > best[0]:
                        best = (r_, z_)
            zz = best[1] if best else zz
        p, d = outer(UPPER, zz, j, AXIS(zz))
        p = Vector((p.x, p.y, z))
        if z > RIM_J[j] and z < HTOP_ - 2.5 * MM:      # above the rim the knee may stand further out than the rim's ring
            h, _ = outer(HOSE, z, j, AXIS(z))
            out_h = ((h - AXIS(z)) * Vector((1, 1, 0))).dot(d) + 1.5 * MM
            out_s = ((p - AXIS(z)) * Vector((1, 1, 0))).dot(d)
            if out_h > out_s:
                p = p + d * (out_h - out_s)
    else:
        zz = min(z, HTOP_ - 2.5 * MM)                 # above the stocking's top: its ring carried straight up
        p, d = outer(HOSE, zz, j, AXIS(zz))
        p = Vector((p.x, p.y, z))
    q = p + d * (mm * MM)
    return Vector((max(q.x, 0.004), q.y, q.z))


def band(section, tags, mids):
    """A closed loop of (ref, mm, z) swept round NC columns: quads wound outward (the loop's own normal)."""
    rows = [[ring_point(r, m, z, j, mids) for j in range(NC)] for r, m, z in section]
    part = ml.Part()
    verts = [p for row in rows for p in row]
    faces, ftags = [], []
    n = len(section)
    # the loop's turning sense in the (out, z) plane, for the winding
    area2 = sum(m1 * zat(z2, 0) * 1000 - m2 * zat(z1, 0) * 1000 for (_, m1, z1), (_, m2, z2) in zip(section, section[1:] + section[:1]))
    for a in range(n):
        b = (a + 1) % n
        for j in range(NC):
            k = (j + 1) % NC
            f = (a * NC + j, a * NC + k, b * NC + k, b * NC + j)
            faces.append(f if area2 > 0 else tuple(reversed(f)))
            ftags.append(tags[a])
    part.add(verts, faces, ftags)
    return part


def dense(section, step=0.005):
    """Rows added along each run longer than `step` in height, at the same offset and reference (straight chords between
    rows far apart sank into the shaft's curve: 1,062 crossings)."""
    out = []
    for (r1, m1, z1), (r2, m2, z2) in zip(section, section[1:] + section[:1]):
        out.append((r1, m1, z1))
        if r1 != r2:
            continue
        za, zb = zat(z1, 0), zat(z2, 0)
        n = int(abs(zb - za) / step)
        for t in np.linspace(0, 1, n + 2)[1:-1]:
            zt = (z1 + (z2 - z1) * t) if not isinstance(z1, R_) and not isinstance(z2, R_) else None
            if zt is None:
                if isinstance(z1, R_) and isinstance(z2, R_):
                    zt = R_(z1.dz + (z2.dz - z1.dz) * t)
                else:
                    continue
            out.append((r1, m1 + (m2 - m1) * t, zt))
    return out


# ---- the boot cuff ----------------------------------------------------------------------------------------------------
Z0, Z1 = cm(42.3), cm(50.6)                            # [pack: boot_cuff]
R = R_(0.0)
CUFF = [("S", 1.0, Z0), ("S", 5.0, Z0 + .002), ("S", 10.5, Z0 + .008), ("S", 14.5, Z0 + .018), ("S", 17.0, Z0 + .032),
        ("S", 18.0, Z0 + .048), ("S", 17.5, R - .004), ("S", 15.0, R + .002), ("S", 11.0, Z1 - .003), ("S", 6.0, Z1 - .0005),
        ("S", 1.0, Z1), ("H", 4.0, Z1 - .0005), ("H", 2.2, Z1 - .003), ("H", 1.4, R + .006),
        ("H", 1.4, R + .0040),                         # the inner foot: on the stocking just over the rim, not inside it
        ("S", -1.0, R + .0034), ("S", 1.0, R + .0026),   # the backing over the rim's top
        ("S", 1.0, R - .010), ("S", 1.0, R - .030), ("S", 1.0, Z0 + .020), ("S", 1.0, Z0 + .006)]
CUFF_TAGS = [TAG_CUFF] * 15 + [TAG_CUFF_BACK] * (len(CUFF) - 15)
def tags_for(section, dense_section, first_back):
    """Each dense row keeps the tag of the section row it follows."""
    out, k = [], 0
    for row in dense_section:
        if k < len(section) and row is section[k]:
            k += 1
        out.append(first_back[0] if k - 1 < first_back[1] else first_back[2])
    return out


_ax = middle(_zc)
AXIS = lambda z: Vector((_ax.x, _ax.y, z))            # noqa: E731
CUFF_D = dense(CUFF)
CUFF_MODE = True
cuff = band(CUFF_D, tags_for(CUFF, CUFF_D, (TAG_CUFF, 14, TAG_CUFF_BACK)), middle)
CUFF_MODE = False

# ---- the stocking band --------------------------------------------------------------------------------------------------
B0, B1 = cm(73.5), cm(78.1)                           # [pack: stocking_band]
HTOP = max(v.z for v in HV_ if v.x > 0.005)                          # the welt's fold
BAND_TOP = min(B1, HTOP + .006)
# a roll on the stocking: its inner face 0.4 mm off the stocking from its foot up, over the welt's top fold, closed there
BAND = [("H", 1.2, B0), ("H", 3.5, B0 + .0015), ("H", 7.0, B0 + .006), ("H", 9.5, B0 + .016), ("H", 10.0, B0 + .028),
        ("H", 9.0, HTOP - .004), ("H", 6.5, BAND_TOP - .002), ("H", 3.0, BAND_TOP), ("H", 0.8, BAND_TOP - .001),
        ("H", 1.2, HTOP + .001), ("H", 1.2, HTOP - .006), ("H", 1.2, B0 + .020), ("H", 1.2, B0 + .006)]   # 1.2: over the stocking's 0.8 mm band step
BAND_TAGS = [TAG_BAND] * 10 + [TAG_BAND_BACK] * (len(BAND) - 10)
_ax = middle(B0 + .01)
BAND_D = dense(BAND)
stock_band = band(BAND_D, tags_for(BAND, BAND_D, (TAG_BAND, 8, TAG_BAND_BACK)), middle)

fur = ml.Part()
fur.extend(cuff)
fur.extend(stock_band)
print("OUT tidy", ml.tidy(fur))
old = bpy.data.objects.get("SE_BootFur")
if old:
    bpy.data.objects.remove(old)
_, tris = ml.make_object("SE_BootFur", ml.pair(fur), COLL, MAT, tag_attr=ATTR, provisional_uv=True)
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True)
          for n in ("SE_BootFur", "SE_BootUpper", "SE_Stocking", "SE_BootStrap", "SE_BootBuckle")}
own, pairs = ml.crossings(meshes)
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, triangles=True)
BF = [f for f in BF if all(0.50 < BV[i].z < 0.90 for i in f)]          # the drawn thigh (the boots hide shins and knees)
skin = len(BVHTree.FromPolygons(*meshes["SE_BootFur"], all_triangles=True).overlap(BVHTree.FromPolygons(BV, BF, all_triangles=True)))
print("OUT tris", tris, "crossings: self", own, "pairs", {f"{a} x {b}": v for (a, b), v in pairs.items()}, "x the thigh", skin)
for (a, b) in pairs:
    ta, tb = (BVHTree.FromPolygons(*meshes[q], all_triangles=True) for q in (a, b))
    Va, Fa = meshes[a]
    c_ = sorted({tuple(round(c, 3) for c in sum((Va[k] for k in Fa[i]), Vector()) / 3) for i, _ in ta.overlap(tb)})
    print(f"OUT   {a} x {b} at", [c for c in c_ if c[0] > 0][:16])
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(tris=tris, rim_z=round(RIM, 4), stocking_top=round(HTOP, 4), crossings_self=own,
                                  crossings_pairs={f"{a} x {b}": v for (a, b), v in pairs.items()}, thigh=skin), indent=1) + "\n",
                  encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)

if "--where" in ARGS:
    for j in (0, 24, 48, 72):
        a_ = math.tau * j / NC
        print(f"OUT column {j}:")
        for (r, m, z) in CUFF:
            CUFF_MODE = True
            p = ring_point(r, m, z, j, middle)
            CUFF_MODE = False
            zz = zat(z, j)
            q, d = outer(UPPER, min(zz, RIM_J[j] - 3 * MM), j, middle(min(zz, RIM_J[j] - 3 * MM)))
            print(f"OUT    {r} {m:5.1f} z {zz:.4f}: radial off the shaft's outer {((p - q) * Vector((1, 1, 0))).dot(d) / MM:6.2f} mm, at ({p.x:.4f}, {p.y:.4f})")
