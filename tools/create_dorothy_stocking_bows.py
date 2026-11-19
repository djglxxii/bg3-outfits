"""Dorothy clothes v2, stage 3a: satin thigh ribbons with bows, on the v2 stockings (original geometry).

Redo of the 2026-11-15 bows to the reference (review/stage1-redo-plan.md, approved 2026-11-18). Sizes come
from the turnaround's front view (art/source/reference/turnaround-landmarks.json, review/
stage2-reference-legs.png) and the photo; [prelim] until the user approves the review sheet.

Each part is laid out in bow-local coordinates (t along the band toward the front, u up, n off the stocking)
and wrapped onto the DOR_Stockings surface, so the band and the tails hug the thigh. t is arc length at its
own height (the thigh narrows from 76 mm toward the bow at the band to 60 mm at the knee). Layers off the
stocking (mm): band 1.5; knot >= 2.5 on the band; loops leave the knot's open ends, >= 3 off the stocking;
tails start gathered inside the knot, leave through a slit along its bottom, flare and settle at 1.5.
Region tags (DOR_Region): 1 band, 2 knot, 3 loops, 4 tails.

Review 2026-11-18 (review/legs-v2-vs-turnaround.png, the photo): the user approved three fixes. The loops
lie on the stocking as puffy rings with their openings showing, about 55 mm tall with the bow, drooping
from the knot (they were flat wings 26 mm tall). The knot moved to 13 deg outer, under the garter clip. The
tails are longer, and the outer one spreads toward the leg's outer side.

Left first: the left leg's faces, then the right's, built the same way in a mirrored frame: face for face,
winding reversed (uvlib.mirror_uvs). The v1 bows are moved to DOR_Garment_v1.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_stocking_bows.py -- [--save]
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
NAME = "DOR_StockingBows"
MM = 0.001

Z_BAND = 0.721            # ribbon centre [prelim]: 314 px in the front view (v1 0.740)
BAND_W = 13 * MM          # [prelim] turnaround 3-4 px (12-17 mm), photo about 13 mm
BAND_N = 1.5 * MM         # band height off the stocking (v1)
GAP = 1.0 * MM            # minimum clearance between ribbon layers (v1)
PHI_BOW = math.radians(167)   # 0 back, 90 outer side, 180 front: knot 13 deg toward the outer side, under the
                              # garter clip (170) [sheet front view 11.5 deg, photo about 15; was 155]
BAND_COLS, BAND_ROWS = 80, 5
# Bow about 11 cm across and 5.5 cm tall (sheet front view 26 x 14 px: 108 x 58 mm, from 12 mm above the band
# centre to 46 below). Each loop is a ribbon swept round a teardrop outline (a0 to a0 + length along t,
# h_in to h_out tall), leaning out of the stocking's plane by `flare` once it leaves the knot (e_knot..e_open
# of the way out); `droop` lowers the far end. [prelim: sizes mine, fitted to the sheet's box]
KNOT = dict(half_t=7.5 * MM, a_u=9.5 * MM, a_n=2.6 * MM, n=5.4 * MM, power=4, sides=24, swell=1.08)
LOOP = dict(a0=5 * MM, length=46 * MM, h_in=8 * MM, h_out=32 * MM, droop=26 * MM, width=13 * MM,
            w_knot=2.5 * MM, flare=math.radians(52), cup=1.5 * MM, n_knot=4.0 * MM, n_in=3.0 * MM,
            e_knot=0.04, e_open=0.30, segments=48, rows=5)
# Tails: the sheet's tail ends at z 0.546 (inner) and 0.526 (outer); the outer one ends near the leg's
# outer side, the inner one near the front centre. `rows` are spacings for a 158 mm tail; the part past
# 30 mm stretches to each tail's length.
TAIL = dict(t0=3.5 * MM, u0=-6.5 * MM, w0=4 * MM, w1=14 * MM, flare=30 * MM,
            notch=12 * MM, settle=(5 * MM, 32 * MM), ripple=0.4 * MM, across=5,
            rows=(0, 1.5, 3, 5, 8, 12, 17, 23, 30, 38, 47, 57, 68, 80, 92, 104, 116, 128, 140, 150, 158),
            spread={1: math.radians(4), -1: math.radians(17)},          # sigma +1 toward the front, -1 outer
            length={1: 170 * MM, -1: 197 * MM})
REGION_BAND, REGION_KNOT, REGION_LOOP, REGION_TAIL = 1, 2, 3, 4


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


archived = archive_v1(NAME)
stock = bpy.data.objects["DOR_Stockings"]
assert stock.get("dor_v2"), "build the v2 stockings first (tools/create_dorothy_stockings.py)"
rig = bpy.data.objects["Armature"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
SV, SF = ml.world_mesh(stock)
s_tree = BVHTree.FromPolygons(SV, SF, all_triangles=False)
X = Vector((1, 0, 0))
BK = Vector((0, -1, 0))


def joint(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


def direction(phi, side):
    return BK * math.cos(phi) + X * (side * math.sin(phi))


_centres = {}


def centre(z, side):
    """Centre of the stocking's horizontal section at z (iterated centroid of ray hits, v1)."""
    key = (round(z, 5), side)
    if key not in _centres:
        sfx = "_L" if side > 0 else "_R"
        hip, knee = joint("Hip" + sfx), joint("Knee" + sfx)
        c = hip.lerp(knee, (hip.z - z) / (hip.z - knee.z))
        c.z = z
        for _ in range(3):
            hits = [h for h in (s_tree.ray_cast(c, direction(math.tau * k / 72, side), 0.3)[0] for k in range(72))
                    if h is not None]
            c = sum(hits, Vector()) / len(hits)
            c.z = z
        _centres[key] = c
    return _centres[key]


