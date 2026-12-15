"""Santa's Enchantress skirt: the velvet belt loops (SE_BeltLoops). Stage 3: shapes only.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_belt_loops.py -- [--save]

Route (pieces.json belt_loops): Derethee's belt loops (tools/create_dorothy_hardware.py, passed in game): a strap of
rectangular section with hard edges, capped, its two ends sewn on the garment, standing over the belt by the belt's
gap, its thickness and a loop gap, along a path of rounded bends (LOOP_PATH there). Here the belt is not built yet:
the loops stand over the belt the pieces file places (50 mm, front 104.5-109.5 cm, back 105.5-110.5: the painted
back's top kept, its width the user's 50 mm), BELT_GAP off the skirt and BELT_T thick, and the belt is built under
them later. Each loop: 12 mm wide, 2 mm thick (two layers, pieces.json), its ends sewn just past the belt's edges, each bent out
over the edge by a half round, its top no higher than 0.5 mm under the skirt's top. The one at her left front takes the belt's tongue as
well (pieces.json belt): it stands over two thicknesses.

Six loops, not the pieces file's five: two at the front either side of the buckle, one at each side, and two at the
back either side of the centre back zip (a loop over the zip would sew it shut) [mine; the painted back shows three].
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
NAME, SKIRT, BODY = "SE_BeltLoops", "SE_Skirt", "HUM_F_NKD_Body_A_Mesh"
COLL, MAT, ATTR, TAG = "SE_ClothesItem", "SE_Clothes", "SE_Region", 85
SOLE, CY, CX = -0.00676, -0.0199, 0.0001
MM = .001
BELT = dict(front=(104.5, 109.5), back=(105.5, 110.5))   # cm
BELT_GAP, BELT_T = 1.1, 3.0                               # mm (Derethee's gap; the pieces file's 3 mm belt)
LOOP_W, LOOP_T, LOOP_GAP, LOOP_LIFT = 12.0, 2.0, 0.5, 0.6
BUCKLE_HALF = 31.0                                        # mm: the 62 mm buckle
# (side_name, angle offset from the front in mm of arc, or an angle in degrees)
LOOPS = (("front_left", "arc", -(BUCKLE_HALF + 46)), ("front_right", "arc", BUCKLE_HALF + 46),   # painted front: 77 mm out
         ("side_left", "deg", 0.0), ("side_right", "deg", 180.0),
         ("back_left", "back", -30.0), ("back_right", "back", 30.0))
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-belt-loops.json"


def out(*a):
    print("OUT", *a, flush=True)


def strip(stations):
    """Derethee's strip (tools/create_dorothy_hardware.py): rectangular section, hard edges, capped."""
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


