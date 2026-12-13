"""Tangerine Tide skirt, clay stage: measure the built skirt (tools/create_tangerine_tide_skirt.py) against the approved
drape (drape-v5-900.obj, projects/tangerine-tide/pattern/drape-v1.json). Reads the workbench; saves nothing.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide.blend --python-exit-code 1
      --python tools/measure_tangerine_tide_skirt.py
          projects/tangerine-tide-clothes/review/skirt-clay.json

Stand-off, hem, slits and left/right use drape-v1's methods (tools/render_tangerine_tide_md_skirt.py) so the two
records compare: rays from the hips' centre c0 at a height and an angle; off_skin = cloth's outer face minus the skin,
off_tape = minus the tape line (body-sections.json). Angles: + toward +x (the rig's _L side).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
DRAPE = ROOT / "reference/game/tangerine-tide/md/drape-v5-900.obj"
PAT = ROOT / "projects/tangerine-tide/pattern"
OUT = ROOT / "projects/tangerine-tide-clothes/review/skirt-clay.json"
SOLE = -0.00676
C0 = (0.0001, -0.0199)
RINGS = ["TT_SkirtRing_L1", "TT_SkirtRing_L2", "TT_SkirtRing_R1", "TT_SkirtRing_R2"]
PIECES = ["TT_Skirt", "TT_SkirtBand", "TT_SkirtLoops"] + RINGS


def main():
    import bmesh
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import mdlib
    import mdsew
    import meshlib as ml

    bpy.data.objects["Armature"].data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    dg = bpy.context.evaluated_depsgraph_get()
    bmb = bmesh.new()
    bmb.from_object(body, dg)
    bmb.transform(body.matrix_world)
    BODY = BVHTree.FromBMesh(bmb)
    BV = np.array([v.co[:] for v in bmb.verts])
    arm_groups = {vg.index for vg in body.vertex_groups if any(s in vg.name for s in ("Shoulder", "Elbow", "Wrist", "Finger", "Scapula", "ArmRoll", "Hand"))}
    arm = np.array([sum(g.weight for g in v.groups if g.group in arm_groups) > 0.5 for v in body.data.vertices])
    trunk_faces = [tuple(p.vertices) for p in body.data.polygons if not any(arm[i] for i in p.vertices)]
    TRUNK = BVHTree.FromPolygons([Vector(p) for p in BV], trunk_faces)
    log = {"about": __doc__.split("\n\n")[0], "body": body.name}

    def world(o):
        return [o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]

    def attr(o, name):
        a = [0] * len(o.data.polygons)
        o.data.attributes[name].data.foreach_get("value", a)
        return a
    objs = {n: bpy.data.objects[n] for n in PIECES}
    sk = objs["TT_Skirt"]
    SV, SF = world(sk)
    side, piece = attr(sk, "TT_Side"), attr(sk, "TT_Piece")
    outer_f = [f for f, s in zip(SF, side) if s == 0]
    OUTER = BVHTree.FromPolygons(SV, outer_f)
    outer_v = sorted({i for f in outer_f for i in f})
    facing_f = [f for f, s in zip(SF, side) if s == 1]
    FACING = BVHTree.FromPolygons(SV, facing_f)
    bd = objs["TT_SkirtBand"]
    BDV, BDF = world(bd)
    bside = attr(bd, "TT_Side")
    # the cloth seen from outside: the skirt's outer face and the band's outer face
    band_outer_f = [f for f, s in zip(BDF, bside) if s == 0]
    n0 = len(SV)
    CLOTH = BVHTree.FromPolygons(SV + BDV, outer_f + [tuple(i + n0 for i in f) for f in band_outer_f])

    # ---------------------------------------------------------------- triangles
    tri = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in objs.items()}
    tri["total"] = sum(tri.values())
    log["triangles"] = tri

    # ---------------------------------------------------------------- thickness and layer shares
    def thick(V, F, sides, s_from, s_to):
        T = BVHTree.FromPolygons(V, [f for f, s in zip(F, sides) if s == s_to])
        ids = sorted({i for f, s in zip(F, sides) if s == s_from for i in f})
        d = np.array([(V[i] - T.find_nearest(V[i])[0]).length * 1000 for i in ids])
        return [round(float(x), 2) for x in (np.percentile(d, 5), np.median(d), d.max())]

    def shares(sides, F):
        n = len(F)
        return {k: round(100 * sum(1 for s in sides if s == v) / n, 1) for k, v in (("outer", 0), ("facing_or_inner", 1), ("turned_edge", 2))}
    lo = objs["TT_SkirtLoops"]
    LV, LF = world(lo)
    LBVH = BVHTree.FromPolygons(LV, LF)
    # the loops are swept tubes: thickness = 2 x each profile vertex's distance to its station's centre line (16 a ring)
    linfo = json.loads(lo["tt_loops"])
    lt = []
    for name, info in linfo.items():
        a, b = info["vertices"]
        for s0 in range(a, b - 15, 16):
            ring = np.array([tuple(LV[i]) for i in range(s0, s0 + 16)])
            c = ring.mean(0)
            dd = np.linalg.norm(ring - c, axis=1)
            lt.append(2 * dd.min() * 1000)
    log["thickness_mm_p5_p50_max"] = dict(
        TT_Skirt=thick(SV, SF, side, 0, 1), TT_SkirtBand=thick(BDV, BDF, bside, 0, 1),
        TT_SkirtLoops_min_over_width=[round(float(x), 2) for x in (np.percentile(lt, 5), np.median(lt), max(lt))],
        targets=dict(TT_Skirt="2 total [brief]; pieces.json v8 says 3", TT_SkirtBand="about 2.5 [brief]; pieces.json v8 says 4",
                     TT_SkirtLoops="0.8 [brief pass 2]"))
    log["layer_share_pct_of_triangles"] = dict(TT_Skirt=shares(side, SF), TT_SkirtBand=shares(bside, BDF))

    # ---------------------------------------------------------------- raw edges and crossings
    def open_edges(F):
        return len(mdlib.open_edges(F))
    log["open_edges"] = {n: open_edges(world(o)[1]) for n, o in objs.items()}
    me = {n: ml.world_mesh(o, True) for n, o in objs.items()}
    me["body_trunk"] = ([Vector(p) for p in BV], trunk_faces)
    own, pairs = ml.crossings(me)
    log["crossings_at_rest"] = dict(self=own, between={"+".join(k): v for k, v in pairs.items()},
                                    note="body = the trunk without the arms: the rest pose is an A-pose, arms well clear of the skirt; "
                                         "the hands are measured in motion by tools/check_tangerine_tide_skirt_hands.py")
    me2 = {"skirt_all": None}
    allV, allF = [], []
    for n, o in objs.items():
        V, F = ml.world_mesh(o, True)
        k = len(allV)
        allV += list(V)
        allF += [tuple(i + k for i in f) for f in F]
    ALL = BVHTree.FromPolygons(allV, allF)
    hands_rest = len(ALL.overlap(BODY)) - len(ALL.overlap(TRUNK))
    log["crossings_at_rest"]["with_hands_in_rest_pose_face_pairs"] = hands_rest

    # ---------------------------------------------------------------- against the approved drape
    V, pieces = mdlib.read_obj(str(DRAPE))
    pan = [(n, F) for n, F in pieces if n != "Waistband"]
    PF = [f for _, F in pan for f in F]
    DR = BVHTree.FromPolygons([Vector(p) for p in V], PF)
    DRF = [f for _, F in pieces for f in F]
    DRALL = BVHTree.FromPolygons([Vector(p) for p in V], DRF)
    d_out = np.array([(SV[i] - DRALL.find_nearest(SV[i])[0]).length * 1000 for i in outer_v])
    used = sorted({i for f in PF for i in f})
    d_in = np.array([(Vector(V[i]) - OUTER.find_nearest(Vector(V[i]))[0]).length * 1000 for i in used])
    zc = np.array([(V[i][2] - SOLE) * 100 for i in used])
    th_ = np.array([math.degrees(math.atan2(V[i][0] - C0[0], V[i][1] - C0[1])) for i in used])
    build = json.loads((OUT.parent / "skirt-build.json").read_text())
    tacks_cm = build["facing"]["slit_tacks_cm"]
    slitz = (zc < max(tacks_cm) + 3.5) & (np.abs(np.abs(th_) - 57) < 14)          # slits and hem corners
    zr = np.array([V[i][2] for i in used])
    # within 30 mm of the waist seam (the drape panels' top edge at that angle): the join to the band
    tops = sorted((math.degrees(math.atan2(V[i][0] - C0[0], V[i][1] - C0[1])), V[i][2]) for i in used if (V[i][2] - SOLE) * 100 > 113.5)
    ta, tz = np.array([t for t, _ in tops]), np.array([z for _, z in tops])
    zs_ = np.array([tz[np.argmin(np.abs(((ta - t + 180) % 360) - 180))] for t in th_])
    topz = (zs_ - zr) * 1000 <= 30.5
    rest = ~(slitz | topz)

    def st(m):
        k_ = int(np.argmax(np.where(m, d_in, -1)))
        return dict(p99=round(float(np.percentile(d_in[m], 99)), 3), max=round(float(d_in[m].max()), 3), points=int(m.sum()),
                    over_1mm=int((d_in[m] > 1.0).sum()), max_at=dict(z_cm=round(float(zc[k_]), 1), angle=round(float(th_[k_]), 0)))
    log["moved_from_approved_drape_mm"] = dict(
        outer_face_to_drape=dict(p99=round(float(np.percentile(d_out, 99)), 3), max=round(float(d_out.max()), 3)),
        drape_to_outer_face=dict(p99=round(float(np.percentile(d_in, 99)), 3), max=round(float(d_in.max()), 3)),
        untouched_drape=st(rest), slits_and_hem_corners=st(slitz), top_30mm_under_the_band_seam=st(topz),
        build_log=dict(slits=build.get("slits"), join_standoff=build.get("join_standoff"), join=build.get("join"),
                       moved_dense=build.get("moved_from_drape_dense_mm"), density=build.get("density")),
        note="pass 5: no seam detail modelled. The only moves: the reduction to game density (everywhere), the slits (the front "
             "panel's edge brought level with the side panel's, item 3), the join to the band (the drape's ease bubble under the "
             "seam at the sides taken in, item 4); 'untouched' is everything else")

    # ---------------------------------------------------------------- stand-off (drape-v1's table)
    S = json.loads((PAT / "body-sections.json").read_text())
    zS, Rh = np.array(S["z_cm"]), np.array(S["r_mm"])

    def ray_r(bvh, zcm, tdeg):
        d = Vector((math.sin(math.radians(tdeg)), math.cos(math.radians(tdeg)), 0))
        c = Vector((C0[0], C0[1], SOLE + zcm / 100))
        sd = Vector((d.y, -d.x, 0))
        for off in (0, .002, -.002, .004, -.004):
            hit = bvh.ray_cast(c + d * .6 + sd * off, -d, .6)
            if hit[0] is not None:
                return ((hit[0] - sd * off) - c).length * 1000
        return None

    def tape(zcm, tdeg):
        return float(np.interp(zcm, zS, Rh[:, int(round(tdeg)) % 360]))
    ref = json.loads((PAT / "drape-v1.json").read_text())
    angles = {"front": 0, "side L": 90, "back": 180, "side R": 270, "front 20 L": 20, "front 20 R": 340,
              "back 20 L": 160, "back 20 R": 200}
    standoff = {}
    for hn in ref["standoff_mm"]:
        z = float(hn.split("(")[-1].split(",")[-1].strip(" )").split()[-1])
        row = {}
        for an, t in angles.items():
            rc, rs = ray_r(CLOTH, z, t), ray_r(TRUNK, z, t)
            was = ref["standoff_mm"][hn].get(an, {})
            row[an] = dict(off_skin=None if rc is None or rs is None else round(rc - rs, 1),
                           off_tape=None if rc is None else round(rc - tape(z, t), 1),
                           drape_off_skin=was.get("off_skin"))
        standoff[hn] = row
    log["standoff_mm"] = standoff
    # the facing's inner face off the skin (the body side of the cloth): min over the skirt
    inner_ids = sorted({i for f, s in zip(SF, side) if s == 1 for i in f})
    gin = []
    for i in inner_ids:
        q, n, _, d = TRUNK.find_nearest(SV[i])
        gin.append(d * 1000 if (SV[i] - q).dot(n) > 0 else -d * 1000)
    gin = np.array(gin)
    log["facing_off_skin_mm"] = dict(min=round(float(gin.min()), 2), p5=round(float(np.percentile(gin, 5)), 2),
                                     inside_skin=int((gin < 0).sum()))

    # ---------------------------------------------------------------- hem, slits, corners (drape-v1's method)
    P = np.array([tuple(p) for p in SV])
    po = P[outer_v]
    zmin = po[:, 2].min()
    low = po[po[:, 2] < SOLE + 0.95]
    ang = (np.degrees(np.arctan2(low[:, 0] - C0[0], low[:, 1] - C0[1])) + 360) % 360
    hem = []
    for a0 in range(0, 360, 5):
        m = (ang >= a0) & (ang < a0 + 5)
        if m.any():
            hem.append((a0 + 2.5, float((low[m][:, 2].min() - SOLE) * 100)))
    hz = np.array([h for _, h in hem])
    log["hem"] = dict(min_cm=round(hz.min(), 2), max_cm=round(hz.max(), 2), spread_mm=round(10 * (hz.max() - hz.min()), 1),
                      lowest_point_cm=round((P[:, 2].min() - SOLE) * 100, 2), drape_spread_mm=ref["hem"]["spread_mm"],
                      target_cm=85.7)

    def sang(Q):
        return np.degrees(np.arctan2(Q[:, 0] - C0[0], Q[:, 1] - C0[1]))

    def piece_pts(pid, only_outer=True):
        ids = sorted({i for f, s, p in zip(SF, side, piece) if p == pid and (s == 0 or not only_outer) for i in f})
        return P[ids]

    def slit_measure(cfP, sdP, sg, cloth_bvh, edge_lines=None):
        cl = cfP[cfP[:, 2] < cfP[:, 2].min() + .012]
        sl = sdP[sdP[:, 2] < sdP[:, 2].min() + .012]
        a_c = cl[np.argmax(sang(cl) * sg)]
        a_s = sl[np.argmin(sang(sl) * sg)]
        gaps = []
        if edge_lines is not None:
            # pass 5: the two slit edges as polylines (the outer face's open edges), cut at each height; the front edge's
            # step proud of the side edge along the side edge's normal
            def cut_at(E, z):
                best = None
                for a_, b_ in E:
                    if (a_[2] - z) * (b_[2] - z) <= 0 and a_[2] != b_[2]:
                        f_ = (z - a_[2]) / (b_[2] - a_[2])
                        q_ = a_ + (b_ - a_) * f_
                        if best is None or sang(q_[None])[0] * sg > sang(best[None])[0] * sg:
                            best = q_
                return best
            Ecf, Esd = edge_lines
            for z in np.arange(0.865, 0.970, 0.005) + SOLE:
                p = cut_at(Ecf, z)
                q = cut_at([(b_, a_) for a_, b_ in Esd], z)
                if p is None or q is None:
                    continue
                nq = cloth_bvh.find_nearest(Vector(q))[1]
                if nq.dot(Vector((q[0] - C0[0], q[1] - C0[1], 0))) < 0:
                    nq = -nq
                gaps.append((round((z - SOLE) * 100, 1), round(float(np.linalg.norm(p - q) * 1000), 2),
                             round(float(np.dot(p - q, np.array(nq[:])) * 1000), 2)))
        for z in (np.arange(0.855, 0.935, 0.006) + SOLE) if edge_lines is None else ():
            c_ = cfP[np.abs(cfP[:, 2] - z) < .0025]
            s_ = sdP[np.abs(sdP[:, 2] - z) < .0025]
            if len(c_) and len(s_):
                p, q = c_[np.argmax(sang(c_) * sg)], s_[np.argmin(sang(s_) * sg)]
                gaps.append((round((z - SOLE) * 100, 1), round(float(np.linalg.norm(p - q) * 1000), 1), None))
        t_corner = float(abs(sang(a_s[None])[0]))
        rs = ray_r(TRUNK, (a_s[2] - SOLE) * 100, t_corner if sg > 0 else 360 - t_corner)
        rc = math.hypot(a_s[0] - C0[0], a_s[1] - C0[1]) * 1000
        t_back = t_corner + math.degrees(30 / rc)
        res = {}
        for k, tb in (("3cm", t_back), ("4cm", t_corner + math.degrees(40 / rc))):
            rb_ = ray_r(cloth_bvh, (a_s[2] - SOLE) * 100 + .3, tb if sg > 0 else 360 - tb)
            rsb = ray_r(TRUNK, (a_s[2] - SOLE) * 100 + .3, tb if sg > 0 else 360 - tb)
            res[k] = None if (rb_ is None or rsb is None) else round(rb_ - rsb, 1)
        corner_off = None if rs is None else round(rc - rs, 1)
        steps = [g[2] for g in gaps if g[2] is not None]
        return dict(gap_at_hem_mm=round(float(np.linalg.norm(a_c - a_s) * 1000), 1),
                    gap_by_height_cm_mm_front_edge_proud_mm=gaps,
                    front_edge_proud_of_side_edge_mm=dict(min=round(min(steps), 2), max=round(max(steps), 2)) if steps else None,
                    side_corner_off_skin_mm=corner_off, hem_3cm_behind_off_skin_mm=res["3cm"],
                    hem_4cm_behind_off_skin_mm=res["4cm"],
                    corner_turned_out_mm=None if corner_off is None or res["3cm"] is None else round(corner_off - (res["3cm"] + res["4cm"]) / 2, 1))
    # the approved drape, by the same code
    dP = {n: np.array([V[i] for i in sorted({i for f in F for i in f})]) for n, F in pieces}
    slits = {}
    for s_, sg, pid in (("L", 1, 2), ("R", -1, 4)):
        # the slit edges of the outer face: open edges of each piece's outer faces, below the tacks, near the slit line
        def slit_edges(pc_):
            Fp = [f for f, s__, p__ in zip(SF, side, piece) if s__ == 0 and p__ == pc_]
            out_ = []
            for a_, b_ in mdlib.open_edges(Fp):
                A_, B_ = P[a_], P[b_]
                m_ = (A_ + B_) / 2
                if m_[2] - SOLE < 0.975 and abs(abs(sang(m_[None])[0]) - 57) < 10 and abs(A_[2] - B_[2]) > 0.3 * np.linalg.norm(A_[:2] - B_[:2]):
                    out_.append((A_, B_))
            return out_
        now = slit_measure(piece_pts(1), piece_pts(pid), sg, OUTER, (slit_edges(1), slit_edges(pid)))
        was = slit_measure(dP["Centre front"], dP[f"Side {s_}"], sg, DR)
        slits[s_] = dict(now=now, approved_drape=dict((k, was[k]) for k in ("gap_at_hem_mm", "side_corner_off_skin_mm",
                                                                             "hem_3cm_behind_off_skin_mm", "hem_4cm_behind_off_skin_mm",
                                                                             "corner_turned_out_mm")))
    log["slits_and_hem_corners"] = slits

    # ---------------------------------------------------------------- hull depth (tape line), front and back
    B = BV[~arm] * 1000
    hd = mdsew.hull_depth(po * 1000, B)
    tho = np.abs(sang(po))
    back = tho > 90
    log["hull_depth_mm"] = dict(
        back=dict(p95=round(float(np.percentile(hd[back], 95)), 1), max=round(float(hd[back].max()), 1),
                  deepest_z_cm=round(float((po[back][hd[back].argmax(), 2] - SOLE) * 100), 1)),
        front=dict(p95=round(float(np.percentile(hd[~back], 95)), 1), max=round(float(hd[~back].max()), 1),
                   deepest_z_cm=round(float((po[~back][hd[~back].argmax(), 2] - SOLE) * 100), 1)),
        limit=5.0, note="the skirt's outer face; positive = inside the tape line")
    BO = np.array([tuple(p) for p in BDV])
    bo_ids = sorted({i for f, s in zip(BDF, bside) if s == 0 for i in f})
    hdb = mdsew.hull_depth(BO[bo_ids] * 1000, B)
    log["hull_depth_mm"]["band_outer_max"] = round(float(hdb.max()), 1)

    # ---------------------------------------------------------------- pass 5: the band over the tucked tee
    tee = bpy.data.objects["TT_TeeY2K"]
    TV, TF = world(tee)
    TEE = BVHTree.FromPolygons(TV, TF)
    bin_ids = sorted({i for f, s in zip(BDF, bside) if s == 1 for i in f})
    tb = json.loads(bd["tt_band"])
    tee_lo = (min(p.z for p in TV) - SOLE) * 100

    def region(t):
        a = abs(t)
        return "front" if a < 30 else "sides" if 60 <= a <= 120 else "back" if a > 150 else None
    gt, gs = {}, {}
    for i in bin_ids:
        p = BDV[i]
        z = (p.z - SOLE) * 100
        t = math.degrees(math.atan2(p.x - C0[0], p.y - C0[1]))
        rg = region(t)
        if rg is None:
            continue
        q, n, _, d = TEE.find_nearest(p)
        sgn = 1 if (p - q).dot(n) > 0 else -1
        if 116.9 <= z <= 117.85:
            gt.setdefault(rg, []).append(sgn * d * 1000)
        q, n, _, d = TRUNK.find_nearest(p)
        if z < tee_lo - 0.85:
            gs.setdefault(rg, []).append(d * 1000 if (p - q).dot(n) > 0 else -d * 1000)

    def mm(L):
        return dict(min=round(float(min(L)), 2), p50=round(float(np.median(L)), 2), max=round(float(max(L)), 2), n=len(L))
    # seen from above: the band's top edge against the tee: at each angle, the least distance from the tee's outer face
    # out to the band (any face of it) over the band's top 2 mm
    BALL = BVHTree.FromPolygons(BDV, BDF)
    BO_max = max(p.z for p in BDV)
    above = []
    for t in range(0, 360, 5):
        d = Vector((math.sin(math.radians(t)), math.cos(math.radians(t)), 0))
        best = None
        for dz in np.arange(0.0002, 0.0021, 0.0002):
            c = Vector((C0[0], C0[1], BO_max - dz))
            ht = TEE.ray_cast(c + d * 0.4, -d, 0.4)
            if ht[0] is None:
                continue
            hb = BALL.ray_cast(ht[0] + d * 1e-5, d, 0.05)
            if hb[0] is not None:
                g_ = (hb[0] - ht[0]).length * 1000
                best = g_ if best is None else min(best, g_)
        if best is not None:
            above.append(best)
    # the lap: the left end's outer face against the band beside it (level rays at each row's height)
    BOUT = BVHTree.FromPolygons(BDV, band_outer_f)
    lap_step = []
    for zc_ in np.arange(114.6, 117.7, 0.3):
        rr = []
        for t in (172.0, 176.0, 178.5, -178.5, -176.0, -172.0):
            d = Vector((math.sin(math.radians(t)), math.cos(math.radians(t)), 0))
            c = Vector((C0[0], C0[1], SOLE + zc_ / 100))
            h = BOUT.ray_cast(c + d * 0.4, -d, 0.4)
            rr.append(None if h[0] is None else (h[0] - c).length * 1000)
        if None not in rr:
            lap_step.append(round(max(rr) - min(rr), 2))
    # pass 6: the outer face straight in section: each column's rows against the line from its seam row to its top row
    nbv_ = tb["columns"] * tb["rows"]
    Rr = tb["rows"]
    dev = []
    for c_i in range(tb["columns"]):
        Q = [BDV[c_i * Rr + r_] for r_ in range(Rr)]
        u_ = Q[-1] - Q[0]
        dev.append(max(((q - Q[0]) - u_ * ((q - Q[0]).dot(u_) / u_.length_squared)).length for q in Q) * 1000)
    dev = np.array(dev)
    # the lap: per column within 25 mm (along the band) of the centre back, the outer face's top and bottom corners
    # (top and bottom rows) and the edge's apex (the highest / lowest band point within 1 mm across of those corners)
    BA = np.array([tuple(p) for p in BDV])
    s_mm = np.array(tb["s_mm"])
    Ltot = float(tb.get("length_mm", 0)) or None
    lowered = tb["lowered"]
    near = [c_i for c_i in range(tb["columns"]) if s_mm[c_i] < 25 or s_mm[c_i] > s_mm.max() - 40]
    tops_, bots_, ctop, cbot = [], [], [], []
    for c_i in near:
        pt_, pb_ = BA[c_i * Rr + Rr - 1], BA[c_i * Rr]
        ctop.append(pt_[2])
        cbot.append(pb_[2])
        mt = np.linalg.norm(BA[:, :2] - pt_[:2], axis=1) < 0.001
        mb = np.linalg.norm(BA[:, :2] - pb_[:2], axis=1) < 0.001
        tops_.append(BA[mt & (BA[:, 2] > pt_[2] - 0.002), 2].max())
        bots_.append(BA[mb & (BA[:, 2] < pb_[2] + 0.002), 2].min())
    log["band_pass6"] = dict(outer_face_off_straight_line_in_section_mm=dict(max=round(float(dev.max()), 3), p95=round(float(np.percentile(dev, 95)), 3),
                                                                           p50=round(float(np.median(dev)), 3), columns=len(dev)),
                             lap_columns_near_the_centre_back_mm=dict(columns=len(near),
                                 outer_top_corner_spread=round(float(np.ptp(ctop)) * 1000, 2), top_apex_spread=round(float(np.ptp(tops_)) * 1000, 2),
                                 outer_bottom_corner_note="follows the skirt's seam line (not level by design)",
                                 note="columns within 25 mm of the centre back on the left end and 40 mm before it on the right end, underlap included; top corner = the outer face's top row"))
    log["band"] = dict(z_cm=[round((min(p.z for p in BDV) - SOLE) * 100, 2), round((BO_max - SOLE) * 100, 2)],
                       inner_face_to_tee_mm_116_9_to_117_9=dict({k: mm(v) for k, v in gt.items()}, target="0.4-0.8 [brief]"),
                       inner_face_to_skin_below_the_tee_mm=dict({k: mm(v) for k, v in gs.items()}, target="0.7-1.5 [brief]",
                                                                 note=f"below the tee's lowest point ({tee_lo:.2f} cm) less 8.5 mm"),
                       top_edge_to_tee_seen_from_above_mm=dict(min=round(min(above), 2), p50=round(float(np.median(above)), 2),
                                                              max=round(max(above), 2), angles=len(above), limit="about 1 [brief]",
                                                              note="every 5 degrees: the least level distance from the tee's outer face out to the band within the band's top 2 mm"),
                       centre_back_lap_outer_face_radial_spread_mm=dict(max=max(lap_step), each_3mm=lap_step,
                                                                        note="the outer face 1.5-8 degrees either side of the centre back, by height: how far the lapped end stands out of line"),
                       plan=dict(columns=tb["columns"], rows=tb["rows"], lap_mm=tb["lap_mm"]))

    # ---------------------------------------------------------------- pass 5: the paint guides on the mesh
    me_ = sk.data
    pa = {}
    for nm_ in ("TT_SeamLine", "TT_DartLine"):
        vals = [0.0] * len(me_.vertices)
        me_.attributes[nm_].data.foreach_get("value", vals)
        pa[nm_] = np.array(vals)
    sid = [0] * len(me_.vertices)
    me_.attributes["TT_SeamId"].data.foreach_get("value", sid)
    names = {1: "centre back", 2: "front L", 3: "front R", 4: "side L", 5: "side R", 6: "dart L", 7: "dart R"}
    sl = json.loads(sk["tt_build"])["seam_lines"]
    log["paint_guides"] = dict(uv_layers=[u.name for u in me_.uv_layers], active_uv=me_.uv_layers.active.name,
                               seam_lines_as_edge_loops={k: len(v) for k, v in sl.items()},
                               vertices_on_a_seam_line=int((pa["TT_SeamLine"] < 0.01).sum()),
                               vertices_on_a_dart_line=int((pa["TT_DartLine"] < 0.01).sum()),
                               seam_ids={names[k]: int(sum(1 for x in sid if x == k)) for k in names},
                               note="TT_SeamLine / TT_DartLine: mm on the surface to the nearest seam / dart line; TT_SeamId: which "
                                    "(1 centre back, 2-3 front L/R, 4-5 side L/R, 6-7 darts L/R); each line runs along mesh edges")

    # ---------------------------------------------------------------- rings: proud and gap
    def signed_to(bvh, p):
        q, n, _, d = bvh.find_nearest(p)
        return d * 1000 if (p - q).dot(n) > 0 else -d * 1000
    rings = {}
    centres = {}
    for rn in RINGS:
        RV, RF = world(objs[rn])
        s = np.array([signed_to(OUTER, p) for p in RV])
        R = np.array([tuple(p) for p in RV])
        c = R.mean(0)
        centres[rn] = c
        # outer diameter along the cloth: the widest spread of the ring's points
        dia = max(np.linalg.norm(R - R[k], axis=1).max() for k in range(0, len(R), 7)) * 1000
        u_, sv_, vt_ = np.linalg.svd(R - c)
        planar = float(np.ptp((R - c) @ vt_[2]) * 1000)
        rings[rn] = dict(max_off_cloth_mm=round(float(s.max()), 2), min_gap_to_cloth_mm=round(float(s.min()), 2),
                         stands_more_than_6mm_off=bool(s.max() > 6.0), thickness_across_its_plane_mm=round(planar, 2),
                         crossing_cloth=bool(s.min() < 0), centre_z_cm=round((c[2] - SOLE) * 100, 1),
                         centre_angle_deg=round(float(sang(c[None])[0]), 1), outer_diameter_mm=round(float(dia), 1))
    log["rings"] = dict(each=rings, note="pass 2: rigid flat rings in the skirt's tangent plane at their centres (brief); "
                        "flag when the rim stands more than 6 mm off the cloth; thickness across the plane = 2 mm for a flat ring")

    # ---------------------------------------------------------------- loop ends on the skirt
    ends = {}
    for name, info in linfo.items():
        a, b = info["vertices"]
        out_ = []
        for s0 in (a, b - 16):
            ring = [LV[i] for i in range(s0, s0 + 16)]
            dmin = min(signed_to(OUTER, p) for p in ring)
            out_.append(round(dmin, 2))
        ends[name] = out_
    log["loop_ends_underside_off_cloth_mm"] = dict(each=ends, note="the end station's lowest point to the skirt's outer face; "
                                                   "stitched flat = small positive (0.15 mm by design), never floating, never below")
    # each loop round its ring's rim: minimum clearance loop-to-ring (no crossing)
    lr_gap = {}
    for rn in RINGS:
        RV, _ = world(objs[rn])
        RB = BVHTree.FromPolygons(RV, world(objs[rn])[1])
        dmin = min(signed_to(RB, LV[i]) for i in range(len(LV)) if (LV[i] - Vector(centres[rn])).length < 0.05)
        lr_gap[rn] = round(dmin, 2)
    log["loops_to_rings_min_gap_mm"] = lr_gap

    # ---------------------------------------------------------------- slit heads: flatness and straight edges
    def head_resid(bvh, T):
        tt = math.degrees(math.atan2(T[0] - C0[0], T[1] - C0[1]))
        r0 = math.hypot(T[0] - C0[0], T[1] - C0[1])
        pts = []
        for a in np.arange(-60, 61, 5):
            for dz in np.arange(-60, 61, 5):
                d = Vector((math.sin(math.radians(tt + math.degrees(a / 1000 / r0))), math.cos(math.radians(tt + math.degrees(a / 1000 / r0))), 0))
                h = bvh.ray_cast(Vector((C0[0], C0[1], T[2] + dz / 1000)) + d * .5, -d, .5)
                if h[0] is not None:
                    pts.append((a, dz, math.hypot(h[0].x - C0[0], h[0].y - C0[1]) * 1000))
        A = np.array(pts)
        aa = np.abs(A[:, 0])
        M = np.stack([np.ones(len(A)), A[:, 0], A[:, 1], A[:, 0] ** 2, A[:, 0] * A[:, 1], A[:, 1] ** 2, aa, aa * A[:, 1], A[:, 0] ** 3, A[:, 1] ** 3], 1)
        fit = np.hypot(A[:, 0], A[:, 1]) > 30
        c, *_ = np.linalg.lstsq(M[fit], A[fit, 2], rcond=None)
        res = A[:, 2] - M @ c
        head = (np.hypot(A[:, 0], A[:, 1]) <= 25) & (A[:, 1] >= -5) & (np.abs(A[:, 0]) >= 4)
        # pass 4: below the head, beside the slit (where the reviewer saw the dimple: ~14 mm off the edge, ~23 mm down)
        below = (A[:, 1] < -5) & (A[:, 1] >= -35) & (np.abs(A[:, 0]) >= 6) & (np.abs(A[:, 0]) <= 30)
        k_ = np.argmin(np.where(below, res, 9))
        return dict(min=round(float(res[head].min()), 2), max=round(float(res[head].max()), 2), rms=round(float(res[head].std()), 2),
                    below_head=dict(min=round(float(res[below].min()), 2), max=round(float(res[below].max()), 2),
                                    rms=round(float(res[below].std()), 2), deepest_at_mm=[int(A[k_, 0]), int(A[k_, 1])]))

    def edges_straight(Vs, F, pid_of_face, T):
        oe = mdlib.open_edges(F)
        nb = {}
        for a_, b_ in oe:
            nb.setdefault(a_, []).append(b_)
            nb.setdefault(b_, []).append(a_)
        t0 = min(nb, key=lambda i: (Vector(Vs[i]) - Vector(T)).length)
        outp = {}
        for n0 in nb[t0]:
            path = [t0, n0]
            while True:
                nx = [j for j in nb[path[-1]] if j != path[-2]]
                if not nx:
                    break
                d = Vector(Vs[nx[0]]) - Vector(Vs[path[-1]])
                if abs(d.z) < 0.5 * math.hypot(d.x, d.y):
                    break
                path.append(nx[0])
            H, Tt = Vector(Vs[path[-1]]), Vector(Vs[t0])
            u = Tt - H
            dev = [((Vector(Vs[i]) - H) - u * ((Vector(Vs[i]) - H).dot(u) / u.length_squared)).length * 1000 for i in path]
            outp[pid_of_face.get(n0, n0)] = dict(length_mm=round(u.length * 1000, 1), max_off_straight_mm=round(max(dev), 2))
        return outp
    # the tacks on the built outer face and in the drape
    opp = {}
    for f, s_, pc in zip(SF, side, piece):
        if s_ == 0:
            for i in f:
                opp.setdefault(i, set()).add(pc)
    oo = {i for e in mdlib.open_edges(outer_f) for i in e}
    tk = [i for i in oo if len(opp[i]) > 1 and 0.88 < SV[i].z - SOLE < 1.04]
    vpn = {}
    for n_, F_ in pieces:
        for f in F_:
            for i in f:
                vpn.setdefault(i, set()).add(n_)
    heads = {}
    for i in tk:
        T = tuple(SV[i])
        sd = "L" if T[0] > 0 else "R"
        # the drape's tack: its centre-front slit edge's top (the drape's pieces are not welded)
        cf_open = {i_ for e in mdlib.open_edges(dict(pieces)["Centre front"]) for i_ in e}
        dt = min((i_ for i_ in cf_open if 0.88 < V[i_][2] - SOLE < 1.04 and (V[i_][0] > 0) == (T[0] > 0)),
                 key=lambda i_: (Vector(V[i_]) - Vector(T)).length)
        name_of = {}
        for f, s_, pc in zip(SF, side, piece):
            if s_ == 0:
                for j in f:
                    name_of.setdefault(j, ("Centre front", "Side L", "Back L", "Side R", "Back R")[pc - 1])
        dname = {j: next(iter(vpn[j])) for j in used if len(vpn[j]) == 1}
        heads[sd] = dict(head_residual_from_smooth_fit_mm=dict(now=head_resid(OUTER, T), approved_drape=head_resid(DR, tuple(V[dt]))),
                         edges_now=edges_straight([tuple(p) for p in SV], outer_f, name_of, T),
                         edges_approved_drape={n_: edges_straight([tuple(p) for p in V], dict(pieces)[n_], {}, tuple(V[dt]))
                                               for n_ in ("Centre front", f"Side {sd}")},
                         note="residual of the outer face round the head (within 25 mm, from 5 mm below the tack up, beside the "
                              "slit line) against a smooth surface fitted to the cloth 30-60 mm round it: a dimple is a negative min")
    log["slit_heads"] = heads

    # ---------------------------------------------------------------- hull depth beside the seat at the lower ring's height
    seat = {}
    for sd, sg in (("L", 1), ("R", -1)):
        m = (np.abs(po[:, 2] - (SOLE + 0.969)) < 0.015) & (sang(po) * sg > 100) & (sang(po) * sg < 170)
        seat[sd] = dict(max=round(float(hd[m].max()), 1), p95=round(float(np.percentile(hd[m], 95)), 1),
                        where_angle=round(float(abs(sang(po[m][hd[m].argmax()][None])[0])), 0))
    log["hull_depth_mm"]["beside_the_seat_at_lower_ring_height"] = dict(seat, note="z 96.9 +- 1.5 cm, 100-170 degrees from the "
                                                                          "front; the approved drape's shape, not changed (brief point 7)")

    OSN = None
    # the hollow outside each buttock at hip level: the horizontal section's depth inside its own convex hull
    hollow = {}
    for lab, bvh in (("now", OUTER), ("approved_drape", DR)):
        for sd, sg in (("L", 1), ("R", -1)):
            rows_ = []
            for zc_ in np.arange(98.0, 113.1, 1.0):
                pts = []
                for t in np.arange(70, 181, 1.0):
                    r_ = ray_r(bvh, zc_, t * sg if sg > 0 else 360 - t)
                    if r_ is not None:
                        pts.append((t, r_))
                T_ = np.radians([q[0] for q in pts])
                R_ = np.array([q[1] for q in pts])
                X, Y = R_ * np.sin(T_), R_ * np.cos(T_)
                rows_.append((zc_, X, Y, np.degrees(T_)))
            hollow[(lab, sd)] = rows_
    hol = {}
    for (lab, sd), rows_ in hollow.items():
        best = (0, None, None)
        for zc_, X, Y, T_ in rows_:
            # depth of each point below the chord over its neighbourhood (the tape line across the hollow)
            P2 = np.stack([X, Y], 1)
            for i in range(len(P2)):
                for j in range(i + 6, min(i + 60, len(P2))):
                    ch = P2[j] - P2[i]
                    nrm = np.array([ch[1], -ch[0]]) / np.linalg.norm(ch)
                    if nrm @ P2[i] < 0:
                        nrm = -nrm
                    dd = (P2[i] - P2[i + 1:j]) @ nrm
                    k = int(np.argmax(dd))
                    if dd[k] > best[0]:
                        best = (float(dd[k]), zc_, float(T_[i + 1 + k]))
        hol.setdefault(sd, {})[lab] = dict(max_depth_mm=round(best[0], 2), z_cm=best[1], angle_from_front=None if best[2] is None else round(best[2], 0))
    log["hollow_beside_the_seat_pass4"] = dict(each=hol, note="horizontal sections z 98-113 cm, 70-180 degrees from the front each side: "
                                                             "the deepest the cloth falls inside a straight line across it (the tape line) "
                                                             "between any two points up to 60 degrees apart")
    # the centre back: hem level across the seam
    lowp = po[po[:, 2] < SOLE + 0.92]
    a_ = sang(lowp)
    hl = lowp[(a_ > 170) & (a_ < 179)][:, 2].min()
    hr = lowp[(a_ < -170) & (a_ > -179)][:, 2].min()
    log["hem"]["centre_back_step_mm"] = round(float(abs(hl - hr) * 1000), 2)

    # ---------------------------------------------------------------- left against right
    M = po.copy()
    M[:, 0] = 2 * C0[0] - M[:, 0]
    dm = np.array([(OUTER.find_nearest(Vector(p))[0] - Vector(p)).length * 1000 for p in M])
    ring_mirror = {}
    for a_, b_ in (("TT_SkirtRing_L1", "TT_SkirtRing_R1"), ("TT_SkirtRing_L2", "TT_SkirtRing_R2")):
        ca, cb = centres[a_].copy(), centres[b_]
        ca[0] = 2 * C0[0] - ca[0]
        ring_mirror[f"{a_}/{b_}"] = round(float(np.linalg.norm(ca - cb) * 1000), 2)
    log["left_right_mm"] = dict(skirt_outer=dict(p50=round(float(np.median(dm)), 2), p95=round(float(np.percentile(dm, 95)), 2),
                                                 max=round(float(dm.max()), 2),
                                                 where_max_z_cm=round(float((po[dm.argmax(), 2] - SOLE) * 100), 1),
                                                 where_max_angle=round(float(sang(po[dm.argmax()][None])[0]), 0)),
                                drape_was=ref["left_right_mm"], ring_centres=ring_mirror)
    OUT.write_text(json.dumps(log, indent=1))
    print("OUT wrote", OUT, flush=True)


main()