def surf(side, phi, z, n):
    c = centre(z, side)
    d = direction(phi, side)
    hit = s_tree.ray_cast(c, d, 0.3)[0]
    if hit is None:
        raise RuntimeError(f"no stocking surface at phi={math.degrees(phi):.0f} z={z:.3f}")
    return hit + d * n


_radius = {}


def radius(side, z):
    """The stocking's radius toward the bow at z, sampled every millimetre and interpolated."""
    k = z / MM
    lo = math.floor(k)
    rs = []
    for key in ((side, lo), (side, lo + 1)):
        if key not in _radius:
            zz = key[1] * MM
            _radius[key] = (surf(side, PHI_BOW, zz, 0) - centre(zz, side)).length
        rs.append(_radius[key])
    return rs[0] + (rs[1] - rs[0]) * (k - lo)


def local(side, t, u, n):
    """Bow-local (t along the band toward the front, u up from the band centre, n off the stocking) to world.
    t is arc length round the leg at the point's own height."""
    z = Z_BAND + u
    return surf(side, PHI_BOW + t / radius(side, z), z, n)


def floor_n(u):
    """Lowest n a ribbon layer may take at height u: GAP above the band, or the band's own height elsewhere."""
    return BAND_N + GAP if abs(u) <= BAND_W / 2 + GAP else BAND_N