def main():
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    sv, st = ml.world_mesh(bpy.data.objects[SKIRT], True)
    T = BVHTree.FromPolygons(sv, st, all_triangles=True)
    sk = bpy.data.objects[SKIRT]
    front_r = None

    def hit(a, z):
        d = Vector((math.cos(a), math.sin(a), 0))
        o = Vector((CX, CY, z)) + d * .4
        h = T.ray_cast(o, -d, .4)
        return h[0], (h[1] if h[1].dot(d) > 0 else -h[1])

    def skirt_top(a):
        return max(q.z for q in sv if abs(math.remainder(math.atan2(q.y - CY, q.x - CX) - a, math.tau)) < math.radians(3))

    BELT_T_ = None
    if "SE_Belt" in bpy.data.objects:
        bvv, btt = ml.world_mesh(bpy.data.objects["SE_Belt"], True)
        BELT_T_ = BVHTree.FromPolygons(bvv, btt, all_triangles=True)
    loc0, _ = hit(math.pi / 2, SOLE + 1.07)
    front_r = (loc0 - Vector((CX, CY, loc0.z))).length
    part = ml.Part()
    info = []
    for name, kind, val in LOOPS:
        if kind == "arc":
            # her left is +x, angle 0: the left front loop is at an angle under 90 deg
            a = math.pi / 2 + val * MM / front_r
        elif kind == "deg":
            a = math.radians(val)
        else:
            loc_b, _ = hit(1.5 * math.pi, SOLE + 1.07)
            a = 1.5 * math.pi - val * MM / (loc_b - Vector((CX, CY, loc_b.z))).length
        w = (1 - math.sin(a)) / 2                     # 0 at the front, 1 at the back
        zb = (BELT["front"][0] + (BELT["back"][0] - BELT["front"][0]) * w) * 10    # mm
        zt = (BELT["front"][1] + (BELT["back"][1] - BELT["front"][1]) * w) * 10
        layers = 2 if name == "front_left" else 1     # the tongue through it as well
        over = BELT_GAP + layers * BELT_T + LOOP_GAP + LOOP_T / 2
        # the loop's path in (r off the skirt, z), mm: each end sewn just past the belt's edge, rising (falling) 1.4 mm
        # along the skirt, then a half round of radius (over - end) / 2 out over the belt's edge, then straight over
        # the belt. (v1-v4 followed Derethee's LOOP_PATH: its bends, tighter than this strip's 2 mm, folded its inner
        # face through itself.)
        end_r = LOOP_LIFT + LOOP_T / 2
        z_c_top, z_c_bot = zt + 2.0, zb - 2.0
        top_lim = (skirt_top(a) - SOLE) / MM - .5

        def path_for(over):
            rb = (over - end_r) / 2
            if z_c_top + rb + LOOP_T / 2 > top_lim:
                raise RuntimeError(f"{name}: the loop's top would stand above the skirt's")
            dense = [(end_r, zt + .6), (end_r, zt + 1.3)]
            for k in range(13):                                   # the top half round, from the skirt out and down
                th = math.pi * k / 12
                dense.append((end_r + rb - rb * math.cos(th), z_c_top + rb * math.sin(th)))
            n_mid = max(2, int((z_c_top - z_c_bot) / 2.0))
            for k in range(1, n_mid):
                dense.append((over, z_c_top + (z_c_bot - z_c_top) * k / n_mid))
            for k in range(13):                                   # the bottom half round, back in to the skirt
                th = math.pi * k / 12
                dense.append((over - rb + rb * math.cos(th), z_c_bot - rb * math.sin(th)))
            dense += [(end_r, zb - 1.3), (end_r, zb - .6)]
            return dense, rb
        dense, rb = path_for(over)
        tan = Vector((-math.sin(a), math.cos(a), 0))
        # upright and straight (garment review 2026-12-14: the back loops leaned in a V and every loop bent at the
        # waistband's join to the panels). The rays run level along one direction from one vertical line, so the loop
        # stands plumb in the view along it; its base is the straight chord between where its two ends are sewn,
        # pushed out only where the skirt bulges past the chord, so it runs straight over the join's step.
        # v3 (review 2): rays along the skirt's own horizontal normal at the loop's middle, so the loop is plumb seen
        # square-on and lies on the cloth; the cloth's depth along the ray is smoothed by a straight-line fit over the
        # loop's height, so it runs straight over the waistband's join and both ends sit on the skirt
        mid_hit, mid_n = hit(a, SOLE + (zt + zb) / 2 * MM)
        d0 = Vector((mid_n.x, mid_n.y, 0)).normalized()
        line_o = Vector((mid_hit.x, mid_hit.y, 0)) + d0 * .4
        zz_ = [SOLE + zz * MM for _, zz in dense]
        depth = []
        for z in zz_:
            h = T.ray_cast(Vector((line_o.x, line_o.y, z)), -d0, .6)
            depth.append((Vector((line_o.x, line_o.y, z)) - h[0]).length)
        A_ = np.vstack([zz_, np.ones(len(zz_))]).T
        k_, c_ = np.linalg.lstsq(A_, np.array(depth), rcond=None)[0]
        # the straight line, moved out as a whole until no point of it is inside the cloth (following the cloth
        # point by point kinked it at the band's rolled top: 43 self crossings)
        lift = max(0.0, max((k_ * z + c_) - dd for z, dd in zip(zz_, depth)))
        dfit = [k_ * z + c_ - lift for z in zz_]
        out(f"{name}: lifted {lift / MM:.1f} mm, stand-off at the ends {(depth[0] - dfit[0]) / MM:.1f} / {(depth[-1] - dfit[-1]) / MM:.1f} mm")
        base = [Vector((line_o.x, line_o.y, z)) - d0 * df_ for z, df_ in zip(zz_, dfit)]
        n_avg = (d0 + Vector((0, 0, k_))).normalized()   # square to the sloping line, not level: level sheared the bends (41 self crossings)
        if BELT_T_ is not None:
            # the built belt (tools/create_santa_enchantress_belt.py): the loop stands over its outer face (and the
            # tongue's, at her left front) by LOOP_GAP, measured square to the loop's line over the belt's height
            stand = 0.0
            for zz in np.linspace(zb, zt, 51):
                z = SOLE + zz * MM
                b_ = Vector((line_o.x, line_o.y, z)) - d0 * (k_ * z + c_ - lift)
                for off in (-LOOP_W / 2, 0.0, LOOP_W / 2):        # across the strip's width too
                    o_ = b_ + Vector((-d0.y, d0.x, 0)) * (off * MM)
                    h = BELT_T_.ray_cast(o_ + n_avg * .05, -n_avg, .05)
                    if h[0] is not None:
                        stand = max(stand, (h[0] - o_).dot(n_avg))
            over = stand / MM + LOOP_GAP + LOOP_T / 2
            dense, rb = path_for(over)
            zz_ = [SOLE + zz * MM for _, zz in dense]
            dfit = [k_ * z + c_ - lift for z in zz_]
            base = [Vector((line_o.x, line_o.y, z)) - d0 * df_ for z, df_ in zip(zz_, dfit)]
            out(f"{name}: over the built belt, {stand / MM:.1f} mm out from the loop's line")
        tan = Vector((-d0.y, d0.x, 0))
        z_top = z_c_top + rb + LOOP_T / 2
        pts = [b + n_avg * (r_ * MM) for b, (r_, _) in zip(base, dense)]
        nrms = [n_avg] * len(pts)
        # across: the surface's horizontal tangent; the strip's out-vector: across x along, one sign for the whole
        # strip (v3 took it from the surface normal, which flips where the path runs out from the skirt: 445 crossings)
        sts, sign = [], None
        for i, p in enumerate(pts):
            tau = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            side = (tan - nrms[i] * nrms[i].dot(tan))
            side = (side - tau * side.dot(tau)).normalized()
            m = side.cross(tau).normalized()
            if sign is None:
                sign = 1.0 if m.dot(nrms[0]) > 0 else -1.0
            m = m * sign
            sts.append(station(p - m * (LOOP_T / 2 * MM), m, side, tau, LOOP_T * MM, LOOP_W * MM))
        if "dbg=" + name in ARGS:
            for i, (p_, (r_, zz)) in enumerate(zip(pts, dense)):
                rad_ = Vector((math.cos(a), math.sin(a), 0))
                out(f"{i:2d} want r {r_:.2f} z {zz / 10:.2f} | at z {(p_.z - SOLE) / MM / 10:.2f} radial {(p_ - Vector((CX, CY, p_.z))).length / MM:.1f}"
                    f" n.rad {nrms[i].dot(rad_):.2f} n.z {nrms[i].z:.2f}")
        lv, lf = strip(sts)
        part.add(lv, lf, [TAG] * len(lf))
        info.append(dict(name=name, deg=round(math.degrees(a) % 360, 1), belt_mm=[round(zb, 1), round(zt, 1)],
                         top_cm=round(z_top / 10, 2), bottom_cm=round((z_c_bot - rb - LOOP_T / 2) / 10, 2), over_mm=over))
    if NAME in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[NAME])
    obj, ntris = ml.make_object(NAME, part, COLL, MAT, tag_attr=ATTR)
    obj.parent = rig
    obj.modifiers.new("Armature", "ARMATURE").object = rig
    objs = {n: ml.world_mesh(bpy.data.objects[n], True) for n in (NAME, SKIRT, BODY, "SE_SkirtBow", "SE_SkirtBell")
            if n in bpy.data.objects}
    # the strip's hard edges are split vertices: its faces meet along edges whose ends are not shared indices, which a
    # crossing test counts. Tested welded (positions to 0.001 mm), as the shading is not what is checked
    lv_, lt_ = objs[NAME]
    key, wv, remap = {}, [], []
    for v in lv_:
        k = (round(v.x, 6), round(v.y, 6), round(v.z, 6))
        if k not in key:
            key[k] = len(wv)
            wv.append(v)
        remap.append(key[k])
    objs[NAME] = (wv, [tuple(remap[i] for i in t) for t in lt_])
    own, pairs = ml.crossings(objs)
    if "where=1" in ARGS:
        V_ = [obj.matrix_world @ v.co for v in obj.data.vertices]
        F_ = [tuple(p.vertices) for p in obj.data.polygons]
        tr = BVHTree.FromPolygons(V_, F_)
        for name_, tr2 in (("self", tr), ("skirt", T)):
            hits_ = [(i, j) for i, j in tr.overlap(tr2) if name_ == "skirt" or (i < j and not set(F_[i]) & set(F_[j]))]
            for i, j in hits_[:6]:
                c_ = sum((V_[k] for k in F_[i]), Vector()) / len(F_[i])
                out(name_, f"face {i} at {math.degrees(math.atan2(c_.y - CY, c_.x - CX)) % 360:.0f} deg, "
                           f"{(c_.z - SOLE) / MM / 10:.2f} cm")
    out(f"{NAME}: {len(LOOPS)} loops, {ntris} triangles; crossings own {own}, between {pairs}")
    for i in info:
        out(i)
    REPORT.write_text(json.dumps(dict(loops=info, triangles=ntris, crossings=dict(
        own=own, between={str(k): v for k, v in pairs.items()})), indent=1))
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        out("saved", bpy.data.filepath)


main()
