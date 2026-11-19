"""Dorothy clothes v2, stage 3a: thigh-high stockings for HUM_F with a lace welt and a footless cuff.

Redo of the 2026-11-15 stockings to the reference (projects/dorothy-outfit/review/stage1-redo-plan.md,
approved 2026-11-18). Heights come from the turnaround's front view, read on grid crops and scaled between
the crotch (z 0.95) and the knee joint (z 0.563): art/source/reference/turnaround-landmarks.json and
review/stage2-reference-legs.png. All are [prelim] until the user approves the review sheet.

Construction, per leg:
- a lace welt (region 2) from the scalloped top down to under the thigh ribbon. It is a single layer: the
  scallops and holes are cut out by alpha at stage 6, and skin shows through them (the thigh isn't masked).
- the knit leg (region 1), fitted ring by ring, bridging hollows.
- the footless cuff (region 3) inside the boot shaft, rolled like v1's.
Rings are the convex hull of the body's section in each ring's plane, pushed out by the offset, with
columns spaced evenly along the outline. Below z 0.30 every vertex is held inside the v1 stocking's surface,
frozen in projects/dorothy-boots/art/source/stocking-under-boots.json, so the finished boots keep their
clearance.

Left first: the left leg's faces, then the right leg's, built in its own side-local frame (x mirrored) and
fitted to its own side of the body, face for face with reversed winding (uvlib.mirror_uvs).

Folds (v3, 2026-11-19; references/folds.md): the garter clip pulls the welt's top edge up 10 mm into a peak
that falls off either side (CLIP_PEAK, CLIP_FALL), and the thigh ribbon cinches the stocking 1 mm (PINCH).
The knee's creases, the pull lines under the clip and the hole stretch in the welt's net are in the normal
map (texture_dorothy_outfit.py TEX_FOLDS, PULL). create_dorothy_garters.py follows the measured peak.

The v1 stocking, when present, is moved to the hidden collection DOR_Garment_v1 as v1_DOR_Stockings.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_stockings.py -- [--save]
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
NAME = "DOR_Stockings"
MM = 0.001

# Heights [prelim, turnaround front view, crotch 259 px = 0.95, knee 352 px = 0.563, 4.2 mm/px].
Z_TOP = 0.778          # scallop peaks; stocking top read at 300.8 px = 0.776, the alpha valleys sit ~5 mm lower
Z_WELT = 0.724         # lace welt to knit join, hidden under the ribbon (centre 0.721, 13 mm wide)
Z_END = 0.088          # footless: as v1 (7 mm below the lowest shins vertex, inside the boot shaft)
CUFF = 0.012           # as v1
COLS = 40              # thigh ~0.50 m round: 12.5 mm; knee ~0.36 m: 9 mm (docs: ~1 cm at joints) [mine]
RAYS = 120
OFF_THIGH, OFF_LOW, CUFF_EXTRA = 4.0 * MM, 3.0 * MM, 1.2 * MM      # as v1 (approved 2026-11-15)
MIN_CLEAR = 2.5 * MM   # as v1
CONCAVE_K = 4.0        # as v1: allowed lengthwise concavity (1/m)
Z_HOLD, Z_FREE = 0.25, 0.30   # below Z_HOLD the stocking stays inside v1's surface; blended up to Z_FREE
STEPS = ((0.67, 0.011), (0.44, 0.009), (0.21, 0.013), (0.0, 0.015))   # row step below each z [mine]
WELT_STEP = 0.0075
REGION_KNIT, REGION_WELT, REGION_CUFF = 1, 2, 3
X = Vector((1.0, 0.0, 0.0))
# Folds (2026-11-19, the user: "fabric creases around joints"; the photo): the garter clip pulls the welt's
# top up into a peak, which scoops down either side, and the thigh ribbon cinches the stocking. The knee and
# the boot collar's bunching go in the normal map (stage 6).
CLIP_PHI = math.radians(170)   # create_dorothy_garters.py PHI (0 back, 90 outer, 180 front)
CLIP_PEAK = 10 * MM            # the top edge at the clip rises this much [photo: the edge ~13 px (about 10 mm)
                               # higher at the clip than at the thigh's sides]
CLIP_FLAT = 6 * MM             # under the clip's plate (15 mm wide) the edge is level
CLIP_FALL = 28 * MM            # then falls off as exp(-arc / CLIP_FALL): 4.4 mm up 30 mm away [mine]
CLIP_COLS = (1.5, 15 * MM)     # welt columns crowd toward the clip: density bump (height, sigma); 5.6 mm
                               # apart there, 14 mm elsewhere, one column on the clip [mine]
PINCH = 1.0 * MM               # the ribbon (create_dorothy_stocking_bows.py Z_BAND 0.721, 13 mm) cinches the
PINCH_HALF = 11 * MM           # stocking: in by PINCH at its centre, cos^2 to nothing PINCH_HALF away [mine]
Z_BAND = 0.721

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")


# ------------------------------------------------------------------------------- keep v1 for comparison
def archive_v1(name):
    obj = bpy.data.objects.get(name)
    if obj is None or obj.get("dor_v2"):
        return False
    coll = bpy.data.collections.get("DOR_Garment_v1")
    if coll is None:
        coll = bpy.data.collections.new("DOR_Garment_v1")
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
    obj.hide_render = True
    obj.hide_viewport = True
    return True


archived = archive_v1(NAME)

mw = body.matrix_world
BV = [mw @ v.co for v in body.data.vertices]
body.data.calc_loop_triangles()
bvh = BVHTree.FromPolygons(BV, [tuple(t.vertices) for t in body.data.loop_triangles], all_triangles=True)
BVN = np.array([tuple(v) for v in BV])
_frozen = json.loads((ROOT / "projects/dorothy-boots/art/source/stocking-under-boots.json").read_text())
V1_LOW = BVHTree.FromPolygons([Vector(v) for v in _frozen["verts"]], [tuple(t) for t in _frozen["tris"]],
                              all_triangles=True)


def joint(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


def cast(S, Bk, Xs, maxd, slab):
    """Section points in the ring's horizontal plane; `slab` adds planes above and below, projected onto
    it, so a ring encloses the body up to halfway to its neighbours (v1)."""
    pts = []
    for shift in slab:
        base = S + Vector((0, 0, shift))
        for k in range(RAYS):
            a = math.tau * k / RAYS
            hit = bvh.ray_cast(base, Bk * math.cos(a) + Xs * math.sin(a), maxd)[0]
            if hit is not None:
                q = hit - base
                pts.append((round(q.dot(Bk), 6), round(q.dot(Xs), 6)))
    return pts


def column_arcs(cum_total, s_clip, bump):
    """Arc positions of the COLS columns along an outline cum_total long: one on the clip (s_clip), column 0
    near the back, spacing even, or crowding toward the clip by the density 1 + h exp(-((s - s_clip)/sigma)^2/2)
    when bump=(h, sigma)."""
    s = np.linspace(0.0, cum_total, 4001)
    h, sig = bump if bump else (0.0, 1.0)
    d = (s - s_clip + cum_total / 2) % cum_total - cum_total / 2
    rho = 1 + h * np.exp(-0.5 * (d / sig) ** 2)
    U = np.concatenate([[0.0], np.cumsum(0.5 * (rho[1:] + rho[:-1]) * np.diff(s))])
    jc = round(COLS * s_clip / cum_total) % COLS
    uc = float(np.interp(s_clip, s, U))
    u = (uc + (np.arange(COLS) - jc) * U[-1] / COLS) % U[-1]
    return np.interp(u, U, s)


def fit(S, side, slab, bump=None):
    """A ring at S.z: convex hull of the section, recentred, columns evenly spaced along the outline (one on
    the garter clip's angle; crowding toward it by `bump`, see column_arcs)."""
    Bk, Xs = Vector((0, -1, 0)), X * side
    for _ in range(3):
        hull = ml.hull2d(cast(S, Bk, Xs, 0.20, slab))
        ca, cb = ml.poly_centroid(hull)
        S = S + Bk * ca + Xs * cb
    hull = ml.hull2d(cast(S, Bk, Xs, 0.20, slab))
    dense = [math.tau * k / 720 for k in range(720)]
    rr = [ml.ray_poly((0.0, 0.0), (math.cos(a), math.sin(a)), hull) for a in dense]
    pts = [(r * math.cos(a), r * math.sin(a)) for r, a in zip(rr, dense)]
    cum = [0.0]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        cum.append(cum[-1] + math.dist(p, q))
    s_clip = float(np.interp(CLIP_PHI, dense + [math.tau], cum))
    phi = [float(np.interp(a, cum, dense + [math.tau])) for a in column_arcs(cum[-1], s_clip, bump)]
    r = [ml.ray_poly((0.0, 0.0), (math.cos(a), math.sin(a)), hull) for a in phi]
    return {"S": S, "Bk": Bk, "Xs": Xs, "phi": phi, "r": r}


def levels():
    """(z, region, extra offset), top down. The welt rows are even; the leg's follow STEPS."""
    out = []
    n = max(2, round((Z_TOP - Z_WELT) / WELT_STEP))
    for i in range(n + 1):
        out.append((Z_TOP - (Z_TOP - Z_WELT) * i / n, REGION_WELT, 0.0))
    z = Z_WELT
    z_low = Z_END + CUFF + 0.004
    while z > z_low + 1e-6:
        step = next(s for zz, s in STEPS if z > zz)
        z = max(z - step, z_low)
        out.append((z, REGION_KNIT, 0.0))
    out += [(Z_END + CUFF, REGION_CUFF, CUFF_EXTRA), (Z_END, REGION_CUFF, CUFF_EXTRA)]
    return out


def leg_centre(z, sfx):
    hip, knee, ankle = joint("Hip" + sfx), joint("Knee" + sfx), joint("Ankle" + sfx)
    a, b = (hip, knee) if z >= knee.z else (knee, ankle)
    return a.lerp(b, (a.z - z) / (a.z - b.z))


def offset_for(z, extra):
    return OFF_LOW + (OFF_THIGH - OFF_LOW) * ml.smoothstep(0.50, 0.56, z) + extra


def bridge_lengthwise(rings):
    """v1: lift radii so the leg's lengthwise profile is never more concave than CONCAVE_K."""
    s = [0.0]
    for a, b in zip(rings, rings[1:]):
        s.append(s[-1] + (b["S"] - a["S"]).length)
    R = np.array([ring["r"] for ring in rings])
    R0 = R.copy()
    for _ in range(60):
        for i in range(1, len(rings) - 1):
            f = (s[i] - s[i - 1]) / (s[i + 1] - s[i - 1])
            slack = 0.5 * CONCAVE_K * (s[i] - s[i - 1]) * (s[i + 1] - s[i])
            R[i] = np.maximum(R[i], R[i - 1] * (1 - f) + R[i + 1] * f - slack)
    for ring, row in zip(rings, R):
        ring["r"] = list(row)
    return float((R - R0).max())


def build_leg(side, part):
    """One leg into `part` (left: outward faces; right: the same faces reversed, built mirrored)."""
    sfx = "_L" if side > 0 else "_R"
    lv = levels()
    zs = [z for z, _, _ in lv]
    rings = []
    for i, (z, region, extra) in enumerate(lv):
        above = (zs[i - 1] - z) / 2 if i > 0 else 0.0
        below = (z - zs[i + 1]) / 2 if i + 1 < len(zs) else 0.0
        ring = fit(leg_centre(z, sfx), side, (-below, 0.0, above), CLIP_COLS if region == REGION_WELT else None)
        ring["S"].z = z
        ring.update(region=region, extra=extra)
        rings.append(ring)
    lift = bridge_lengthwise(rings)
    rows = []

    def add_ring(S, ring, radii):
        rows.append([part.add([S + (ring["Bk"] * math.cos(p) + ring["Xs"] * math.sin(p)) * r], [])
                     for p, r in zip(ring["phi"], radii)])

    for ring in rings:
        add_ring(ring["S"], ring, [r + offset_for(ring["S"].z, ring["extra"]) for r in ring["r"]])
    # Rolled lower edge inside the boot (v1): the fold, then an inner lip turning back up.
    end = rings[-1]
    end_r = [r + offset_for(Z_END, end["extra"]) for r in end["r"]]
    add_ring(end["S"] + Vector((0, 0, -0.0011)), end, [r - 0.0012 for r in end_r])
    add_ring(end["S"] + Vector((0, 0, 0.0016)), end, [r - 0.0026 for r in end_r])
    regions = [ring["region"] for ring in rings] + [REGION_CUFF, REGION_CUFF]
    for n, (a, b) in enumerate(zip(rows, rows[1:])):
        tag = regions[n + 1]                      # a band takes its lower row's region: the welt ends at Z_WELT
        for j in range(COLS):
            k = (j + 1) % COLS
            f = (a[j], b[j], b[k], a[k])          # outward for the left leg (phi runs back -> outer -> front)
            part.faces.append(f if side > 0 else tuple(reversed(f)))
            part.tags.append(tag)
    return rows, rings, lift


part = ml.Part()
legs = []
for side in (1, -1):
    f0 = len(part.faces)
    rows, rings, lift = build_leg(side, part)
    legs.append(dict(side=side, f0=f0, f1=len(part.faces), rows=rows, rings=rings, lift=lift))
verts = part.verts
faces = part.faces


# ------------------------------------------------------------------------------- fitting passes (v1)
def clearance_pass():
    moved = 0
    for i, co in enumerate(verts):
        point, normal, _, _ = bvh.find_nearest(co)
        d = (co - point).dot(normal)
        if d < MIN_CLEAR:
            verts[i] = co + normal * (MIN_CLEAR - d)
            moved += 1
    return moved


fixed = set()
for leg in legs:
    for row in leg["rows"][:1] + leg["rows"][-3:]:      # the top edge and the rolled cuff stay as built
        fixed.update(row)
nb = [set() for _ in verts]
for f in faces:
    for a, b in zip(f, f[1:] + f[:1]):
        nb[a].add(b)
        nb[b].add(a)
free = [i for i in range(len(verts)) if i not in fixed]
nbl = [list(s) for s in nb]


def taubin(rounds, lam=0.5, mu=-0.53):
    P = np.array([tuple(v) for v in verts])
    for _ in range(rounds):
        for factor in (lam, mu):
            avg = np.array([P[nbl[i]].mean(axis=0) for i in free])
            P[free] += factor * (avg - P[free])
    for i in free:
        verts[i] = Vector(P[i])


pushed = clearance_pass()
taubin(10)
pushed += clearance_pass()

covered = BVN[(BVN[:, 2] < Z_WELT) & (BVN[:, 2] > Z_END + 0.004)]
poke_rounds = []
for _ in range(8):
    gtree = BVHTree.FromPolygons(verts, faces, all_triangles=False)
    shift, pokes = {}, 0
    for p in covered:
        point = Vector(p)
        hit, normal, face, dist = gtree.find_nearest(point)
        if hit is None or dist > 0.03:
            continue
        out = (point - hit).dot(normal)
        if out > -0.0015:
            pokes += 1
            for vi in faces[face]:
                shift[vi] = max(shift.get(vi, 0.0), out + 0.0025)
    poke_rounds.append(pokes)
    if not pokes:
        break
    for vi, amount in shift.items():
        point, normal, _, _ = bvh.find_nearest(verts[vi])
        verts[vi] = verts[vi] + normal * amount
    taubin(1)
    clearance_pass()


# ------------------------------------------------------------------------------- hold inside v1 below the boots
def hold_inside_v1():
    """Below Z_FREE, pull each vertex in along its ring's radius to the v1 surface (fully below Z_HOLD,
    allowing a growing excess up to Z_FREE). The boots were shaped around v1. Returns the largest pull, mm."""
    worst = 0.0
    for leg in legs:
        for row, ring in zip(leg["rows"], leg["rings"] + [leg["rings"][-1]] * 2):
            C = Vector((ring["S"].x, ring["S"].y, 0.0))
            for vi in row:
                v = verts[vi]
                if v.z >= Z_FREE:
                    continue
                c = Vector((C.x, C.y, v.z))
                d = (v - c)
                r = d.length
                if r < 1e-6:
                    continue
                d /= r
                r1, origin, left = None, c.copy(), 0.25      # the outermost v1 surface (past the cuff's lip)
                while left > 0:
                    hit, _, _, dist = V1_LOW.ray_cast(origin, d, left)
                    if hit is None:
                        break
                    r1 = (hit - c).length
                    left -= dist + 1e-5
                    origin = hit + d * 1e-5
                if r1 is None:
                    continue
                allow = r1 + max(0.0, r - r1) * ml.smoothstep(Z_HOLD, Z_FREE, v.z)
                if r > allow:
                    worst = max(worst, r - allow)
                    verts[vi] = c + d * allow
    return worst / MM


def welt_pull():
    """The clip's pull and the ribbon's cinch, after the fitting passes (Taubin would soften the peak). Welt
    rows rise by the top edge's lift at their column, fading linearly to nothing at the ribbon (Z_WELT); rows
    round the ribbon move in toward the leg's axis. Returns the top edge's lift at the clip, mm."""
    peak = 0.0
    for leg in legs:
        for row, ring in zip(leg["rows"], leg["rings"]):
            z0 = ring["S"].z
            t = (Z_TOP - z0) / (Z_TOP - Z_WELT)
            lift_row = 1 - t if 0.0 <= t <= 1.0 else 0.0
            pinch = PINCH * math.cos(0.5 * math.pi * min(1.0, abs(z0 - Z_BAND) / PINCH_HALF)) ** 2
            if not lift_row and not pinch:
                continue
            C = ring["S"]
            ref = None
            for vi, ph in zip(row, ring["phi"]):
                v = verts[vi]
                radial = Vector((v.x - C.x, v.y - C.y, 0.0))
                if ref is None:
                    hull_r = [r for r in ring["r"]]
                    circ = sum(math.dist((math.cos(a) * ra, math.sin(a) * ra), (math.cos(b) * rb, math.sin(b) * rb))
                               for a, ra, b, rb in zip(ring["phi"], hull_r, ring["phi"][1:] + ring["phi"][:1],
                                                       hull_r[1:] + hull_r[:1]))
                    ref = circ / math.tau
                arc = abs(math.remainder(ph - CLIP_PHI, math.tau)) * ref
                lift = CLIP_PEAK * math.exp(-max(0.0, arc - CLIP_FLAT) / CLIP_FALL)
                v = v + Vector((0.0, 0.0, lift * lift_row))
                if pinch and radial.length > 1e-6:
                    v = v - radial.normalized() * pinch
                verts[vi] = v
                peak = max(peak, lift * lift_row)
    return peak / MM


welt_peak_mm = welt_pull()
pushed += clearance_pass()
held_mm = hold_inside_v1()


def reroll_cuff():
    """Rebuild the rolled lower edge from the held end ring, so the fold and the lip stay inside it."""
    for leg in legs:
        end, fold, lip = leg["rows"][-3:]
        C = sum((verts[i] for i in end), Vector()) / COLS
        for e, f_, l_ in zip(end, fold, lip):
            v = verts[e]
            radial = Vector(((v - C).x, (v - C).y, 0.0)).normalized()
            verts[f_] = v + radial * -0.0012 + Vector((0, 0, -0.0011))
            verts[l_] = v + radial * -0.0026 + Vector((0, 0, 0.0016))


reroll_cuff()

# ------------------------------------------------------------------------------- object and checks
for leg, side in zip(legs, (1, -1)):                    # outward check on a welt face of each leg
    f = faces[leg["f0"] + 2 * COLS + COLS // 2]
    n = ml.newell(verts, f)
    c = sum((verts[i] for i in f), Vector()) / len(f)
    axis = sum((verts[i] for i in leg["rows"][2]), Vector()) / COLS
    assert n.dot(c - axis) > 0, f"leg {side}: faces point inward"
nl = legs[0]["f1"]
assert legs[1]["f1"] - legs[1]["f0"] == nl, "left and right legs differ in face count"

obj, tris = ml.make_object(NAME, part, "DOR_Garment", "DOR_Outfit", tag_attr="DOR_Region")
obj["dor_v2"] = True
obj.data.materials[0].diffuse_color = (0.92, 0.92, 0.95, 1.0)

V, T = ml.world_mesh(obj, triangles=True)
own, _ = ml.crossings({NAME: (V, T)})
stree = BVHTree.FromPolygons(V, T, all_triangles=True)
body_cross = len(stree.overlap(bvh))
offs = ml.skin_offsets(V, bvh)
welt = [i for i, v in enumerate(V) if v.z > Z_WELT - 0.002]
print("OUT v1 archived" if archived else "OUT v1 already archived")
print(f"OUT tris {tris} ({tris // 2} a leg) verts {len(V)} rows {len(legs[0]['rows'])} cols {COLS}")
print(f"OUT self crossings {own[NAME]} body crossings {body_cross} pushed {pushed} pokes {poke_rounds} "
      f"bridge lift mm {[round(l['lift'] * 1000, 1) for l in legs]} held inside v1 (max pull mm) {held_mm:.2f}")
print("OUT offset mm p1 %.1f p5 %.1f median %.1f p95 %.1f max %.1f" % tuple(np.percentile(offs, [1, 5, 50, 95, 100])))
print("OUT welt offset mm p5 %.1f median %.1f" % tuple(np.percentile(offs[welt], [5, 50])))
top_z = [V[i].z for i in range(len(V)) if V[i].x > 0 and V[i].z > Z_TOP - 0.001]
print(f"OUT welt top z min {min(top_z):.4f} max {max(top_z):.4f} (clip peak {welt_peak_mm:.1f} mm); ribbon pinch "
      f"{PINCH / MM:.1f} mm")

# The boots, against what stays visible of the new stocking (z < 0.35), as the boots' own report does.
vis = [t for t in T if all(V[i].z < 0.35 for i in t)]
vtree = BVHTree.FromPolygons(V, vis, all_triangles=True)
boot_report = {}
for bn in ("DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings", "DOR_BootEyelets", "DOR_BootLaces"):
    bo = bpy.data.objects.get(bn)
    if bo is None:
        continue
    BVb, BTb = ml.world_mesh(bo, triangles=True)
    hits = len(BVHTree.FromPolygons(BVb, BTb, all_triangles=True).overlap(vtree))
    d, p = ml.clearance([v for v in BVb if v.z < 0.30], vtree)
    boot_report[bn] = (hits, round(d, 2), tuple(round(c, 3) for c in p))
print("OUT boots vs new stocking (crossings, min mm, where):", boot_report)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