def build(side, verts, faces, tags, spans):
    """One leg's band, knot, loops and tails, in a fixed order. spans: (name, first face, end face)."""
    def add(p):
        verts.append(p)
        return len(verts) - 1

    def grid(rows, region, closed, name):
        f0 = len(faces)
        for a, b in zip(rows, rows[1:]):
            n = len(a) if closed else len(a) - 1
            for j in range(n):
                k = (j + 1) % len(a)
                faces.append((a[j], a[k], b[k], b[j]))
                tags.append(region)
        spans.append((name, f0, len(faces)))

    # Band all the way round.
    rows = [[add(surf(side, PHI_BOW + math.tau * j / BAND_COLS, Z_BAND + u, BAND_N)) for j in range(BAND_COLS)]
            for u in [-BAND_W / 2 + BAND_W * i / (BAND_ROWS - 1) for i in range(BAND_ROWS)]]
    grid(rows, REGION_BAND, True, "band")

    # Knot: a boxy tube along t on the band, open at both ends (loops) and along the bottom (tails).
    k = KNOT
    slit = k["sides"] * 3 // 4                   # the section's bottom vertex is left out: the tails' slit
    rings = []
    for t, swell in ((-k["half_t"], 1.0), (-k["half_t"] / 2, (1 + k["swell"]) / 2), (0.0, k["swell"]),
                     (k["half_t"] / 2, (1 + k["swell"]) / 2), (k["half_t"], 1.0)):
        ring = []
        for i in range(k["sides"]):
            if i == slit:
                ring.append(None)
                continue
            a = math.tau * i / k["sides"]
            c, s = math.cos(a), math.sin(a)
            sn = math.copysign(abs(c) ** (2 / k["power"]), c) * k["a_n"] * swell
            su = math.copysign(abs(s) ** (2 / k["power"]), s) * k["a_u"] * swell
            ring.append(add(local(side, t, su, k["n"] + sn)))
        rings.append(ring)
    f0 = len(faces)
    for a, b in zip(rings, rings[1:]):
        for i in range(k["sides"]):
            j = (i + 1) % k["sides"]
            if slit in (i, j):
                continue
            faces.append((a[i], a[j], b[j], b[i]))
            tags.append(REGION_KNOT)
    spans.append(("knot", f0, len(faces)))

    # Two loops: a ribbon swept round a teardrop outline in the stocking's tangent plane (t, u), its narrow
    # end gathered inside the knot. Across its width the ribbon leans out of that plane by `flare` (and
    # cups by `cup`), so from the front each loop reads as a puffy ring with its opening showing (sheet and
    # photo), and from the side it stands about 11 mm off the stocking. Inside the knot it is a narrow strip
    # standing straight out, clear of the knot's walls and of the tails below it.
    lp = LOOP
    for sigma in (1, -1):
        def outline(s):
            e = (1 - math.cos(s)) / 2                       # 0 inside the knot, 1 at the loop's far end
            half = lp["h_in"] / 2 + (lp["h_out"] - lp["h_in"]) / 2 * abs(math.sin(s / 2))   # sqrt(e)
            return sigma * (lp["a0"] + lp["length"] * e), half * math.sin(s) - lp["droop"] * e * e, e
        cols = []
        for i in range(lp["segments"]):
            s = math.tau * i / lp["segments"]
            t, u, e = outline(s)
            (ta, ua, _), (tb, ub, _) = outline(s - 1e-4), outline(s + 1e-4)
            ln = math.hypot(tb - ta, ub - ua)
            # Outward in the plane: the outline runs clockwise for sigma +1, anticlockwise for -1.
            mt, mu = -sigma * (ub - ua) / ln, sigma * (tb - ta) / ln
            g = ml.smoothstep(lp["e_knot"], lp["e_open"], e)
            ww = lp["w_knot"] + (lp["width"] - lp["w_knot"]) * g
            th = lp["flare"] * g
            n_in = lp["n_knot"] + (lp["n_in"] - lp["n_knot"]) * g
            col = []
            for r in range(lp["rows"]):
                f = r / (lp["rows"] - 1)
                cup = lp["cup"] * math.sin(math.pi * f) * g
                m_off = f * ww * math.sin(th) - cup * math.cos(th)
                n = n_in + f * ww * math.cos(th) + cup * math.sin(th)
                uu = u + mu * m_off
                col.append(add(local(side, t + mt * m_off, uu, max(floor_n(uu), n))))
            cols.append(col)
        f0 = len(faces)
        for i in range(lp["segments"]):
            a, b = cols[i], cols[(i + 1) % lp["segments"]]
            for r in range(lp["rows"] - 1):
                faces.append((a[r], b[r], b[r + 1], a[r + 1]))
                tags.append(REGION_LOOP)
        spans.append((f"loop{sigma:+d}", f0, len(faces)))

    # Two tails: gathered inside the knot, out through the bottom slit, flaring and settling onto the
    # stocking, with V-cut ends. They diverge enough never to overlap each other.
    tl = TAIL
    for sigma in (1, -1):
        alpha = tl["spread"][sigma]
        d = (sigma * math.sin(alpha), -math.cos(alpha))
        q = (math.cos(alpha), sigma * math.sin(alpha))
        s0, s1 = tl["settle"]
        stretch = (tl["length"][sigma] / MM - 30) / (tl["rows"][-1] - 30)
        rows = []
        for i, s_mm in enumerate(tl["rows"]):
            s = (s_mm if s_mm <= 30 else 30 + (s_mm - 30) * stretch) * MM
            w = tl["w0"] + (tl["w1"] - tl["w0"]) * ml.smoothstep(0, 1, s / tl["flare"])
            if s <= s0:
                n = k["n"]
            elif s < s1:
                n = BAND_N + (k["n"] - BAND_N) * (1 - ml.smoothstep(0, 1, (s - s0) / (s1 - s0)))
            else:
                n = BAND_N + tl["ripple"] * math.sin(math.pi * (s - s1) / (40 * MM)) ** 2
            last = i == len(tl["rows"]) - 1
            row = []
            for c in range(tl["across"]):
                f = c / (tl["across"] - 1) - 0.5
                along = s - (tl["notch"] * (1 - 2 * abs(f)) if last else 0.0)
                t = sigma * tl["t0"] + d[0] * along + q[0] * f * w
                u = tl["u0"] + d[1] * along + q[1] * f * w
                row.append(add(local(side, t, u, n)))
            rows.append(row)
        f0 = len(faces)
        for a, b in zip(rows, rows[1:]):
            for r in range(tl["across"] - 1):
                faces.append((a[r], a[r + 1], b[r + 1], b[r]))
                tags.append(REGION_TAIL)
        spans.append((f"tail{sigma:+d}", f0, len(faces)))


