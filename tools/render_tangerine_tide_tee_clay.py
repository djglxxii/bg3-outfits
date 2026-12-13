"""Tangerine Tide tee, clay renders (MD pass 2; tools/import_tangerine_tide_md_tee.py builds TT_Tee). Reads the tee's
workbench copy and saves nothing.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-tee.blend --python-exit-code 1
      --python tools/render_tangerine_tide_tee_clay.py -- [only=worn,alone,close,section,guides] [res=900]
          projects/tangerine-tide-clothes/review/tee-clay/*.png and manifest.json
  tools\\bin\\blender.cmd ... --python tools/render_tangerine_tide_tee_clay.py -- only=raking
          projects/tangerine-tide-clothes/review/tee-clay/raking/TT_Tee_*.png
  python tools/render_tangerine_tide_tee_clay.py sheet
          projects/tangerine-tide-clothes/review/tee-clay-sheet.png (then strip metadata)

Matt clay in Workbench, one colour per piece (tee pale yellow, skirt orange, band purple, loops teal, rings blue-grey,
body grey), back faces culled (a one-sided game shader). Views are flipped to the game's handedness: her left is on the
right of a front view. Sections are coloured by layer: outer face orange-yellow, inner face blue, turned edge yellow; the
band purple, the body grey. The rest pose holds the arms out; the forearms and hands are cut away (in memory only).
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTD = ROOT / "projects/tangerine-tide-clothes/review/tee-clay"
SHEET = ROOT / "projects/tangerine-tide-clothes/review/tee-clay-sheet.png"
SOLE = -0.00676
C0 = (0.0, -0.010)
SKIRT = ["TT_Skirt", "TT_SkirtBand", "TT_SkirtLoops", "TT_SkirtRing_L1", "TT_SkirtRing_L2", "TT_SkirtRing_R1", "TT_SkirtRing_R2"]
COLOURS = {"TT_Tee": (0.93, 0.90, 0.78), "TT_Skirt": (0.86, 0.55, 0.30), "TT_SkirtBand": (0.62, 0.40, 0.70),
           "TT_SkirtLoops": (0.25, 0.62, 0.55), "TT_SkirtRing": (0.55, 0.62, 0.80), "body": (0.60, 0.60, 0.60)}
LAYER = {0: (0.93, 0.72, 0.35), 1: (0.30, 0.55, 0.85), 2: (0.98, 0.90, 0.20)}     # outer, inner, turned edge
BLUE = (0.05, 0.25, 0.95)


def zw(cm):
    return SOLE + cm / 100


def blender_main(opts):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import barycentric_transform
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import mdlib
    only = set(opts.get("only", "worn,alone,close,section,guides").split(","))
    res = int(opts.get("res", 900))
    OUTD.mkdir(parents=True, exist_ok=True)
    if only == {"raking"}:
        return raking()
    man_path = OUTD / "manifest.json"
    manifest = json.loads(man_path.read_text()) if man_path.exists() and "only" in opts else {}
    scene = bpy.context.scene
    bpy.data.objects["Armature"].data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    tee = bpy.data.objects["TT_Tee"]
    sk = {n: bpy.data.objects[n] for n in SKIRT}

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        m.roughness = 1.0
        return m
    for n, o in list(sk.items()) + [("TT_Tee", tee)]:
        key = "TT_SkirtRing" if n.startswith("TT_SkirtRing") else n
        o.data.materials.clear()
        o.data.materials.append(mat("clay_" + n, COLOURS[key]))
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    body.data.materials.clear()
    body.data.materials.append(mat("clay_body", COLOURS["body"]))
    G = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Elbow", "Wrist", "Finger"))}
    fore = [sum(g.weight for g in v.groups if g.group in G) > 0.5 for v in body.data.vertices]
    bmf = bmesh.new()
    bmf.from_mesh(body.data)
    bmesh.ops.delete(bmf, geom=[f for f in bmf.faces if any(fore[v.index] for v in f.verts)], context="FACES")
    bmf.to_mesh(body.data)
    bmf.free()
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity, sh.show_shadows, sh.show_specular_highlight = True, False, False
    sh.cavity_type = "BOTH"
    sh.show_backface_culling = True
    scene.display.render_aa = "8"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("W")
    scene.world.color = (0.95, 0.95, 0.95)
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    cam = bpy.data.objects.new("TT_ClayCam", bpy.data.cameras.new("TT_ClayCam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    extra = []                                           # guide curves: shown only where asked

    def shoot(name, label, shown, target, d, scale, clip=None, w=res, h=res):
        for o in scene.objects:
            if o.type in ("MESH", "CURVE"):
                o.hide_render = o not in shown
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start, cam.data.clip_end = (clip if clip is not None else 0.05), 10
        cam.scale = (-1, 1, 1)
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.filepath = str(OUTD / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        manifest[name] = label
        print("OUT", name, flush=True)

    # ---------------------------------------------------------------- the tee's landmarks from its mesh
    me = tee.data
    TV = [tee.matrix_world @ v.co for v in me.vertices]
    side = [0] * len(me.polygons)
    me.attributes["TT_Side"].data.foreach_get("value", side)
    piece = [0] * len(me.polygons)
    me.attributes["TT_Piece"].data.foreach_get("value", piece)
    seamline = [0] * len(me.vertices)
    me.attributes["TT_SeamLine"].data.foreach_get("value", seamline)
    build = json.loads(tee["tt_build"])
    SID = build["seam_ids"]
    outer_f = [tuple(p.vertices) for p in me.polygons if side[p.index] == 0]
    nb = {}
    for a, b in mdlib.open_edges(outer_f):
        nb.setdefault(a, []).append(b)
        nb.setdefault(b, []).append(a)
    seen, loops = set(), []
    for s0 in nb:
        if s0 in seen:
            continue
        lp, prev, cur = [s0], None, s0
        seen.add(s0)
        while True:
            nx = [j for j in nb[cur] if j != prev and j not in seen]
            if not nx:
                break
            prev, cur = cur, nx[0]
            lp.append(cur)
            seen.add(cur)
        loops.append(lp)

    def centre(ids):
        return sum((TV[i] for i in ids), Vector()) / len(ids)
    neck = max(loops, key=lambda lp: centre(lp).z)
    hem = min(loops, key=lambda lp: centre(lp).z)
    rest = [lp for lp in loops if lp is not neck and lp is not hem]
    sl_L = max(rest, key=lambda lp: centre(lp).x)
    vpt = TV[min([i for i in neck if TV[i].y > C0[1]], key=lambda i: TV[i].z)]
    bneck = TV[min([i for i in neck if TV[i].y < C0[1]], key=lambda i: abs(TV[i].x))]

    def seam_pts(name, left=True):
        k = SID[name] + (5 if left else 0)
        return [i for i, s in enumerate(seamline) if s == k]
    sh_L = seam_pts("shoulder")
    ahf_L, ahb_L = seam_pts("armhole_front"), seam_pts("armhole_back")
    side_L, side_R = seam_pts("side"), seam_pts("side", False)
    slc = centre(sl_L)
    arm_root = centre(ahf_L + ahb_L)
    axis = (slc - arm_root).normalized()
    dg = bpy.context.evaluated_depsgraph_get()

    def on_tee(th_deg, zcm):
        t = math.radians(th_deg)
        d = Vector((math.sin(t), math.cos(t), 0))
        o = Vector((C0[0], C0[1], zw(zcm))) + d * 0.6
        for ob in scene.objects:
            ob.hide_viewport = False
        hit, loc, *_ = scene.ray_cast(dg, o, -d)
        return tuple(loc)

    def zcm_(z):
        return (z - SOLE) * 100

    def section_poly(axis_, value, keep):
        """The outer face's cut by the plane coordinate[axis_] = value: segments kept where keep(point)."""
        segs_ = []
        for poly in me.polygons:
            if side[poly.index] != 0:
                continue
            P = [TV[i] for i in poly.vertices]
            pts = []
            for k in range(len(P)):
                a, b = P[k], P[(k + 1) % len(P)]
                if (a[axis_] - value) * (b[axis_] - value) < 0:
                    t = (value - a[axis_]) / (b[axis_] - a[axis_])
                    pts.append(a + (b - a) * t)
            if len(pts) == 2 and keep(pts[0]) and keep(pts[1]):
                segs_.append(pts)
        return segs_

    def hull_line(pts2, out_sign):
        """The convex envelope of 2D points (u, v) sorted by u: of greatest v (out_sign +1) or least v (-1): the tape line."""
        P = sorted(set(pts2))
        H_ = []
        for q in P:
            while len(H_) >= 2:
                (x1, y1), (x2, y2) = H_[-2], H_[-1]
                cr = (x2 - x1) * (q[1] - y1) - (y2 - y1) * (q[0] - x1)
                if cr * out_sign >= 0:
                    H_.pop()
                else:
                    break
            H_.append(q)
        return H_
    TAPE, TAPE_Z = {}, {}
    # centre back: the cut at x = 0, the back's outline from z 118 to 150 in (z, y); the tape is its hull on the back side
    cb = section_poly(0, 0.0, lambda q: q.y < C0[1] and zw(118.0) < q.z < zw(150.0))
    pts = [(round(q.z, 5), round(q.y, 5)) for sg_ in cb for q in sg_]
    hl = hull_line(pts, -1)                                   # out_sign -1: the envelope of least y (the back is -y)
    TAPE["centre_back"] = [Vector((0.0004, y, z)) for z, y in hl]
    # cleavage: the level cut through the bust points (the front's outermost height between z 125 and 137)
    best = None
    for zc_ in np.arange(126.0, 137.0, 0.25):
        seg_ = section_poly(2, zw(zc_), lambda q: q.y > C0[1] and abs(q.x) < 0.16)
        if seg_:
            m = max(q.y for sg_ in seg_ for q in sg_)
            if best is None or m > best[0]:
                best = (m, zw(zc_))
    TAPE_Z["cleavage"] = best[1]
    cl = section_poly(2, best[1], lambda q: q.y > C0[1] and abs(q.x) < 0.16)
    pts = [(round(q.x, 5), round(q.y, 5)) for sg_ in cl for q in sg_]
    hl = hull_line(pts, +1)                                   # +1: the envelope of greatest y (the front)
    TAPE["cleavage"] = [Vector((x, y, best[1] + 0.0004)) for x, y in hl]

    def tape_curves(polys):
        cu = bpy.data.curves.new("TT_Tape", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.0006
        for pts_ in polys.values():
            spl = cu.splines.new("POLY")
            spl.points.add(len(pts_) - 1)
            for k, q in enumerate(pts_):
                spl.points[k].co = (q.x, q.y, q.z, 1)
        ob = bpy.data.objects.new("TT_Tape", cu)
        scene.collection.objects.link(ob)
        ob.data.materials.append(mat("tape_blue", BLUE))
        return ob

    tee_set = {tee}
    skirt_set = set(sk.values())
    worn = tee_set | skirt_set | {body}
    mid = (C0[0], C0[1], zw(136.0))
    if "worn" in only:
        for n, lab, d in (("worn_front", "front, with the skirt", (0, 1, 0.05)), ("worn_back", "back", (0, -1, 0.05)),
                          ("worn_left", "her left", (1, 0, 0.03)), ("worn_right", "her right", (-1, 0, 0.03)),
                          ("worn_34front", "3/4 front (her left)", (0.75, 1, 0.08)), ("worn_34back", "3/4 back (her right)", (-0.75, -1, 0.08))):
            shoot(n, lab, worn, mid, d, 0.62)
    if "alone" in only:
        for n, lab, d in (("alone_front", "the tee alone, front", (0, 1, 0.06)), ("alone_back", "alone, back", (0, -1, 0.06)),
                          ("alone_left", "alone, her left", (1, 0, 0.04)), ("alone_above", "alone, from above into the neck", (0.01, 0.2, 1)),
                          ("alone_below", "alone, from below (inner face, turned hem)", (0.01, 0.2, -1))):
            shoot(n, lab, tee_set, mid, d, 0.62)
    if "close" in only:
        shoot("close_v_front", "close-up: the V's point, front", worn, tuple(vpt), (0, 1, 0.08), 0.07)
        shoot("close_v_edge", "close-up: the V's point edge-on, from above (the turned edge's thickness)", tee_set,
              tuple(vpt), (0.0, 0.25, 1), 0.05)
        shoot("close_back_neck", "close-up: the back neck", worn, tuple(bneck), (0, -1, 0.35), 0.13)
        c = centre(sh_L)
        shoot("close_shoulder_seam", "close-up: her left shoulder seam, from above", worn, tuple(c), (0.15, 0.1, 1), 0.12)
        shoot("close_sleeve_hem_side", "close-up: her left sleeve hem, from the front", worn, tuple(slc), (0, 1, 0.05), 0.13)
        shoot("close_sleeve_hem_end", "her left sleeve hem end-on, looking up the sleeve (tee alone)", tee_set, tuple(slc), tuple(axis), 0.13)
        shoot("close_armhole_front", "close-up: her left armhole seam, front", worn, tuple(centre(ahf_L)), (0.45, 1, 0.1), 0.16)
        shoot("close_armhole_back", "close-up: her left armhole seam, back", worn, tuple(centre(ahb_L)), (0.45, -1, 0.1), 0.16)
        top_side = max(side_L, key=lambda i: TV[i].z)
        shoot("close_underarm", "close-up: her left underarm, from below and the side (tee alone)", tee_set, tuple(TV[top_side]),
              (0.9, 0.1, -0.6), 0.14)
        for sd, sg, ids in (("L", 1, side_L), ("R", -1, side_R)):
            tgt = TV[min(ids, key=lambda i: abs(TV[i].z - zw(138.0)))]
            shoot(f"close_side_{sd}", f"her {'left' if sg > 0 else 'right'} side under the arm, front three-quarter (the drag folds)", worn,
                  tuple(tgt), (0.8 * sg, 1, 0.05), 0.2)
        shoot("close_band_front", "the tee meeting the waistband, front", worn, on_tee(0, 118.5), (0, 1, 0.3), 0.12)
        shoot("close_band_side", "the tee meeting the waistband, her left side", worn, on_tee(90, 118.5), (1, 0, 0.3), 0.12)
        shoot("close_band_back", "the tee meeting the waistband, back", worn, on_tee(180, 118.5), (0, -1, 0.3), 0.12)
    if "section" in only:
        sh.show_backface_culling = False
        layer_mats = [mat(f"layer_{k}", LAYER[k]) for k in (0, 1, 2)]
        me.materials.clear()
        for m in layer_mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", side)
        sec = tee_set | {sk["TT_SkirtBand"], sk["TT_Skirt"], body}
        shoot("section_v_point", "cut at the centre line through the V's point, looking at her right half: outer yellow-orange, inner blue, turned edge yellow",
              sec, tuple(vpt), (1, 0, 0), 0.04, clip=3.0)
        top = TV[max(sl_L, key=lambda i: TV[i].z)]
        shoot("section_sleeve_hem", "cut through her left sleeve hem at its top, along the arm, from the front: one fold (tee alone)",
              tee_set, tuple(top), (0, 1, 0), 0.025, clip=3.0)
        f_ = on_tee(0, 117.0)
        shoot("section_hem_front", "cut at the centre front: the tee's hem inside the waistband (purple), body grey", sec,
              (0.0, f_[1], zw(117.0)), (1, 0, 0), 0.035, clip=3.0)
        s_ = on_tee(90, 117.0)
        shoot("section_hem_side", "cut at her left side line, from the front: hem inside the waistband", sec,
              (s_[0], C0[1], zw(117.0)), (0, 1, 0), 0.035, clip=3.0)
        b_ = on_tee(180, 117.0)
        shoot("section_hem_back", "cut at the centre back: hem inside the waistband", sec, (0.0, b_[1], zw(117.0)), (1, 0, 0), 0.035, clip=3.0)
        hm = json.loads((ROOT / "projects/tangerine-tide-clothes/review/tee-clay.json").read_text()).get("waistband_fit", {})
        tight = hm.get("tightest_at")
        if tight:
            th_t = tight["angle_deg"]
            b2 = on_tee(th_t, tight["z_cm"])
            t = math.radians(th_t)
            shoot("section_hem_tight", f"cut at {th_t:.0f} degrees, the tightest place under the band (gap {hm['min_gap_mm']} mm)",
                  sec, b2, (math.cos(t), -math.sin(t), 0), 0.025, clip=3.0)
        # a cut across her left drag folds under the arm: the plane square to the line from the bust's point to the
        # underarm junction, through its middle [pass 2]
        for zc_, th_ in ((137.0, 72.0), (135.0, 62.0)):
            fm = on_tee(th_, zc_)
            shoot(f"section_drag_fold_{int(zc_)}", f"level cut at z {zc_:.0f} across her left drag folds under the arm, from above "
                  "(outer yellow-orange, inner blue): does a fold pass through itself?", tee_set | {body}, fm, (0, 0.0001, 1), 0.09, clip=3.0)
        tapes = []
        for nm_, poly in TAPE.items():
            tapes.append(nm_)
        tape_obj = tape_curves(TAPE)
        shoot("section_centre_back", "cut at the centre back, from her left: the tee's outer line and the tape line (blue) over the "
              "small of the back", tee_set | {body, tape_obj}, (0.0, C0[1] - 0.10, zw(128.0)), (1, 0, 0), 0.3, clip=3.0)
        cz = TAPE_Z["cleavage"]
        shoot("section_cleavage", f"cut level through the bust points (z {zcm_(cz):.1f}), from above: the tee and the tape line (blue)",
              tee_set | {body, tape_obj}, (0.0, C0[1] + 0.10, cz), (0, 0.0001, 1), 0.2, clip=3.0)
        me.materials.clear()
        me.materials.append(bpy.data.materials["clay_TT_Tee"])
        me.polygons.foreach_set("material_index", [0] * len(me.polygons))
        sh.show_backface_culling = True
    NECK_BAND_MM = 20.0                                   # [pass 2 brief]
    if "guides" in only:
        # the painted guides in blue: the neck band's two edges from tee.json's polylines through the pattern UV, the
        # stripes' and the hem band's top as level lines (tee.json stations_cm)
        pat = json.loads((ROOT / "projects/tangerine-tide/pattern/tee.json").read_text())
        notes = pat["notes"]
        uvl = me.uv_layers["pattern"].data
        lut = {}
        for pc in (1, 2):
            U, T3, F = [], [], []
            for poly in me.polygons:
                if side[poly.index] != 0 or piece[poly.index] != pc:
                    continue
                li = list(poly.loop_indices)
                k0 = len(U)
                for l in li:
                    U.append(Vector((uvl[l].uv.x, uvl[l].uv.y, 0)))
                    T3.append(TV[me.loops[l].vertex_index])
                for t in range(1, len(li) - 1):
                    F.append((k0, k0 + t, k0 + t + 1))
            lut[pc] = (BVHTree.FromPolygons(U, F), U, T3, F)
        NRM = [tee.matrix_world.to_3x3() @ v.normal for v in me.vertices]

        def to3d(pc, q):
            bvh, U, T3, F = lut[pc]
            p = Vector((q[0] / 1000, q[1] / 1000, 0))
            loc, n, fi, d = bvh.find_nearest(p)
            a, b, c = F[fi]
            P = barycentric_transform(p, U[a], U[b], U[c], T3[a], T3[b], T3[c])
            r = Vector((P.x - C0[0], P.y - C0[1], 0)).normalized()
            return P + r * 0.0006 + Vector((0, 0, 0))

        def curve(name, polys, radius=0.0007):
            cu = bpy.data.curves.new(name, "CURVE")
            cu.dimensions = "3D"
            cu.bevel_depth = radius
            for pts in polys:
                spl = cu.splines.new("POLY")
                spl.points.add(len(pts) - 1)
                for k, p in enumerate(pts):
                    spl.points[k].co = (p.x, p.y, p.z, 1)
            ob = bpy.data.objects.new(name, cu)
            scene.collection.objects.link(ob)
            ob.data.materials.append(mat("guide_blue", BLUE))
            extra.append(ob)
            return ob
        # the neck band [pass 2]: the 20 mm line of TT_NeckDist (mm from the neck's edge on the worn surface) and the
        # edge itself, on the outer face
        ND = [0.0] * len(me.vertices)
        me.attributes["TT_NeckDist"].data.foreach_get("value", ND)
        nsegs = []
        for poly in me.polygons:
            if side[poly.index] != 0:
                continue
            ids = list(poly.vertices)
            for lev in (NECK_BAND_MM,):
                pts = []
                for k in range(len(ids)):
                    a, b = ids[k], ids[(k + 1) % len(ids)]
                    if (ND[a] - lev) * (ND[b] - lev) < 0:
                        t = (lev - ND[a]) / (ND[b] - ND[a])
                        q = TV[a] + (TV[b] - TV[a]) * t
                        pts.append(q + NRM[a] * 0.0006)
                if len(pts) == 2:
                    nsegs.append(pts)
        edge = [TV[i] + NRM[i] * 0.0006 for i in neck] + [TV[neck[0]] + NRM[neck[0]] * 0.0006]
        curve("TT_GuideNeck", nsegs + [edge])
        st = notes["stations_cm"]
        levels = [st[f"stripe{k}_{e}"] for k in (1, 2, 3, 4) for e in ("top", "bottom")] + [st["band_top"]]
        segs = []
        OF = [p for p in me.polygons if side[p.index] == 0]
        for zc in levels:
            z = zw(zc)
            for poly in OF:
                P = [TV[i] for i in poly.vertices]
                pts = []
                for k in range(len(P)):
                    a, b = P[k], P[(k + 1) % len(P)]
                    if (a.z - z) * (b.z - z) < 0:
                        t = (z - a.z) / (b.z - a.z)
                        q = a + (b - a) * t
                        q = q + Vector((q.x - C0[0], q.y - C0[1], 0)).normalized() * 0.0006
                        pts.append(q)
                if len(pts) == 2:
                    segs.append(pts)
        curve("TT_GuideLevels", segs, 0.0005)
        g = tee_set | set(extra) | skirt_set | {body}
        shoot("guides_front", "painted guides in blue: neck band (20 mm from the edge on the worn surface, TT_NeckDist), stripe tops and bottoms, hem band top 120.0",
              g, mid, (0, 1, 0.05), 0.62)
        shoot("guides_back", "painted guides, back", g, mid, (0, -1, 0.05), 0.62)
        shoot("guides_neck", "painted neck band guide, close, front: a constant 20 mm band, mitred at the V", g, tuple(vpt + Vector((0, 0, 0.03))),
              (0, 1, 0.25), 0.2)
    (OUTD / "manifest.json").write_text(json.dumps(manifest, indent=1))


def raking():
    import bpy
    from mathutils import Vector
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import rakelib
    enter = rakelib._Stage.__enter__

    def brighter(self):                      # a brighter world than rakelib's 0.03, so the shadow side shows [mine: 0.25]
        r = enter(self)
        bg = next(n for n in self.world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Color"].default_value = (0.25, 0.25, 0.25, 1)
        for o in self.objects:               # the override does not reach the objects here: their slots too (in memory)
            for sl_ in o.material_slots:
                sl_.material = self.mat
        return r
    rakelib._Stage.__enter__ = brighter
    bpy.data.objects["Armature"].data.pose_position = "REST"
    bpy.context.view_layer.update()
    out = OUTD / "raking"
    rakelib.render_raking(["TT_Tee"], out, views=("front", "back", "left", "right"), lights=("above", "side"))
    tee = bpy.data.objects["TT_Tee"]
    seam = [0] * len(tee.data.vertices)
    tee.data.attributes["TT_SeamLine"].data.foreach_get("value", seam)
    SID = json.loads(tee["tt_build"])["seam_ids"]
    TV = [tee.matrix_world @ v.co for v in tee.data.vertices]
    shoot0 = rakelib._Stage.shoot

    def shoot_more(self, centre, view, light, size, path):
        """rakelib's two lights plus "below" (from under the tile) and "side2" (the other side) [pass 2]."""
        if light not in ("below", "side2"):
            return shoot0(self, centre, view, light, size, path)
        import math as m_
        n = Vector(rakelib.VIEWS[view])
        self.cam.location = Vector(centre) + n * 3.0
        self.cam.rotation_euler = (-n).to_track_quat("-Z", "Y").to_euler()
        self.cam.data.ortho_scale = size
        bpy.context.view_layer.update()
        t = Vector((0, 0, -1)) if light == "below" else -self.cam.matrix_world.col[0].xyz.normalized()
        s_ = n * m_.sin(m_.radians(rakelib.ELEVATION)) + t * m_.cos(m_.radians(rakelib.ELEVATION))
        self.sun.rotation_euler = s_.to_track_quat("Z", "Y").to_euler()
        self.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
    rakelib._Stage.shoot = shoot_more
    for sd, sg in (("L", 1), ("R", -1)):
        k = SID["shoulder"] + (5 if sg > 0 else 0)
        ids = [i for i, s in enumerate(seam) if s == k]
        c = sum((TV[i] for i in ids), Vector()) / len(ids)
        rakelib.VIEWS[f"shoulder{sd}"] = (0.25 * sg, 0.15, 1.0)
        for light in ("above", "side"):
            rakelib.render_tile(["TT_Tee"], tuple(c), f"shoulder{sd}", light, out / f"TT_Tee_shoulder{sd}_{light}.png", size=0.16)
        k = SID["sleeve"] + (5 if sg > 0 else 0)
        ids = [i for i, s in enumerate(seam) if s == k]
        c = sum((TV[i] for i in ids), Vector()) / len(ids)
        for view in ("front", "back"):
            for light in ("side", "above"):           # a second light on the sleeves [pass 2]
                rakelib.render_tile(["TT_Tee"], tuple(c), view, light, out / f"TT_Tee_sleeve{sd}_{view}_{light}.png", size=0.16)
        # the sleeve from its own front and from under the arm, lit from below and both sides [pass 2: her left's were dark]
        rakelib.VIEWS[f"sleeve{sd}front"] = (0.35 * sg, 1.0, 0.0)
        rakelib.VIEWS[f"sleeve{sd}under"] = (0.35 * sg, 0.15, -1.0)
        for view, lights in ((f"sleeve{sd}front", ("side", "side2")), (f"sleeve{sd}under", ("below", "side", "side2"))):
            for light in lights:
                rakelib.render_tile(["TT_Tee"], tuple(c), view, light, out / f"TT_Tee_{view}_{light}.png", size=0.16)
    # tiles that caught only a sliver of the tee (under 12% of the frame) say nothing: removed [mine]
    import numpy as np
    for f in sorted(out.glob("TT_Tee_*.png")):
        im = bpy.data.images.load(str(f))
        px = np.array(im.pixels[:]).reshape(-1, 4)[:, :3]
        bg = px[0]
        share = float((np.abs(px - bg).sum(1) > 0.02).mean())
        bpy.data.images.remove(im)
        if share < 0.12:
            f.unlink()
            print("OUT dropped", f.name, round(share, 3))


def sheet(opts):
    from PIL import Image, ImageDraw, ImageFont
    man = json.loads((OUTD / "manifest.json").read_text())
    try:
        font, big = ImageFont.truetype("arial.ttf", 20), ImageFont.truetype("arialbd.ttf", 30)
    except OSError:
        font = big = ImageFont.load_default()
    T = 460

    def tile(path, label):
        im = Image.open(path).convert("RGB")
        im.thumbnail((T, T))
        c = Image.new("RGB", (T, T + 56), (243, 243, 243))
        c.paste(im, ((T - im.width) // 2, 56 + (T - im.height) // 2))
        d = ImageDraw.Draw(c)
        words, lines, cur = label.split(), [], ""
        for w_ in words:
            if d.textlength(cur + " " + w_, font=font) > T - 12:
                lines.append(cur)
                cur = w_
            else:
                cur = (cur + " " + w_).strip()
        lines.append(cur)
        for k, ln in enumerate(lines[:2]):
            d.text((6, 4 + 24 * k), ln, fill=(20, 20, 20), font=font)
        return c
    src = Image.open(ROOT / "projects/tangerine-tide/reference/source/outfit.png").convert("RGB")
    crop = src.crop((300, 290, 740, 720))
    cp = OUTD / "_source_tee_crop.png"
    crop.save(cp)
    order = ["worn_front", "__src", "worn_back", "worn_left", "worn_right", "worn_34front", "worn_34back",
             "alone_front", "alone_back", "alone_left", "alone_above", "alone_below",
             "close_v_front", "close_v_edge", "section_v_point", "close_back_neck", "close_shoulder_seam", "close_armhole_front",
             "close_armhole_back", "close_underarm", "close_side_L", "close_side_R", "close_sleeve_hem_side", "close_sleeve_hem_end",
             "section_sleeve_hem", "close_band_front", "close_band_side", "close_band_back", "section_hem_front", "section_hem_side",
             "section_hem_back", "section_hem_tight", "section_drag_fold_137", "section_drag_fold_135", "section_centre_back", "section_cleavage",
             "guides_front", "guides_back", "guides_neck"]
    tiles = []
    for k in order:
        if k == "__src":
            tiles.append(tile(cp, "the user's source picture, the tee (the authority)"))
        elif (OUTD / f"{k}.png").exists():
            tiles.append(tile(OUTD / f"{k}.png", man.get(k, k)))
    for p in sorted((OUTD / "raking").glob("TT_Tee_*.png")):
        tiles.append(tile(p, "raking glossy " + p.stem.replace("TT_Tee_", "").replace("_", " ")))
    cols = 7
    w, h = tiles[0].size
    rows = math.ceil(len(tiles) / cols)
    im = Image.new("RGB", (cols * w + (cols + 1) * 8, rows * h + (rows + 1) * 8 + 96), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 10), opts.get("title", "Tangerine Tide tee, clay, MD pass 2, 2026-12-12"), fill=(0, 0, 0), font=big)
    d.text((12, 54), "matt clay (tee pale yellow, skirt orange, band purple, loops teal, rings blue-grey, body grey); sections by layer "
           "(outer yellow-orange, inner blue, turned edge yellow); views flipped to the game's handedness (her left on the right of a "
           "front view); rest pose, forearms and hands cut away; painted guides blue", fill=(60, 60, 60), font=font)
    for k, t in enumerate(tiles):
        im.paste(t, (8 + (k % cols) * (w + 8), 96 + 8 + (k // cols) * (h + 8)))
    im.save(SHEET)
    cp.unlink()
    print("OUT", SHEET, im.size)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    if "bpy" in sys.modules:
        blender_main(opts)
    elif args and args[0] == "sheet":
        sheet(opts)
    else:
        raise SystemExit(__doc__)
