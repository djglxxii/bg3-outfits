"""Tangerine Tide tee from the Y2K generator (TT_TeeY2K, tools/create_tangerine_tide_tee_gen.py): measure it on the true
body and render it in clay with the SAME views as the Marvelous Designer tee's sheets (the view lists are imported from
tools/render_tangerine_tide_md_tee.py), so the two can be set side by side. Reads the comparison workbench; saves nothing.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-tee-y2k.blend --python-exit-code 1
      --python tools/render_tangerine_tide_tee_gen.py -- [render=1] [raking=1] [res=800]
          projects/tangerine-tide-clothes/review/tee-y2k/tee-gen.json, sections.json and the renders
  python tools/render_tangerine_tide_tee_gen.py sheet
          projects/tangerine-tide-clothes/review/tee-y2k/tee-gen-sheet.png (then strip its metadata)

Heights are cm above the sole (z world = SOLE + cm / 100). Stand-off: along a level ray from the torso's centre
(0, -10 mm), cloth minus skin. The tape line: the convex hull of the torso's section without the arms. Views are flipped
to the game's handedness, as the other review renders: her left on the right of a front view.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import render_tangerine_tide_md_tee as mdr  # noqa: E402  (views, sections, sheet helpers)

OUT = ROOT / "projects/tangerine-tide-clothes/review/tee-y2k"
SOLE, YC = mdr.SOLE, mdr.YC
NAME = "TT_TeeY2K"
OUTER_TAGS = (60, 61, 62)
SKIRT = ("TT_Skirt", "TT_SkirtBand", "TT_SkirtLoops", "TT_SkirtRing_L1", "TT_SkirtRing_L2", "TT_SkirtRing_R1", "TT_SkirtRing_R2")
ST = dict(hem=116.9, tuck=117.9, band_top=120.0, waist=123.0, underbust=132.0, bust=139.63,
          stripes=((132.9, 133.7), (129.7, 130.5), (126.4, 127.2), (123.1, 123.9)))      # tee.json notes.stations_cm
NIPS = (np.array([0.0885, 0.1579, 1.3895]), np.array([-0.0883, 0.1579, 1.3895]))         # toplib.find_nipples, this body
SHOULDER_Y = -0.034                           # the shoulder seam's plane (create_tangerine_tide_tee_gen.py)
BUILD = ROOT / "projects/tangerine-tide-clothes/review/tee-y2k/tee-gen-build.json"   # the generator's report (the V's line top)
# close-ups this tee adds to the MD sheet's: name, view direction, target (m, z above the sole), ortho size (m)
# checks (pass 3): are the sharp light patches and the line under the bust shadows? The same views, no shadows
CHECKS = [("check front stripe zone, no shadows", (0, 1, 0), (0, 0.1, 1.29), 0.30, (("lit from above", (0, 0, 1)), ("lit from her left", (1, 0, 0)))),
          ("check back stripe zone, no shadows", (0, -1, 0), (0, -0.1, 1.29), 0.30, (("lit from above", (0, 0, 1)), ("lit from her left", (1, 0, 0)))),
          ("check her right side, no shadows", (-1, 0, 0), (-0.1, 0.0, 1.33), 0.32, (("lit from above", (0, 0, 1)), ("lit from her front", (0, 1, 0)))),
          ("check her right side, shadows", (-1, 0, 0), (-0.1, 0.0, 1.33), 0.32, (("lit from her front", (0, 1, 0)),)),
          ("check her left side, no shadows", (1, 0, 0), (0.1, 0.0, 1.33), 0.32, (("lit from above", (0, 0, 1)), ("lit from her front", (0, 1, 0))))]
# raking tiles rakelib cannot name: name, toward the camera, centre (m, z above the sole), size, lights (name, toward the light)
RAKE_EXTRA = [("her left shoulder, straight down", (0, 0, 1), (0.115, -0.035, 1.535), 0.20, (("lit from her front", (0, 1, 0)), ("lit from her side", (1, 0, 0)))),
              ("her right shoulder, straight down", (0, 0, 1), (-0.115, -0.035, 1.535), 0.20, (("lit from her front", (0, 1, 0)), ("lit from her side", (-1, 0, 0)))),
              ("her left sleeve and armpit, from below", (0.35, 0.3, -1), (0.17, -0.02, 1.42), 0.22, (("lit from her front", (0, 1, 0)), ("lit along the arm", (1, 0, -0.6)), ("lit from her back", (0, -1, 0)))),
              ("her right sleeve and armpit, from below", (-0.35, 0.3, -1), (-0.17, -0.02, 1.42), 0.22, (("lit from her front", (0, 1, 0)), ("lit along the arm", (-1, 0, -0.6)), ("lit from her back", (0, -1, 0))))]
EXTRA = [("V point edge-on (her left)", (1, 0, 0.0), (0, 0.09, 1.45), 0.16),
         ("back neck", (0, -1, 0.35), (0, -0.07, 1.545), 0.22),
         ("sleeve hem (her left, from below)", (0.35, 0.25, -1), (0.24, -0.04, 1.425), 0.20),
         ("tee into the waistband, front 3-4", (0.7, 1, 0.1), (0.06, 0.06, 1.175), 0.22),
         ("tee into the waistband, back", (0, -1, 0.1), (0, -0.05, 1.175), 0.26)]


def zc(z):
    return (z - SOLE) * 100


def plane_cut(V, tris, p0, n, u):
    """Segments where the plane through p0 with normal n cuts the triangles, as (u, z) pairs: (k, 2, 2), m."""
    T = np.asarray(tris)
    D = (V - p0) @ n
    pts, ok = [], []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        da, db = D[T[:, a]], D[T[:, b]]
        m = (da > 0) != (db > 0)
        t = np.where(m, da / np.where(m, da - db, 1), 0)
        P = V[T[:, a]] + t[:, None] * (V[T[:, b]] - V[T[:, a]])
        pts.append(np.c_[(P - p0) @ u, P[:, 2]])
        ok.append(m)
    ok = np.array(ok).T
    pts = np.stack(pts, 1)
    two = ok.sum(1) == 2
    return np.array([pts[i][ok[i]] for i in np.nonzero(two)[0]]).reshape(-1, 2, 2)


def upper_hull(z, y):
    """The upper hull of the profile y(z) (z ascending): the straight tape over its hollows."""
    up = []
    for p in zip(z, y):
        while len(up) >= 2 and ((up[-1][0] - up[-2][0]) * (p[1] - up[-2][1]) - (up[-1][1] - up[-2][1]) * (p[0] - up[-2][0])) >= 0:
            up.pop()
        up.append(p)
    return np.interp(z, [a for a, _ in up], [b for _, b in up])


def zm(cm):
    return SOLE + cm / 100


def blender_main(opts):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import meshlib as ml
    import mdsew

    OUT.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    bpy.data.objects["Armature"].data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    tee = bpy.data.objects[NAME]
    BVl, BFl = ml.world_mesh(body, triangles=True)
    BV = np.array([v[:] for v in BVl])
    BT = [list(t) for t in BFl]
    body_bvh = BVHTree.FromPolygons(BVl, BFl, all_triangles=True)
    gi = {g.index: g.name for g in body.vertex_groups}
    armw = np.array([sum(g.weight for g in v.groups if any(k in gi[g.group] for k in mdr.ARM_GROUPS)) for v in body.data.vertices])
    torso = armw < 0.5
    TT = np.array([t for t in BT if torso[t].all()])

    me = tee.data
    me.calc_loop_triangles()
    TV = np.array([v.co[:] for v in me.vertices]) @ np.array(tee.matrix_world)[:3, :3].T + np.array(tee.matrix_world)[:3, 3]
    tags = np.array([d.value for d in me.attributes["TT_Region"].data])
    polys = [list(p.vertices) for p in me.polygons]
    tris_all = [list(t.vertices) for t in me.loop_triangles]
    tri_tag = np.array([tags[t.polygon_index] for t in me.loop_triangles])
    outer_tris = [t for t, g in zip(tris_all, tri_tag) if g in OUTER_TAGS]
    outer_v = sorted({i for t in outer_tris for i in t})
    VO = TV[outer_v]
    cloth_all = BVHTree.FromPolygons([Vector(p) for p in TV], tris_all, all_triangles=True)
    cloth_out = BVHTree.FromPolygons([Vector(p) for p in TV], outer_tris, all_triangles=True)
    inner_tris = [t for t, g in zip(tris_all, tri_tag) if g == 64]
    rim_tris = [t for t, g in zip(tris_all, tri_tag) if g == 65]
    cloth_in = BVHTree.FromPolygons([Vector(p) for p in TV], inner_tris, all_triangles=True)
    inner_v = sorted({i for t in inner_tris for i in t})

    def skin(p):
        loc, nrm, _, _ = body_bvh.find_nearest(Vector(p))
        d = (Vector(p) - loc).length * 1000
        return d if (Vector(p) - loc).dot(nrm) >= 0 else -d

    def ray_y(bvh, z):
        """The outer surface's y at the centre back at height z cm (a ray from the front, inside the body, toward -y)."""
        hit = bvh.ray_cast(Vector((0, 0.0, zm(z))), Vector((0, -1, 0)), .5)
        return None if hit[0] is None else hit[0].y * 1000

    def where(p):
        return dict(z_cm=round(zc(p[2]), 1), x_mm=round(float(p[0] * 1000), 1), y_mm=round(float(p[1] * 1000), 1))

    def stats(a):
        return dict(min=round(float(a.min()), 2), p5=round(float(np.percentile(a, 5)), 2), median=round(float(np.median(a)), 2),
                    p95=round(float(np.percentile(a, 95)), 2), max=round(float(a.max()), 2))

    def ang(P):
        return (np.degrees(np.arctan2(P[:, 0], P[:, 1] - YC)) + 360) % 360

    # ------------------------------------------------------------------ crossings, raw edges, thickness
    own, between = ml.crossings({NAME: ml.world_mesh(tee, True), **{n: ml.world_mesh(bpy.data.objects[n], True) for n in SKIRT}},
                                against=[NAME])
    body_x = len(cloth_all.overlap(body_bvh))
    ec = {}
    for p in polys:
        for a, b in zip(p, p[1:] + p[:1]):
            k = (min(a, b), max(a, b))
            ec[k] = ec.get(k, 0) + 1
    raw = sum(1 for c in ec.values() if c == 1)
    thick = np.array([(Vector(p) - cloth_in.find_nearest(Vector(p))[0]).length * 1000 for p in VO])
    area = {}
    for p in me.polygons:
        area[tags[p.index]] = area.get(tags[p.index], 0.0) + p.area
    a_out = sum(v for k, v in area.items() if k in OUTER_TAGS)
    construction = dict(triangles=len(tris_all), vertices=len(TV), raw_open_edges=raw, self_crossings=own[NAME],
                        true_body_crossing_pairs=body_x, skirt_crossing_pairs={f"{a}|{b}": v for (a, b), v in between.items()},
                        thickness_outer_to_inner_mm=stats(thick), back_layer_share_pct=round(100 * area.get(64, 0) / a_out, 1),
                        area_m2={str(k): round(v, 4) for k, v in area.items()})

    # ------------------------------------------------------------------ clearance from the skin
    so = np.array([skin(p) for p in VO])
    si = np.array([skin(TV[i]) for i in inner_v])
    k_o, k_i = int(np.argmin(so)), int(np.argmin(si))
    k_x = int(np.argmax(so))
    clearance = dict(outer=stats(so), outer_least_at=where(VO[k_o]), outer_most_at=where(VO[k_x]),
                     inner=stats(si), inner_least_at=where(TV[inner_v[k_i]]),
                     vertices_inside_true_body=int((so < 0).sum() + (si < 0).sum()))

    # ------------------------------------------------------------------ the tape line, hull depth, cut-throughs
    TS = []
    for z in np.arange(110.0, 162.0, 0.25):
        seg = mdr.section(BV, TT, zm(z)).reshape(-1, 2) * 1000
        if len(seg):
            TS.append(np.column_stack([seg, np.full(len(seg), zm(z) * 1000)]))
    Bmm = np.vstack(TS)

    def hull_at(z):
        return mdsew.convex_hull_2d(mdr.section(BV, TT, zm(z)).reshape(-1, 2) * 1000)
    front_v = sorted({i for t, g in zip(tris_all, tri_tag) if g == 60 for i in t})
    back_v = sorted({i for t, g in zip(tris_all, tri_tag) if g == 61 for i in t})
    Pf, Pb = TV[front_v] * 1000, TV[back_v] * 1000
    hf, hb = mdsew.hull_depth(Pf, Bmm, dz=5.0), mdsew.hull_depth(Pb, Bmm, dz=5.0)

    def region(P, h, m, label):
        k = np.argmax(np.where(m, h, -1e9))
        return dict(region=label, points=int(m.sum()), max_mm=round(float(h[k]), 1), p95_mm=round(float(np.percentile(h[m], 95)), 1),
                    where_z_cm=round(zc(P[k, 2] / 1000), 1), where_x_mm=round(float(P[k, 0]), 1))
    zf, zb = zc(Pf[:, 2] / 1000), zc(Pb[:, 2] / 1000)
    hull = [region(Pf, hf, (np.abs(Pf[:, 0]) < 30) & (zf > 135) & (zf < 144), "cleavage: front, |x| < 30 mm, z 135-144"),
            region(Pf, hf, (np.abs(Pf[:, 0]) >= 30) & (np.abs(Pf[:, 0]) < 110) & (zf > 128) & (zf < 136),
                   "under the bust: front, |x| 30-110 mm, z 128-136"),
            region(Pb, hb, (np.abs(Pb[:, 0]) < 50) & (zb > 117) & (zb < 128), "small of the back: back, |x| < 50 mm, z 117-128"),
            region(Pb, hb, (np.abs(Pb[:, 0]) < 20) & (zb > 118) & (zb < 150), "spine: back, |x| < 20 mm, z 118-150"),
            region(Pf, hf, (np.abs(Pf[:, 0]) < 20) & (zf > 128) & (zf < 141), "sternum: front, |x| < 20 mm, z 128-141"),
            region(Pf, hf, (np.abs(Pf[:, 0]) < 20) & (zf > 118) & (zf < 128), "belly midline: front, |x| < 20 mm, z 118-128"),
            region(Pb, hb, (np.abs(Pb[:, 0]) < 110) & (zb > 138) & (zb < 152), "between the shoulder blades: back, |x| < 110, z 138-152"),
            region(Pf, hf, np.ones(len(Pf), bool), "front, anywhere"), region(Pb, hb, np.ones(len(Pb), bool), "back, anywhere")]
    secs = {}
    for lab, z in (("bust 139.6", ST["bust"]), ("underbust 132.0", ST["underbust"]), ("waist 123.0", ST["waist"]),
                   ("cleavage 137.0", 137.0)):
        secs[lab] = dict(z_cm=z, body=(mdr.section(BV, np.array(BT), zm(z)) * 1000).round(2).tolist(),
                         cloth=(mdr.section(TV, np.array(outer_tris), zm(z)) * 1000).round(2).tolist(), tape=hull_at(z).round(2).tolist())
    # vertical cuts: through the V (x = 0 and x = 12 mm, through its edge), the centre back with the tape line, and the tuck
    # in the waistband (front, back, side)
    band = bpy.data.objects["TT_SkirtBand"]
    SBl, SFl = ml.world_mesh(band, True)
    SBV = np.array([v[:] for v in SBl])
    INV = np.array(inner_tris)
    OTV = np.array(outer_tris)
    ex, ey = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    vcuts = {}
    for lab, p0, n, u, zr in (("V, centre (x = 0)", (0, 0, 0), ex, ey, (136, 152)), ("V, through its edge (x = 12 mm)", (0.012, 0, 0), ex, ey, (136, 152)),
                              ("centre back (x = 0)", (0, 0, 0), ex, ey, (112, 156)),
                              ("tuck, centre front (x = 0)", (0, 0, 0), ex, ey, (110, 124)), ("tuck, centre back (x = 0)", (0, 0, 0), ex, ey, (110, 124)),
                              ("tuck, side (y = 20 mm)", (0, 0.02, 0), ey, ex, (110, 124)),
                              ("hem turn, centre front (x = 0)", (0, 0, 0), ex, ey, (115.6, 118.2)),
                              ("sleeve hem turn, her left (y = -33 mm, through the arm)", (0, -0.033, 0), ey, ex, (138, 152))):
        p0 = np.array(p0, float)
        cut = dict(z_range=zr, u_axis="y" if u is ey else "x")
        layers = (("body", BV, np.array(BT)), ("outer", TV, OTV), ("inner", TV, INV), ("rim", TV, np.array(rim_tris)),
                  ("band", SBV, np.array([list(t) for t in SFl])))
        for nm, VV, TT_ in layers:
            if "turn" in lab and nm == "band":
                cut[nm] = []
                continue
            seg = plane_cut(VV, TT_, p0, n, u)
            keep = (seg[:, :, 1] >= zm(zr[0] - 1)).all(1) & (seg[:, :, 1] <= zm(zr[1] + 1)).all(1)
            seg = seg[keep]
            if lab.startswith("hem turn"):
                seg = seg[(seg[:, :, 0] > 0.10).all(1) & (seg[:, :, 0] < 0.16).all(1)]
            elif lab.startswith("sleeve hem turn"):
                seg = seg[(seg[:, :, 0] > 0.20).all(1) & (seg[:, :, 0] < 0.30).all(1)]
            elif lab.startswith("tuck"):
                side = -1 if "back" in lab else 1
                # the side: only the waist's side (the hand on the hip and the arm are further out) [pass 3]
                seg = seg[(seg[:, :, 0] * side > -0.01).all(1)] if "side" not in lab else \
                    seg[(seg[:, :, 0] > 0.10).all(1) & (seg[:, :, 0] < 0.175).all(1)]
            elif lab.startswith("V"):
                seg = seg[(seg[:, :, 0] > 0.0).all(1)]
            else:
                seg = seg[(seg[:, :, 0] < 0.0).all(1)]
            cut[nm] = (seg * 1000).round(2).tolist()
        vcuts[lab] = cut
    # the centre back's tape line: the tape-measure line across the spine (the hull of each level section) at x = 0, then
    # the straight tape over it from the waistband's top (117.9) to the shoulder blades
    zs = np.arange(117.9, 150.01, 0.5)
    yb = []
    for z in zs:
        H = hull_at(z)
        Hc = np.vstack([H, H[:1]])
        ys = []
        for a, b in zip(Hc[:-1], Hc[1:]):
            if (a[0] <= 0 <= b[0]) or (b[0] <= 0 <= a[0]):
                if abs(b[0] - a[0]) > 1e-9:
                    ys.append(a[1] + (b[1] - a[1]) * (0 - a[0]) / (b[0] - a[0]))
        yb.append(min(ys))
    yb = np.array(yb)
    tape = -upper_hull(zs, -yb)
    cb_cloth = np.array([ray_y(cloth_out, z) for z in zs])
    dip = cb_cloth - tape          # + : the cloth inside the straight tape (dips toward the spine)
    vcuts["centre back (x = 0)"]["tape_hull"] = np.c_[yb, zm(zs) * 1000].round(2).tolist()
    vcuts["centre back (x = 0)"]["tape_straight"] = np.c_[tape, zm(zs) * 1000].round(2).tolist()
    cb = dict(cloth_inside_straight_tape_mm=dict(max=round(float(dip.max()), 1), at_z_cm=round(float(zs[np.argmax(dip)]), 1)),
              cloth_y_mm={f"{z:.1f}": round(float(c), 1) for z, c in zip(zs[::4], cb_cloth[::4])},
              note="centre back from the waistband's top (117.9) up: the cloth against the straight tape from there to the blades")
    (OUT / "sections.json").write_text(json.dumps(dict(level=secs, vertical=vcuts)))

    # ------------------------------------------------------------------ stand-off by height and angle
    def ray_r(bvh, z, t):
        d = Vector((math.sin(math.radians(t)), math.cos(math.radians(t)), 0))
        c = Vector((0, YC, zm(z)))
        hit = bvh.ray_cast(c, d, .5)
        return None if hit[0] is None else (hit[0] - c).length * 1000
    standoff = {}
    angles = {"front": 0, "front 20 L": 20, "side L": 90, "back": 180, "side R": 270, "front 20 R": 340}
    for hn, z in (("bust 139.6", ST["bust"]), ("underbust 132.0", ST["underbust"]), ("waist 123.0", ST["waist"]),
                  ("band top 120.0", 120.0), ("tuck 117.9", 117.9), ("116.5", 116.5), ("hem +0.2 (116.1)", 116.1)):
        H = hull_at(z)
        row = {}
        for an, t in angles.items():
            rc, rs, rt = ray_r(cloth_out, z, t), ray_r(body_bvh, z, t), mdr.ray_hit(H, t) if hasattr(mdr, "ray_hit") else None
            row[an] = dict(cloth_off_skin=None if rc is None or rs is None else round(rc - rs, 1))
        standoff[hn] = row
    round30 = {}
    for z in (116.9, 117.4, 117.9):
        row = {}
        for t in range(0, 360, 30):
            rc, rs = ray_r(cloth_out, z, t), ray_r(body_bvh, z, t)
            row[f"{t:03d}"] = None if rc is None or rs is None else round(rc - rs, 1)
        round30[f"{z}"] = row
    standoff["tuck round, every 30 deg (0 front, 90 her left, 180 back)"] = round30
    zz = zc(VO[:, 2])
    m = (zz >= ST["hem"]) & (zz <= 118.5)
    aa = ang(VO[m])
    tuck = {}
    for lab, mm in (("all", np.ones(m.sum(), bool)), ("front +-45", (aa < 45) | (aa > 315)),
                    ("sides", ((aa >= 45) & (aa < 135)) | ((aa >= 225) & (aa < 315))), ("back +-45", (aa >= 135) & (aa < 225))):
        tuck[lab] = stats(so[m][mm])

    # ------------------------------------------------------------------ the outer layer's border loops (edges)
    oec = {}
    for t in [p for p, g in zip(polys, tags) if g in OUTER_TAGS]:
        for a, b in zip(t, t[1:] + t[:1]):
            k = (min(a, b), max(a, b))
            oec[k] = oec.get(k, 0) + 1
    adj = {}
    for (a, b), c in oec.items():
        if c == 1:
            adj.setdefault(a, []).append(b)
            adj.setdefault(b, []).append(a)
    loops, seen = [], set()
    for s in adj:
        if s in seen:
            continue
        lp, prev, cur = [s], None, s
        seen.add(s)
        while True:
            nxt = [b for b in adj[cur] if b != prev][0] if prev is not None else adj[cur][0]
            if nxt == s:
                break
            lp.append(nxt)
            seen.add(nxt)
            prev, cur = cur, nxt
        loops.append(np.array(lp))
    loops.sort(key=lambda lp: TV[lp, 2].mean())
    hem_lp, neck_lp = loops[0], loops[-1]
    sleeve_lps = loops[1:3]
    NE = TV[neck_lp]
    order = np.argsort(np.arctan2(NE[:, 0], NE[:, 1]))          # round the neck from the back via her right, front, her left
    # ------------------------------------------------------------------ V: point, straightness, angle, the band's point
    vpt = NE[np.argmin(np.where(NE[:, 1] > 0, NE[:, 2], 9))]
    ZV = vpt[2]
    z_line = zm(json.loads(BUILD.read_text())["neck_ring"]["z_line_top_cm"])
    vsides = {}
    lines = {}
    for side, s in (("her left", 1), ("her right", -1)):
        Q = NE[(NE[:, 1] > SHOULDER_Y - 1e-4) & (NE[:, 0] * s >= -1e-6)]       # pass 3: the V side from the point to the shoulder seam
        Q = Q[np.argsort(Q[:, 2])]
        c0 = Q.mean(0)
        u, sv, vt = np.linalg.svd(Q - c0)
        d3 = vt[0] if vt[0][2] > 0 else -vt[0]
        dev3 = np.linalg.norm((Q - c0) - np.outer((Q - c0) @ d3, d3), axis=1)
        q2 = Q[:, [0, 2]]
        c2 = q2.mean(0)
        _, _, v2 = np.linalg.svd(q2 - c2)
        dev2 = np.abs((q2 - c2) @ np.array([-v2[0][1], v2[0][0]]))
        nrm = vt[2]
        devp = np.abs((Q - c0) @ nrm)
        # front view against the design line (from the V point at 33 degrees): where the edge leaves it by 1 mm, and the
        # tightest turn in the front view (circumradius of points 6 mm apart along the projected edge) [pass 3]
        tn = math.tan(math.radians(33.0))
        q2s = q2[np.argsort(q2[:, 1])] * [s, 1]
        dline = np.abs(q2s[:, 1] - (ZV + q2s[:, 0] / tn)) * math.sin(math.radians(33.0))
        off1 = q2s[np.argmax(dline > 0.001), 1] if (dline > 0.001).any() else q2s[-1, 1]
        L2 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q2s, axis=0), axis=1))]
        rads = []
        for k in range(len(q2s)):
            if L2[k] < 0.006 or L2[k] > L2[-1] - 0.006:
                continue
            A_ = np.array([np.interp(L2[k] - 0.006, L2, q2s[:, 0]), np.interp(L2[k] - 0.006, L2, q2s[:, 1])])
            C_ = np.array([np.interp(L2[k] + 0.006, L2, q2s[:, 0]), np.interp(L2[k] + 0.006, L2, q2s[:, 1])])
            B_ = q2s[k]
            ab, bc, ca = np.linalg.norm(B_ - A_), np.linalg.norm(C_ - B_), np.linalg.norm(A_ - C_)
            ar = abs((B_ - A_)[0] * (C_ - A_)[1] - (B_ - A_)[1] * (C_ - A_)[0]) / 2
            rads.append(ab * bc * ca / (4 * ar) if ar > 1e-12 else 9.9)
        # rows: every edge point is a vertex of the panel's top row; any outer face whose inside the edge would cross?
        lines[side] = (c0, d3, Q)
        vsides[side] = dict(points=len(Q), z_from_to_cm=(round(zc(Q[0, 2]), 2), round(zc(Q[-1, 2]), 2)),
                            length_mm=round(float(np.linalg.norm(Q[-1] - Q[0]) * 1000), 1),
                            max_dev_from_straight_3d_mm=round(float(dev3.max() * 1000), 2),
                            max_dev_from_straight_front_view_mm=round(float(dev2.max() * 1000), 2),
                            max_dev_from_its_plane_mm=round(float(devp.max() * 1000), 2),
                            front_view_angle_to_vertical_deg=round(float(np.degrees(np.arctan2(abs(v2[0][0]), abs(v2[0][1])))), 1),
                            front_view_within_1mm_of_the_33deg_line_up_to_cm=round(zc(off1), 2),
                            front_view_max_off_the_33deg_line_mm=round(float(dline.max() * 1000), 2),
                            front_view_tightest_turn_radius_mm=round(float(min(rads) * 1000), 1) if rads else None,
                            reaches_cm=round(zc(q2s[-1, 1]), 2))
    # the centre line below the V point on the outer surface, and the angle of each edge to it
    cf = VO[(np.abs(VO[:, 0]) < 1e-6) & (VO[:, 1] > 0) & (VO[:, 2] < ZV + 1e-5) & (VO[:, 2] > ZV - 0.06)]
    cf = cf[np.argsort(-cf[:, 2])]
    _, _, vc = np.linalg.svd(cf[: max(4, len(cf) // 2)] - cf[: max(4, len(cf) // 2)].mean(0))
    dcf = vc[0] if vc[0][2] < 0 else -vc[0]
    for side in lines:
        vsides[side]["surface_angle_to_centre_line_deg"] = round(float(180 - np.degrees(np.arccos(np.clip(lines[side][1] @ dcf, -1, 1)))), 1)

    def edge_dist(p):
        best = 1e9
        for side in lines:
            Q = lines[side][2]
            A, B = Q[:-1], Q[1:]
            e = B - A
            t = np.clip(((p - A) * e).sum(1) / np.maximum((e * e).sum(1), 1e-12), 0, 1)
            best = min(best, float(np.linalg.norm(A + e * t[:, None] - p, axis=1).min()))
        return best
    dd = np.array([edge_dist(p) for p in cf])
    band_pt = None
    for k in range(1, len(cf)):
        if dd[k - 1] < 0.020 <= dd[k]:
            t = (0.020 - dd[k - 1]) / (dd[k] - dd[k - 1])
            band_pt = cf[k - 1] + (cf[k] - cf[k - 1]) * t
            break
    v_neck = dict(v_point=where(vpt), v_point_cm=round(zc(ZV), 2), v_point_station_cm=146.9,
                  band_point_cm=None if band_pt is None else round(zc(band_pt[2]), 2), band_point_target_cm=143.5,
                  band_point_off_skin_mm=None if band_pt is None else round(skin(band_pt), 1), v_point_off_skin_mm=round(skin(vpt), 1),
                  sides=vsides, rows="the V edge is the panels' top row: every grid row ends on it (no face is cut by the edge)",
                  neck_point=where(NE[np.argmax(np.where(NE[:, 0] > 0, NE[:, 2], -9))]),
                  opening_width_at_the_shoulder_seam_mm=round(float(2 * NE[np.argmax(np.where(NE[:, 0] > 0, NE[:, 2], -9)), 0] * 1000), 1),
                  back_neck_under_the_neck_points_mm=round(float((NE[:, 2].max() - NE[(np.abs(NE[:, 0]) < 0.004) & (NE[:, 1] < 0), 2].mean()) * 1000), 1),
                  edge_length_mm=round(float(sum(np.linalg.norm(TV[neck_lp[k]] - TV[neck_lp[k - 1]]) for k in range(len(neck_lp))) * 1000), 1),
                  edge_length_note="the outer edge round the opening; the rolled rim inside it is about 1 mm in all round, so "
                                   "its loop is about 6 mm shorter")
    # neck edge's distance to the skin
    nd = np.array([skin(p) for p in NE])
    fr = NE[:, 1] > 0.0
    neck = dict(all=stats(nd), front_V=stats(nd[fr]), back_and_shoulders=stats(nd[~fr]),
                V_straight_edges=stats(nd[fr & (NE[:, 2] <= z_line)]),
                most_at=where(NE[np.argmax(nd)]), least_at=where(NE[np.argmin(nd)]))
    # hem and sleeve ends
    H = TV[hem_lp]
    hem = dict(mean_cm=round(zc(H[:, 2].mean()), 2), min_cm=round(zc(H[:, 2].min()), 2), max_cm=round(zc(H[:, 2].max()), 2),
               target_cm=ST["hem"], tuck_zone_116_9_to_118_5_outer_off_skin_mm=tuck)
    sleeves = {}
    for lp in sleeve_lps:
        Q = TV[lp]
        sg = 1 if Q[:, 0].mean() > 0 else -1
        J, ax, up = mdr.ARM["J"].copy(), mdr.ARM["ax"].copy(), mdr.ARM["up"].copy()
        if sg < 0:
            J[0], ax[0], up[0] = -J[0], -ax[0], -up[0]
        s = (Q - J) @ ax * 1000
        u = (Q - J) @ up
        ds = np.array([skin(p) for p in Q])
        sleeves["sleeve_L" if sg > 0 else "sleeve_R"] = dict(s_top_mm=round(float(s[np.argmax(u)]), 1), s_under_mm=round(float(s[np.argmin(u)]), 1),
                                                             off_skin_min=round(float(ds.min()), 1), off_skin_p50=round(float(np.median(ds)), 1),
                                                             off_skin_max=round(float(ds.max()), 1), md_target_s_top_under_mm=(100, 112))

    # ------------------------------------------------------------------ mirror difference
    Mv = VO * [-1, 1, 1]
    dm = np.array([(cloth_out.find_nearest(Vector(p))[0] - Vector(p)).length * 1000 for p in Mv])
    mirror = dict(p50=round(float(np.median(dm)), 3), p95=round(float(np.percentile(dm, 95)), 3), max=round(float(dm.max()), 3),
                  where_max=where(VO[dm.argmax()]))

    # ------------------------------------------------------------------ bust surface: local bumps within 30 mm of each bust point
    on = np.array([v.normal[:] for v in me.vertices])[outer_v]
    from mathutils.kdtree import KDTree
    kd = KDTree(len(VO))
    for i, p in enumerate(VO):
        kd.insert(Vector(p), i)
    kd.balance()

    def bump(i, R=0.020):
        p, n = VO[i], on[i] / np.linalg.norm(on[i])
        nb = [j for _, j, _ in kd.find_range(Vector(p), R)]
        Qn = VO[nb] - p
        u_ = np.cross(n, [0, 0, 1.0])
        u_ /= np.linalg.norm(u_)
        v_ = np.cross(n, u_)
        uu, vv, hh = Qn @ u_, Qn @ v_, Qn @ n
        A = np.c_[np.ones(len(nb)), uu, vv, uu * uu, uu * vv, vv * vv]
        c = np.linalg.lstsq(A, hh, rcond=None)[0]
        return -c[0] * 1000
    bust = {}
    for lab, npt in (("her left", NIPS[0]), ("her right", NIPS[1])):
        sel = np.flatnonzero(np.linalg.norm(VO - npt, axis=1) < 0.030)
        r = np.array([bump(i) for i in sel])
        k = int(np.argmax(r))
        bust[lab] = dict(vertices=len(sel), largest_bump_mm=round(float(r.max()), 3), largest_dent_mm=round(float(-r.min()), 3),
                         at=where(VO[sel[k]]), at_from_bust_point_mm=round(float(np.linalg.norm(VO[sel[k]] - npt) * 1000), 1),
                         cloth_over_true_nipple_mm=round(float((Vector(npt) - cloth_out.find_nearest(Vector(npt))[0]).length * 1000), 2),
                         inner_face_over_true_nipple_mm=round(float((Vector(npt) - cloth_in.find_nearest(Vector(npt))[0]).length * 1000), 2))
    ref = np.flatnonzero((np.abs(VO[:, 0]) < 0.08) & (VO[:, 1] < -0.03) & (zc(VO[:, 2]) > 125) & (zc(VO[:, 2]) < 135))
    rr = np.array([bump(i) for i in ref[::3]])
    bust["floor: the back, z 125-135, |x| < 80 (same measure)"] = dict(largest_bump_mm=round(float(rr.max()), 3),
                                                                        largest_dent_mm=round(float(-rr.min()), 3))
    bust["about"] = "outer vertex minus a quadratic fitted to the outer surface within 20 mm, along its normal; + stands out"

    meas = dict(object=NAME, construction=construction, bust_bumps=bust, v_neck=v_neck, clearance_from_true_skin_mm=clearance,
                hull_depth_mm=hull, centre_back=cb, neck_edge_off_skin_mm=neck, hem=hem, sleeves=sleeves, standoff_cloth_minus_skin_mm=standoff,
                mirror_difference_mm=mirror)
    (OUT / "tee-gen.json").write_text(json.dumps(meas, indent=1))
    print("MEASURE", json.dumps(meas)[:8000], flush=True)
    if opts.get("render", "1") != "1":
        return

    # ------------------------------------------------------------------ render: matt clay, Workbench (as the MD tee's)
    R = OUT / "render"
    R.mkdir(exist_ok=True)

    def mat(name, rgb):
        m_ = bpy.data.materials.new(name)
        m_.diffuse_color = (*rgb, 1)
        m_.roughness = 1.0
        return m_
    CLAY, SKIN, SKIRTC = mat("Clay", (.80, .77, .72)), mat("Skin", (.60, .49, .43)), mat("SkirtClay", (.55, .58, .64))
    tee.data.materials.clear()
    tee.data.materials.append(CLAY)
    body.data.materials.clear()
    body.data.materials.append(SKIN)
    skirt = [bpy.data.objects[n] for n in SKIRT]
    for o in skirt:
        o.data.materials.clear()
        o.data.materials.append(SKIRTC)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity, sh.show_shadows, sh.show_specular_highlight = True, True, False
    sh.cavity_type = "BOTH"
    sh.show_backface_culling = True
    if scene.world is None:
        scene.world = bpy.data.worlds.new("W")
    scene.world.color = (.93, .93, .93)
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    res = int(opts.get("res", 800))
    scene.render.resolution_x = scene.render.resolution_y = res
    cam = bpy.data.objects.new("Gen_Cam", bpy.data.cameras.new("Gen_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.clip_start, cam.data.clip_end = .05, 10

    def shoot(views, shown, target, scale, prefix):
        for o in scene.objects:
            if o.type == "MESH":
                o.hide_render = o not in shown
        for name, d_ in views:
            d_ = Vector(d_).normalized()
            cam.location = Vector(target) + d_ * 3
            cam.rotation_euler = (-d_).to_track_quat("-Z", "Y").to_euler()
            cam.data.ortho_scale = scale
            cam.scale = (-1, 1, 1)
            scene.render.filepath = str(R / f"{prefix}_{mdr.slug(name)}.png")
            bpy.ops.render.render(write_still=True)
    alone, worn = {tee}, {tee, body} | set(skirt)
    shoot(mdr.VIEWS_ALONE, alone, (0, YC, SOLE + 1.36), .62, "alone")
    shoot(mdr.VIEWS_WORN, worn, (0, YC, SOLE + 1.33), .80, "worn")
    for name, d_, tgt, size in mdr.CLOSE + EXTRA:
        if name.startswith("V point edge-on"):      # a cut-through: everything at x under +3 mm, seen from her left
            cam.data.clip_start = 3 - 0.003
            sh.show_backface_culling = False
        shoot([(name, d_)], worn, (tgt[0], tgt[1], SOLE + tgt[2]), size, "close")
        cam.data.clip_start = .05
        sh.show_backface_culling = True
    for name, d_, tgt, size in (("hem, front, no skirt", (0, 1, 0.1), (0, 0.04, 1.175), 0.34),
                                ("hem, her right, no skirt", (-1, 0, 0.05), (-0.06, -0.01, 1.175), 0.30),
                                ("hem, back, no skirt", (0, -1, 0.1), (0, -0.04, 1.175), 0.34)):
        shoot([(name, d_)], {tee, body}, (tgt[0], tgt[1], SOLE + tgt[2]), size, "close")
    # evidence (pass 4): the neck from above with the body in; the left underarm and the back edge of the side, shadowless,
    # the body in magenta so any skin through the tee shows at once
    shoot([("neck from above, body in", (0.0, 0.08, 1.0))], {tee, body}, (0, -0.02, SOLE + 1.52), 0.32, "close")
    MAG = mat("Magenta", (1.0, 0.0, 0.85))
    body.data.materials.clear()
    body.data.materials.append(MAG)
    sh.show_shadows, sh.show_cavity = False, False
    for name, d_, tgt, size in (("underarm (her left, from below front), body magenta, no shadows", (0.55, 0.75, -0.45), (0.13, 0.0, 1.40), 0.22),
                                ("side under the arm (her left, from behind), body magenta, no shadows", (0.6, -0.8, -0.2), (0.13, -0.02, 1.37), 0.24)):
        shoot([(name, d_)], {tee, body}, (tgt[0], tgt[1], SOLE + tgt[2]), size, "close")
    sh.show_shadows, sh.show_cavity = True, True
    body.data.materials.clear()
    body.data.materials.append(SKIN)
    for name, d_, tgt, size in mdr.SIDE_CLOSE:
        shoot([(name, d_)], alone, (tgt[0], tgt[1], SOLE + tgt[2]), size, "sidealone")
        shoot([(name, d_)], worn, (tgt[0], tgt[1], SOLE + tgt[2]), size, "sideworn")

    # guides: the painted neck band (20 mm in from the neck edge), stripes and hem band level by height, in blue, through a
    # UV map whose u is the distance from the neck edge and v the height, so each guide's edge is exact to the pixel
    dist = np.array([d.value for d in me.attributes["TT_NeckDist"].data]) / 1000    # the generator's, along the surface
    UMAX, Z0, Z1 = 0.10, zm(110.0), zm(160.0)
    uvl = me.uv_layers.new(name="guides")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uvl.data[li].uv = (min(dist[vi], UMAX) / UMAX * 0.999, (TV[vi, 2] - Z0) / (Z1 - Z0))   # u 1.0 would wrap
    me.uv_layers.active = uvl
    w_, h_ = 1000, 5000
    U = (np.arange(w_) + .5) / w_ * UMAX
    Zs = zc(Z0 + (np.arange(h_) + .5) / h_ * (Z1 - Z0))
    img = np.ones((h_, w_, 4))
    img[..., :3] = (.80, .77, .72)
    blue = (.12, .25, .78)
    rowband = Zs <= ST["band_top"]
    for lo, hi in ST["stripes"]:
        rowband |= (Zs >= lo) & (Zs <= hi)
    img[rowband, :, :3] = blue
    img[:, U <= 0.020, :3] = blue
    im = bpy.data.images.new("guides", w_, h_, alpha=True)
    im.pixels = img.ravel().tolist()
    gm = bpy.data.materials.new("Guide")
    gm.use_nodes = True
    nt = gm.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = im
    tex.interpolation = "Closest"
    tex.extension = "EXTEND"
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.nodes.active = tex
    tee.data.materials.clear()
    tee.data.materials.append(gm)
    sh.color_type = "TEXTURE"
    shoot(mdr.GUIDE_VIEWS, worn, (0, YC, SOLE + 1.33), .80, "guides")
    sh.color_type = "MATERIAL"
    tee.data.materials.clear()
    tee.data.materials.append(CLAY)

    if opts.get("raking", "1") == "1":
        import rakelib
        enter = rakelib._Stage.__enter__

        def brighter(self):
            r_ = enter(self)        # the MD tee's fill (rakelib unchanged): world 0.32, sun 2.2
            bg = next(n for n in self.world.node_tree.nodes if n.type == "BACKGROUND")
            bg.inputs["Color"].default_value = (0.32, 0.32, 0.32, 1)
            self.sun.data.energy = 2.2
            return r_
        rakelib._Stage.__enter__ = brighter
        tee.hide_render = False
        rk = mdr.RAKE + [("her left shoulder", "right", (0.12, -0.03, 1.50), 0.28), ("her right shoulder", "left", (-0.12, -0.03, 1.50), 0.28)]
        for name, view, c_, size in rk:
            for light in ("above", "side"):
                rakelib.render_tile([tee], (c_[0], c_[1], SOLE + c_[2]), view, light, R / "raking" / f"{mdr.slug(name)}_{light}.png", size)
        # views rakelib has no name for: straight down on each shoulder, up into each sleeve and armpit; lit at 17 deg
        # over the surface from the two directions named
        from mathutils import Vector as V3
        with rakelib._Stage([tee]) as st:
            for name, n_, c_, size, lights in RAKE_EXTRA + CHECKS:
                st.sun.data.use_shadow = "no shadows" not in name
                n_ = V3(n_).normalized()
                for lname, t_ in lights:
                    st.cam.location = V3((c_[0], c_[1], SOLE + c_[2])) + n_ * 3.0
                    st.cam.rotation_euler = (-n_).to_track_quat("-Z", "Y" if abs(n_.y) < 0.9 else "Z").to_euler()
                    st.cam.data.ortho_scale = size
                    bpy.context.view_layer.update()
                    t_ = V3(t_)
                    t_ = (t_ - n_ * t_.dot(n_)).normalized()
                    s_ = n_ * math.sin(math.radians(rakelib.ELEVATION)) + t_ * math.cos(math.radians(rakelib.ELEVATION))
                    st.sun.rotation_euler = s_.to_track_quat("Z", "Y").to_euler()
                    st.scene.render.filepath = str(R / "raking" / f"{mdr.slug(name)}_{mdr.slug(lname)}.png")
                    bpy.ops.render.render(write_still=True)
    print("OUT rendered", R, flush=True)


def vcut_image(lab, cut, Image, ImageDraw, font, size=480):
    """A vertical cut: body grey, the tee's outer face orange and inner face light orange, the skirt's band blue-grey, and
    at the centre back the tape line (blue dashes: each level's hull; solid blue: the straight tape). Front to the right."""
    z0, z1 = zm(cut["z_range"][0]) * 1000, zm(cut["z_range"][1]) * 1000
    segs = [np.array(cut[k]) for k in ("body", "outer", "inner", "rim", "band") if cut.get(k)]
    us = np.concatenate([g[:, :, 0].ravel() for g in segs])
    u0, u1 = us.min() - 5, us.max() + 5
    sc = (size - 40) / max(u1 - u0, z1 - z0)
    flip = -1 if cut["u_axis"] == "y" and us.mean() < 0 else 1     # the back's cuts drawn with the back to the right

    def px(u, z):
        uu = (u - (u0 + u1) / 2) * flip
        return (size / 2 + uu * sc, size - 20 - (z - z0) * sc)
    im = Image.new("RGB", (size, size), (250, 250, 250))
    d = ImageDraw.Draw(im)
    for k, col, w in (("body", (110, 110, 110), 3), ("band", (95, 110, 150), 3), ("inner", (240, 180, 120), 2), ("rim", (40, 150, 60), 2),
                      ("outer", (230, 100, 15), 3)):
        for s_ in cut.get(k, []):
            d.line([px(*s_[0]), px(*s_[1])], fill=col, width=w)
    if "tape_straight" in cut:
        T = np.array(cut["tape_straight"])
        d.line([px(*q) for q in T], fill=(40, 90, 220), width=2)
        H = np.array(cut["tape_hull"])
        for k in range(0, len(H) - 1, 2):
            d.line([px(*H[k]), px(*H[k + 1])], fill=(40, 90, 220), width=1)
    for zz in range(int(cut["z_range"][0]), int(cut["z_range"][1]) + 1):
        if zz % 2 == 0:
            y_ = px(u0, zm(zz) * 1000)[1]
            d.line([(0, y_), (8, y_)], fill=(0, 0, 0))
            if zz % 4 == 0:
                d.text((10, y_ - 9), str(zz), fill=(0, 0, 0), font=font)
    d.text((40, 4), f"{(10 * sc):.0f} px = 10 mm", fill=(0, 0, 0), font=font)
    return im


def sheet(opts):
    from PIL import Image, ImageDraw, ImageFont
    R = OUT / "render"
    try:
        font, big = ImageFont.truetype("arial.ttf", 22), ImageFont.truetype("arialbd.ttf", 30)
    except OSError:
        font = big = ImageFont.load_default()
    Tz = 480

    def tile(path_or_im, label, size=Tz):
        im = path_or_im if isinstance(path_or_im, Image.Image) else Image.open(path_or_im).convert("RGB")
        im = im.copy()
        im.thumbnail((size, size))
        c = Image.new("RGB", (size, size + 34), (243, 243, 243))
        c.paste(im, ((size - im.width) // 2, 34 + (size - im.height) // 2))
        ImageDraw.Draw(c).text((10, 5), label[:44], fill=(30, 30, 30), font=font)
        return c
    meas = json.loads((OUT / "tee-gen.json").read_text())
    src = Image.open(ROOT / "projects/tangerine-tide/reference/source/outfit.png").convert("RGB").crop((225, 300, 745, 730))
    pack = Image.open(ROOT / "projects/tangerine-tide/reference/pack/front.png").convert("RGB").crop((640, 390, 1400, 990))
    worn = {n: tile(R / f"worn_{mdr.slug(n)}.png", "worn, " + n) for n, _ in mdr.VIEWS_WORN}
    tiles = [worn["front"], tile(src, "the user's source (authority)"), tile(pack, "pack front view"), worn["back"]]
    tiles += [worn[n] for n, _ in mdr.VIEWS_WORN if n not in ("front", "back")]
    tiles += [tile(R / f"alone_{mdr.slug(n)}.png", "alone, " + n) for n, _ in mdr.VIEWS_ALONE]
    tiles += [tile(R / f"close_{mdr.slug(n)}.png", n) for n, *_ in mdr.CLOSE + EXTRA]
    for n, *_ in mdr.SIDE_CLOSE:
        tiles += [tile(R / f"sideworn_{mdr.slug(n)}.png", n), tile(R / f"sidealone_{mdr.slug(n)}.png", n + ", alone")]
    tiles += [tile(R / f"guides_{mdr.slug(n)}.png", n + " (blue: painted)") for n, _ in mdr.GUIDE_VIEWS]
    tiles += [tile(R / f"close_{mdr.slug(n)}.png", n) for n in ("hem, front, no skirt", "hem, her right, no skirt", "hem, back, no skirt",
                                                                 "neck from above, body in",
                                                                 "underarm (her left, from below front), body magenta, no shadows",
                                                                 "side under the arm (her left, from behind), body magenta, no shadows")]
    secs = json.loads((OUT / "sections.json").read_text())
    for lab in ("cleavage 137.0", "bust 139.6", "underbust 132.0", "waist 123.0"):
        tiles.append(tile(mdr.section_image(secs["level"][lab], Image, ImageDraw, font), f"cut at {lab} cm, from above"))
    # the cleavage cut enlarged, its depth under the tape written on it: the cloth's and the tape's front at x = 0
    sc_ = secs["level"]["cleavage 137.0"]
    cl = np.array(sc_["cloth"]).reshape(-1, 2)
    tp = np.array(sc_["tape"])
    cy = cl[np.abs(cl[:, 0]) < 3, 1].max()
    tpc = np.vstack([tp, tp[:1]])
    ty_ = [a[1] + (b[1] - a[1]) * (0 - a[0]) / (b[0] - a[0]) for a, b in zip(tpc[:-1], tpc[1:])
           if (a[0] <= 0 <= b[0] or b[0] <= 0 <= a[0]) and abs(b[0] - a[0]) > 1e-9 and max(a[1], b[1]) > 0]
    cleav = Image.new("RGB", (900, 900), (250, 250, 250))
    dd_ = ImageDraw.Draw(cleav)
    ppm_, cx_, cy_ = 7.5, 450, 300                       # x -60..60 mm across, y 100 (top) .. 220 mm (bottom): front down

    def bp(q):
        return (cx_ + q[0] * ppm_, cy_ + (q[1] - 140) * ppm_)
    for sg in sc_["body"]:
        dd_.line([bp(sg[0]), bp(sg[1])], fill=(90, 90, 90), width=3)
    for k in range(len(tpc) - 1):
        dd_.line([bp(tpc[k]), bp(tpc[k + 1])], fill=(40, 90, 220), width=2)
    for sg in sc_["cloth"]:
        dd_.line([bp(sg[0]), bp(sg[1])], fill=(230, 110, 20), width=3)
    dd_.line([(cx_ - 5 * ppm_, 880), (cx_ + 5 * ppm_, 880)], fill=(0, 0, 0), width=3)
    dd_.text((cx_ + 6 * ppm_, 868), "10 mm", fill=(0, 0, 0), font=font)
    dd_.text((8, 8), "cut at the cleavage, z 137.0 cm, from above; front at the bottom; grey body, blue tape line, orange cloth",
             fill=(0, 0, 0), font=font)
    dd_.text((8, 30), f"cloth at the centre front: {max(ty_) - cy:.1f} mm inside the tape line", fill=(200, 0, 0), font=font)
    tiles.append(tile(cleav, "cut at the cleavage 137.0 cm, enlarged"))
    for lab, cut in secs["vertical"].items():
        tiles.append(tile(vcut_image(lab, cut, Image, ImageDraw, font), "cut, " + lab))
    rk = mdr.RAKE + [("her left shoulder",), ("her right shoulder",)]
    tiles += [tile(R / "raking" / f"{mdr.slug(n[0])}_{light}.png", f"raking, {n[0]}, {light}") for n in rk for light in ("above", "side")]
    tiles += [tile(R / "raking" / f"{mdr.slug(n)}_{mdr.slug(ln)}.png", f"raking, {n}, {ln}") for n, _, _, _, lights in RAKE_EXTRA + CHECKS
              for ln, _ in lights]
    cols = 6
    w, h = tiles[0].size
    rows = math.ceil(len(tiles) / cols)
    im = Image.new("RGB", (cols * w + (cols + 1) * 10, rows * h + (rows + 1) * 10 + 130), (255, 255, 255))
    d = ImageDraw.Draw(im)
    c = meas["construction"]
    v = meas["v_neck"]
    d.text((12, 10), "Tangerine Tide tee, 2026-12-12: Y2K generator, pass 4 (TT_TeeY2K, clay, rest pose, true HUM_F body)",
           fill=(0, 0, 0), font=big)
    d.text((12, 52), f"{c['triangles']:,} triangles; 2 mm, inner layer {c['back_layer_share_pct']}% of the outer area; raw edges "
           f"{c['raw_open_edges']}; crossings self {c['self_crossings']}, true body {c['true_body_crossing_pairs']}; V point "
           f"{v['v_point_cm']} cm, painted band's point {v['band_point_cm']} cm (target 143.5); bust bump L/R "
           f"{meas['bust_bumps']['her left']['largest_bump_mm']} / {meas['bust_bumps']['her right']['largest_bump_mm']} mm",
           fill=(60, 60, 60), font=font)
    d.text((12, 84), "matt clay; skirt pieces blue-grey; views flipped to the game's handedness (her left on the right of a front "
           "view); cuts: grey body, blue tape line, orange cloth (outer face; light: inner), blue-grey skirt band; raking: glossy, 17 deg",
           fill=(60, 60, 60), font=font)
    for k, t in enumerate(tiles):
        im.paste(t, (10 + (k % cols) * (w + 10), 130 + 10 + (k // cols) * (h + 10)))
    im.save(OUT / "tee-gen-sheet.png")
    print("OUT", OUT / "tee-gen-sheet.png", im.size)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    if "bpy" in sys.modules:
        blender_main(opts)
    elif args and args[0] == "sheet":
        sheet(opts)
    else:
        raise SystemExit(__doc__)