verts, faces, tags, spans = [], [], [], []
build(1, verts, faces, tags, spans)
n_left = len(faces)
build(-1, verts, faces, tags, spans)
assert len(faces) == 2 * n_left

# Drop the knot's unused slit vertices.
used = sorted({i for f in faces for i in f})
remap = {old: new for new, old in enumerate(used)}
verts = [verts[i] for i in used]
faces = [tuple(remap[i] for i in f) for f in faces]

# Orient the left leg's parts outward (away from the leg for the band and tails; for the tubes, their face
# furthest from the leg), then give the right leg the same faces reversed.
FLAT = Vector((1, 1, 0))
c_left = centre(Z_BAND, 1)
for name, f0, f1 in spans[:len(spans) // 2]:
    pf = range(f0, f1)
    if name in ("band",) or name.startswith("tail"):
        probe = pf[len(pf) // 2]
    else:
        probe = max(pf, key=lambda f: sum(((verts[i] - c_left) * FLAT).length for i in faces[f]))
    fc = sum((verts[i] for i in faces[probe]), Vector()) / len(faces[probe])
    flip = ml.newell(verts, faces[probe]).dot((fc - c_left) * FLAT) < 0
    for f in pf:                                 # mirroring reverses orientation: exactly one side is flipped
        g = f if flip else f + n_left
        faces[g] = tuple(reversed(faces[g]))
# Check: each right face, mirrored across x, faces the same way as its left face.
bad = 0
for f in range(n_left):
    nl_ = ml.newell(verts, faces[f])
    nr = ml.newell(verts, faces[f + n_left])
    if nl_.length > 1e-12 and Vector((-nr.x, nr.y, nr.z)).dot(nl_) <= 0:
        bad += 1
assert bad == 0, f"{bad} right faces don't mirror their left faces"

part = ml.Part()
part.add(verts, faces, tags)
obj, tris = ml.make_object(NAME, part, "DOR_Garment", "DOR_Outfit", tag_attr="DOR_Region")
obj["dor_v2"] = True

V, T = ml.world_mesh(obj, triangles=True)
meshes = {NAME: (V, T), "DOR_Stockings": ml.world_mesh(stock, triangles=True)}
for other in ("DOR_Garters", "DOR_GarterHardware"):
    if bpy.data.objects.get(other) is not None:
        meshes[other] = ml.world_mesh(bpy.data.objects[other], triangles=True)
own, pairs = ml.crossings(meshes)
gaps = []
for v in V:
    hit, normal, _, _ = s_tree.find_nearest(v)
    gaps.append((v - hit).dot(normal) / MM)
print("OUT v1 archived" if archived else "OUT v1 already archived")
print(f"OUT tris {tris} ({tris // 2} a leg) verts {len(V)} parts {[s[0] for s in spans[:len(spans) // 2]]}")
print(f"OUT self crossings {own}; pairs {pairs or 'none'}")
print(f"OUT gap to stocking mm min {min(gaps):.2f} max {max(gaps):.2f}")
# The left bow's size seen from the front (x, z), and where each tail ends round the leg.
left = {name: [part.verts[i] for f in range(f0, f1) for i in part.faces[f]]
        for name, f0, f1 in spans[:len(spans) // 2]}
bow = left["knot"] + left["loop+1"] + left["loop-1"]
print("OUT bow L: %.0f mm wide, %.0f mm tall (z %.3f..%.3f); loops stand %.1f mm off the stocking" % (
    (max(v.x for v in bow) - min(v.x for v in bow)) / MM, (max(v.z for v in bow) - min(v.z for v in bow)) / MM,
    min(v.z for v in bow), max(v.z for v in bow),
    max((v - s_tree.find_nearest(v)[0]).length for v in left["loop+1"] + left["loop-1"]) / MM))
for name in ("tail+1", "tail-1"):
    end = min(left[name], key=lambda v: v.z)
    c = centre(end.z, 1)
    phi = math.degrees(math.atan2(end.x - c.x, -(end.y - c.y)))
    print(f"OUT {name} ({'front' if name == 'tail+1' else 'outer'}): lowest z {end.z:.3f}, end at phi {phi:.0f}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
