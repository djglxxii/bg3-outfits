"""Tangerine Tide skirt, clay pass renders (tools/create_tangerine_tide_skirt.py builds it). Reads the workbench and
saves nothing.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide.blend --python-exit-code 1
      --python tools/render_tangerine_tide_skirt_clay.py -- [only=worn,alone,close,section,raking] [res=900]
          projects/tangerine-tide-clothes/review/skirt-clay/*.png and manifest.json
  python tools/render_tangerine_tide_skirt_clay.py sheet [title="..."]
          projects/tangerine-tide-clothes/review/skirt-clay-sheet.png (then strip metadata)

Matt clay in Workbench, one colour per piece, back faces culled (a one-sided game shader). Views are flipped to the
game's handedness, as the other review renders: her left is on the right of a front view. Sections (cut-aways) are
coloured by layer, not by piece: outer face, facing, turned edge. Pass 5: the tee (TT_TeeY2K, pale yellow) is worn in the
worn views, the band close-ups and the band cuts; "guides_*" draw the painted lines from the skirt's attributes (EEVEE):
seam lines, darts, the zigzag beside the front seams, the zip, the bar tacks, the hem and slit topstitching.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTD = ROOT / "projects/tangerine-tide-clothes/review/skirt-clay"
SHEET = ROOT / "projects/tangerine-tide-clothes/review/skirt-clay-sheet.png"
SOLE = -0.00676
C0 = (0.0001, -0.0199)
PIECES = ["TT_Skirt", "TT_SkirtBand", "TT_SkirtLoops", "TT_SkirtRing_L1", "TT_SkirtRing_L2", "TT_SkirtRing_R1", "TT_SkirtRing_R2"]
TEE = "TT_TeeY2K"
COLOURS = {"TT_Skirt": (0.86, 0.55, 0.30), "TT_SkirtBand": (0.62, 0.40, 0.70), "TT_SkirtLoops": (0.25, 0.62, 0.55),
           "TT_SkirtRing": (0.55, 0.62, 0.80), "body": (0.60, 0.60, 0.60), TEE: (0.93, 0.88, 0.60)}
LAYER = {0: (0.86, 0.55, 0.30), 1: (0.30, 0.55, 0.85), 2: (0.95, 0.85, 0.25)}     # outer, facing, turned edge


def zw(cm):
    return SOLE + cm / 100


def blender_main(opts):
    import bpy
    import numpy as np
    from mathutils import Vector
    only = set(opts.get("only", "worn,alone,close,section,raking").split(","))
    res = int(opts.get("res", 900))
    OUTD.mkdir(parents=True, exist_ok=True)
    man_path = OUTD / "manifest.json"
    manifest = json.loads(man_path.read_text()) if man_path.exists() and "only" in opts else {}
    scene = bpy.context.scene
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    objs = {n: bpy.data.objects[n] for n in PIECES}
    tee = bpy.data.objects[TEE]

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        m.roughness = 1.0
        return m
    if only == {"raking"}:
        return raking(OUTD)
    if only == {"guides"}:
        return guides(OUTD, res)
    for n, o in objs.items():
        key = "TT_SkirtRing" if n.startswith("TT_SkirtRing") else n
        o.data.materials.clear()
        o.data.materials.append(mat("clay_" + n, COLOURS[key]))
    body.data.materials.clear()
    body.data.materials.append(mat("clay_body", COLOURS["body"]))
    tee.data.materials.clear()
    tee.data.materials.append(mat("clay_tee", COLOURS[TEE]))
    # the rest pose holds the arms out (an A-pose): the forearms and hands stand between a side camera and the skirt,
    # so they are cut away here (in memory; nothing is saved)
    import bmesh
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

    def shoot(name, label, shown, target, d, scale, clip=None, w=res, h=res):
        for o in scene.objects:
            if o.type == "MESH":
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

    skirt_set = set(objs.values())
    worn = skirt_set | {body, tee}
    mid = (C0[0], C0[1], zw(101.5))
    dg = bpy.context.evaluated_depsgraph_get()

    def ring_frame(name):
        """A ring's centre, its normal (out of the cloth) and its horizontal 'across' (toward the front), from its mesh."""
        o = objs[name]
        P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        c = P.mean(0)
        n = np.linalg.svd(P - c)[2][2]
        if n[0] * (c[0] - C0[0]) + n[1] * (c[1] - C0[1]) < 0:
            n = -n
        u = np.cross((0, 0, 1), n)
        u /= np.linalg.norm(u)
        if u[1] < 0:
            u = -u
        return c, n, u

    def on_skirt(th_deg, zcm):
        """The skirt's outer face at angle th (from the front, + toward her left) and height zcm."""
        t = math.radians(th_deg)
        d = Vector((math.sin(t), math.cos(t), 0))
        o = Vector((C0[0], C0[1], zw(zcm))) + d * 0.6
        hit, loc, *_ = scene.ray_cast(dg, o, -d)
        return tuple(loc)

    TACK = 97.7                                           # the slits' top [pieces.json v9]
    if "worn" in only:
        for n, lab, d in (("worn_front", "front", (0, 1, 0.05)), ("worn_back", "back", (0, -1, 0.05)),
                          ("worn_left", "her left", (1, 0, 0.03)), ("worn_right", "her right", (-1, 0, 0.03)),
                          ("worn_34front", "3/4 front (her left)", (0.75, 1, 0.08)), ("worn_34back", "3/4 back (her right)", (-0.75, -1, 0.08))):
            shoot(n, lab, worn, mid, d, 0.62)
    if "alone" in only:
        for n, lab, d in (("alone_front", "alone, front", (0, 1, 0.08)), ("alone_back", "alone, back", (0, -1, 0.08)),
                          ("alone_left", "alone, her left", (1, 0, 0.05)), ("alone_above", "alone, from above", (0.02, 0.25, 1)),
                          ("alone_below", "alone, from below (the facing)", (0.02, 0.25, -1))):
            shoot(n, lab, skirt_set, mid, d, 0.56)
    if "close" in only:
        # the left slit, square to it, and from below-front so the turned edge shows
        shoot("close_slit", "close-up: her left slit (120 mm) and its turned edges", worn, on_skirt(57, 91.7), (0.83, 0.55, 0.02), 0.16)
        shoot("close_slit_open", "her left slit from the front three-quarter (rest pose: the edges hang level, 2.4 mm apart)", worn,
              on_skirt(60, 91.0), (0.55, 1, 0.05), 0.20)
        shoot("close_slit_low", "close-up: her left slit from below", skirt_set, on_skirt(57, 87.5), (0.8, 0.5, -0.45), 0.13)
        shoot("close_hem", "close-up: the hem at her left side from below", skirt_set, (0.19, 0.02, zw(86.0)), (1, 0.2, -0.55), 0.12)
        shoot("close_band_side", "close-up: waistband top and its seam to the skirt, her left side", worn, (0.14, -0.02, zw(115.5)), (1, 0.15, 0.35), 0.12)
        shoot("close_band_front", "close-up: waistband, front", worn, (0.0, 0.11, zw(115.5)), (0.25, 1, 0.3), 0.12)
        shoot("close_band_above", "the band's top from above, the tee tucked in (cut 4 mm above the band's top)", worn | {tee},
              (0.0, 0.0, zw(117.9)), (0.0, 0.0001, 1), 0.36, clip=3.0 - 0.004)
        for side, sg in (("L", 1), ("R", -1)):
            t = math.radians(108 * sg)
            shoot(f"close_sideback_top_{side}", f"close-up: the top of her {'left' if sg > 0 else 'right'} side-back seam under the band",
                  worn, on_skirt(108 * sg, 112.5), (math.sin(t), math.cos(t), 0.25), 0.07)
        shoot("close_cb", "close-up: the centre back", worn, (0.0, -0.08, zw(111.0)), (0, -1, 0.1), 0.17)
        c1, n1, u1 = ring_frame("TT_SkirtRing_L1")
        c2, n2, u2 = ring_frame("TT_SkirtRing_L2")
        nm = (n1 + n2) / np.linalg.norm(n1 + n2)
        shoot("close_rings_face", "close-up: her left rings and their three loops, face-on", skirt_set, tuple((c1 + c2) / 2), tuple(nm), 0.22)
        shoot("close_ring_upper_edge", "close-up: her left upper ring edge-on, from the front", skirt_set, tuple(c1), tuple(u1), 0.08)
        shoot("close_ring_lower_edge", "close-up: her left lower ring edge-on, from the back", skirt_set, tuple(c2), tuple(-u2), 0.08)
        shoot("close_rings_above", "close-up: her left upper ring from above (loop round the rim)", skirt_set,
              tuple(c1 + np.array((0, 0, 0.026))), tuple(n1 + np.array((0, 0, 0.9))), 0.08)
        r1, rn1, _ = ring_frame("TT_SkirtRing_R1")
        r2, rn2, _ = ring_frame("TT_SkirtRing_R2")
        shoot("close_rings_right", "close-up: her right rings and loops, face-on", skirt_set, tuple((r1 + r2) / 2),
              tuple((rn1 + rn2) / np.linalg.norm(rn1 + rn2)), 0.22)
        # pass 2: the centre-back lap of the band, and the slit heads
        bv = np.array([tuple(objs["TT_SkirtBand"].matrix_world @ v.co) for v in objs["TT_SkirtBand"].data.vertices])
        yb = float(bv[np.abs(bv[:, 0]) < 0.01][:, 1].min())
        shoot("close_cb_lap", "close-up: the band's centre-back break: the left end lapped over the right end's underlap", worn,
              (0.0, yb, zw(115.6)), (0.25, -1, 0.15), 0.06)
        for side, sg in (("L", 1), ("R", -1)):
            th = math.radians(56.9 * sg)
            tgt = on_skirt(56.9 * sg, TACK + 0.2)
            shoot(f"close_slit_head_{side}", f"close-up: the head of her {'left' if sg > 0 else 'right'} slit (bar tack), matt", worn,
                  tgt, (math.sin(th), math.cos(th), 0.02), 0.07)
        # pass 4: a loop end and a strap end edge-on (looking across the strip, only the 10 mm nearest the camera
        # clipped away from what lies in front): a folded end shows rounded, not square-cut
        for nm_, lab_ in (("L_top", "her left top loop's upper end"), ("L_strap", "her left middle strap's end")):
            a_, b_ = json.loads(objs["TT_SkirtLoops"]["tt_loops"])[nm_]["vertices"]
            LV = np.array([tuple(objs["TT_SkirtLoops"].matrix_world @ objs["TT_SkirtLoops"].data.vertices[i].co) for i in range(a_, b_)])
            st_ = [LV[k:k + 16].mean(0) for k in range(0, len(LV) - 15, 16)]
            ends = [st_[0], st_[-1]]
            far = max(ends, key=lambda e: min(np.linalg.norm(e - c1), np.linalg.norm(e - c2)))
            shoot(f"close_{nm_}_end_edge", f"close-up: {lab_}, edge-on (turned under: a rounded fold, the cut edge hidden)",
                  skirt_set, tuple(far), tuple(u1), 0.025)          # pass 5: no near clip (its cut drew the pass-4 'fins')
    if "section" in only:
        # cut-aways coloured by layer: the near clip plane at x = 0 (the centre front and back), and through the left
        # rings (x at the side); culling off so the inside of each shell shows
        sh.show_backface_culling = False
        layer_mats = [mat(f"layer_{k}", LAYER[k]) for k in (0, 1, 2)]
        keep = {}
        for n in ("TT_Skirt", "TT_SkirtBand"):
            o = objs[n]
            keep[n] = list(o.data.materials)
            o.data.materials.clear()
            for m in layer_mats:
                o.data.materials.append(m)
            side = [0] * len(o.data.polygons)
            o.data.attributes["TT_Side"].data.foreach_get("value", side)
            o.data.polygons.foreach_set("material_index", side)
        bv = np.array([tuple(objs["TT_SkirtBand"].matrix_world @ v.co) for v in objs["TT_SkirtBand"].data.vertices])
        yf = float(bv[np.abs(bv[:, 0]) < 0.004][:, 1].max())
        yb = float(bv[np.abs(bv[:, 0] - 0.012) < 0.002][:, 1].min())
        sk = objs["TT_Skirt"]
        sv = np.array([tuple(sk.matrix_world @ v.co) for v in sk.data.vertices])
        ys = float(sv[(np.abs(sv[:, 0] - 0.012) < 0.002) & (np.abs(sv[:, 2] - zw(112.5)) < 0.004)][:, 1].min())
        xs = float(bv[np.abs(bv[:, 1] - C0[1]) < 0.003][:, 0].max())
        tee_keep = list(tee.data.materials)
        tee.data.materials.clear()
        tee.data.materials.append(mat("sec_tee", COLOURS[TEE]))
        cut_set = {objs["TT_Skirt"], objs["TT_SkirtBand"], tee, body}
        cb_x = 0.0
        for n, lab, tgt, d, sc in (
                ("cut_band_front", "cut at the centre front through band, tee and body (from her left): band purple-layered, tee yellow, body grey",
                 (0.0, yf - 0.004, zw(116.4)), (1, 0, 0), 0.045),
                ("cut_band_side", "cut at her left side line through band, tee and body (from the front)", (xs - 0.004, C0[1], zw(116.4)), (0, 1, 0), 0.045),
                ("cut_band_cb", "cut 3 mm right of the centre back through band, tee and body (from her right): the underlap",
                 (-0.003, yb + 0.004, zw(116.4)), (-1, 0, 0), 0.045),
                ("cut_band_cb_left", "cut 8 mm left of the centre back (from her left): left end over the underlap, both half thickness",
                 (0.008, yb + 0.004, zw(116.4)), (1, 0, 0), 0.045)):
            shoot(n, lab, cut_set, tgt, d, sc, clip=3.0)
        for n, lab, tgt, d, sc in (
                ("section_cf_hem", "inside, cut at the centre line, looking at her right half: facing blue, turned edges yellow at the hem", (0, 0.085, zw(86.5)), (1, 0, 0), 0.05),
                ("section_cf_band", "cut at the centre front: the band seamed to the skirt's top", (0, yf - 0.002, zw(115.6)), (1, 0, 0), 0.035),
                ("section_side_band", "cut at her left side line, from the front: the band's seam to the skirt", (xs - 0.002, C0[1], zw(115.6)), (0, 1, 0), 0.035),
                ("section_cb_close", "cut 12 mm left of the centre back, closer: skirt and its facing just below the band", (0.012, ys + 0.001, zw(112.5)), (1, 0, 0), 0.015),
                ("section_cb_hem", "inside, cut 12 mm left of the centre back: the hem fold", (0.012, -0.12, zw(86.8)), (1, 0, 0), 0.06)):
            shoot(n, lab, {objs["TT_Skirt"], objs["TT_SkirtBand"]}, tgt, d, sc, clip=3.0)
        # through the left upper ring: near clip at y = ring centre's y, looking from the front
        lr, l2 = objs["TT_SkirtRing_L1"], objs["TT_SkirtRing_L2"]
        c, _, u = ring_frame("TT_SkirtRing_L1")
        c2, _, u2 = ring_frame("TT_SkirtRing_L2")
        shoot("section_ring", "cut through her left upper ring at its centre, from the front: the loops round the rims, stitched down",
              {objs["TT_Skirt"], objs["TT_SkirtLoops"], lr}, tuple(c), tuple(u), 0.08, clip=3.0)
        shoot("section_ring_top", "cut through her left upper ring's centre, closer: its top rim and the top loop round it",
              {objs["TT_Skirt"], objs["TT_SkirtLoops"], lr}, (c[0], c[1], c[2] + 0.021), tuple(u), 0.025, clip=3.0)
        m = (c + c2) / 2
        um = (u + u2) / np.linalg.norm(u + u2)
        shoot("section_strap", "cut along the rings' centre line through both her left rings: the middle strap, its ends folded round the rims",
              {objs["TT_Skirt"], objs["TT_SkirtLoops"], lr, l2}, tuple(m), tuple(um), 0.15, clip=3.0)
        # a horizontal cut through her left slit at mid-height, from above: both edges' turned folds and the facing
        shoot("section_slit_mid", "cut level through her left slit at mid-height (z 91.7), from above: both edges turned, facing blue",
              {objs["TT_Skirt"]}, on_skirt(57, 91.7), (0, 0.0001, 1), 0.035, clip=3.0)
        tee.data.materials.clear()
        for m in tee_keep:
            tee.data.materials.append(m)
        for n, o in objs.items():
            if n in keep:
                o.data.materials.clear()
                for m in keep[n]:
                    o.data.materials.append(m)
                o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        sh.show_backface_culling = True
    (OUTD / "manifest.json").write_text(json.dumps(manifest, indent=1))
    if "raking" in only:
        print("OUT raking runs on its own (only=raking): the clay materials above would show through its override")


def guides(OUTD, res):
    """The painted lines drawn from the skirt's attributes on the clay (EEVEE, in memory; nothing saved): seam lines
    dark red, darts blue, the zigzag beside the front seams and round the slits green, the zip black, the bar tacks
    magenta, the hem and slit topstitching orange-brown. Distances to the hem, the slit edges, the tacks, the front
    seams and the centre back are computed here from the outer sheet (tt_build); seam and dart lines are the mesh's own
    TT_SeamLine / TT_DartLine / TT_SeamId."""
    import bpy
    import numpy as np
    from mathutils import Vector
    man_path = OUTD / "manifest.json"
    manifest = json.loads(man_path.read_text()) if man_path.exists() else {}
    sc = bpy.context.scene
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    sk = bpy.data.objects["TT_Skirt"]
    me = sk.data
    tb = json.loads(sk["tt_build"])
    V = np.array([tuple(sk.matrix_world @ v.co) for v in me.vertices])
    side = [0] * len(me.polygons)
    me.attributes["TT_Side"].data.foreach_get("value", side)
    ec = {}
    for poly, s_ in zip(me.polygons, side):
        if s_ != 0:
            continue
        for k in poly.edge_keys:
            ec[k] = ec.get(k, 0) + 1
    bnd = [k for k, c in ec.items() if c == 1]
    tacks = [V[i] for i in tb["tacks"]]

    def zc(p):
        return (p[2] - SOLE) * 100

    def th(p):
        return math.degrees(math.atan2(p[0] - C0[0], p[1] - C0[1]))
    slit_e, hem_e = [], []
    for a, b in bnd:
        m = (V[a] + V[b]) / 2
        if zc(m) > 110:
            continue
        near_tack = any(abs(((th(m) - th(t) + 180) % 360) - 180) < 8 and m[2] < t[2] + 1e-4 for t in tacks)
        flat = abs(V[a][2] - V[b][2]) < 0.5 * np.linalg.norm(V[a][:2] - V[b][:2])
        (slit_e if near_tack and not flat else hem_e).append((a, b))

    def dist_edges(E_):
        A = np.array([V[a] for a, b in E_])
        B = np.array([V[b] for a, b in E_])
        e = B - A
        ll = np.maximum((e ** 2).sum(1), 1e-18)
        out_ = np.empty(len(V))
        for s0 in range(0, len(V), 1500):
            P = V[s0:s0 + 1500]
            t = np.clip(((P[:, None] - A[None]) * e[None]).sum(2) / ll[None], 0, 1)
            X = A[None] + t[..., None] * e[None]
            out_[s0:s0 + 1500] = np.sqrt(((P[:, None] - X) ** 2).sum(2)).min(1)
        return out_ * 1000

    def chain_edges(nm):
        ch = tb["seam_lines"][nm]
        return list(zip(ch, ch[1:]))
    zip_top = max(V[i][2] for i in tb["seam_lines"]["centre back"])
    cb_e = [(a, b) for a, b in chain_edges("centre back") if V[a][2] > zip_top - 0.143 and V[b][2] > zip_top - 0.143]
    att = {"g_hem": dist_edges(hem_e), "g_slit": dist_edges(slit_e), "g_front": dist_edges(chain_edges("front L") + chain_edges("front R")),
           "g_zip": dist_edges(cb_e), "g_tack": np.min([np.linalg.norm(V - t, axis=1) for t in tacks], 0) * 1000}
    for k, v in att.items():
        if k in me.attributes:
            me.attributes.remove(me.attributes[k])
        a_ = me.attributes.new(k, "FLOAT", "POINT")
        a_.data.foreach_set("value", [float(x) for x in v])
    m = bpy.data.materials.new("guides")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 1.0

    def band_mask(name, lo, hi):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = name
        g = nt.nodes.new("ShaderNodeMath")
        g.operation = "GREATER_THAN"
        g.inputs[1].default_value = lo
        nt.links.new(a.outputs["Fac"], g.inputs[0])
        l_ = nt.nodes.new("ShaderNodeMath")
        l_.operation = "LESS_THAN"
        l_.inputs[1].default_value = hi
        nt.links.new(a.outputs["Fac"], l_.inputs[0])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "MULTIPLY"
        nt.links.new(g.outputs[0], mm.inputs[0])
        nt.links.new(l_.outputs[0], mm.inputs[1])
        return mm.outputs[0]
    col = None
    base = nt.nodes.new("ShaderNodeRGB")
    base.outputs[0].default_value = (0.86, 0.62, 0.42, 1)
    col = base.outputs[0]
    layers = [(band_mask("g_front", 2.5, 5.5), (0.10, 0.60, 0.15)), (band_mask("g_slit", 2.5, 5.5), (0.10, 0.60, 0.15)),
              (band_mask("g_hem", 19.4, 20.6), (0.45, 0.20, 0.05)), (band_mask("g_slit", 9.4, 10.6), (0.45, 0.20, 0.05)),
              (band_mask("TT_SeamLine", -1.0, 0.7), (0.70, 0.02, 0.02)), (band_mask("TT_DartLine", -1.0, 0.7), (0.05, 0.15, 0.85)),
              (band_mask("g_zip", -1.0, 1.4), (0.02, 0.02, 0.02)), (band_mask("g_tack", -1.0, 4.0), (0.85, 0.05, 0.75))]
    for fac, rgb in layers:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(fac, mx.inputs[0])
        nt.links.new(col, mx.inputs[6])
        mx.inputs[7].default_value = (*rgb, 1)
        col = mx.outputs[2]
    nt.links.new(col, bsdf.inputs["Base Color"])
    keep = list(me.materials)
    me.materials.clear()
    me.materials.append(m)

    def plain(name, rgb):
        mt = bpy.data.materials.new(name)
        mt.use_nodes = True
        b_ = next(n for n in mt.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b_.inputs["Base Color"].default_value = (*rgb, 1)
        b_.inputs["Roughness"].default_value = 1.0
        return mt
    others = {"TT_SkirtBand": (0.62, 0.40, 0.70), "TT_SkirtLoops": (0.25, 0.62, 0.55), "HUM_F_NKD_Body_A_Mesh": (0.6, 0.6, 0.6)}
    for n_, rgb in others.items():
        o = bpy.data.objects[n_]
        o.data.materials.clear()
        o.data.materials.append(plain("g_" + n_, rgb))
    for k_ in (1, 2):
        for sd in "LR":
            o = bpy.data.objects[f"TT_SkirtRing_{sd}{k_}"]
            o.data.materials.clear()
            o.data.materials.append(plain("g_ring", (0.55, 0.62, 0.80)))
    shown = {bpy.data.objects[n] for n in PIECES} | {bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]}
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    if sc.world is None:
        sc.world = bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    bg.inputs["Strength"].default_value = 0.9
    sun = bpy.data.objects.new("g_sun", bpy.data.lights.new("g_sun", "SUN"))
    sun.data.energy = 1.5
    sc.collection.objects.link(sun)
    sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = False
    cam = bpy.data.objects.new("g_cam", bpy.data.cameras.new("g_cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    for o in sc.objects:
        if o.type == "MESH":
            o.hide_render = o not in shown
    # the forearms and hands out of the side views (in memory)
    import bmesh
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    G = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Elbow", "Wrist", "Finger"))}
    fore = [sum(g.weight for g in v.groups if g.group in G) > 0.5 for v in body.data.vertices]
    bmf = bmesh.new()
    bmf.from_mesh(body.data)
    bmesh.ops.delete(bmf, geom=[f for f in bmf.faces if any(fore[v.index] for v in f.verts)], context="FACES")
    bmf.to_mesh(body.data)
    bmf.free()
    tk = tacks[0] if tacks[0][0] > 0 else tacks[1]
    views = [("guides_front", "paint guides, front: seams red, zigzag green, darts blue, zip black, bar tacks magenta, topstitching brown", (0, 1, 0.05), (C0[0], C0[1], zw(101.5)), 0.62),
             ("guides_back", "paint guides, back: centre back seam with the zip (black, 143 mm), darts blue, side-back seams red", (0, -1, 0.05), (C0[0], C0[1], zw(101.5)), 0.62),
             ("guides_left", "paint guides, her left side", (1, 0, 0.03), (C0[0], C0[1], zw(101.5)), 0.62),
             ("guides_right", "paint guides, her right side", (-1, 0, 0.03), (C0[0], C0[1], zw(101.5)), 0.62),
             ("guides_slit", "paint guides at her left slit: bar tack, zigzag round the slit and beside the seam, slit topstitching", (math.sin(math.radians(57)), math.cos(math.radians(57)), 0.05), tuple(tk - np.array([0, 0, 0.045])), 0.16),
             ("guides_cb", "paint guides at the centre back: the zip line under the band, the darts", (0, -1, 0.1), (0.0, -0.07, zw(108.0)), 0.2)]
    for name, label, d, tgt, scale in views:
        d = Vector(d).normalized()
        cam.location = Vector(tgt) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start, cam.data.clip_end = 0.05, 10
        cam.scale = (-1, 1, 1)
        sun.rotation_euler = (d + Vector((0, 0, 1.2))).normalized().to_track_quat("Z", "Y").to_euler()
        sc.render.resolution_x = sc.render.resolution_y = res
        sc.render.filepath = str(OUTD / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        manifest[name] = label
        print("OUT", name, flush=True)
    man_path.write_text(json.dumps(manifest, indent=1))


def raking(OUTD):
    import bpy
    import numpy as np
    if True:
        sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
        import rakelib
        enter = rakelib._Stage.__enter__

        def brighter(self):                      # a brighter world than rakelib's 0.03, so no tile goes black [mine]
            r = enter(self)
            bg = next(n for n in self.world.node_tree.nodes if n.type == "BACKGROUND")
            bg.inputs["Color"].default_value = (WORLD[0],) * 3 + (1,)
            # the view layer's material override did not reach these objects here (the tiles came out in the
            # object's own material): put the glossy grey in their slots too, in memory only
            for o in self.objects:
                for sl_ in o.material_slots:
                    sl_.material = self.mat
            return r
        rakelib._Stage.__enter__ = brighter
        WORLD = [0.08]
        rakelib.render_raking(["TT_Skirt"], OUTD / "raking", views=("front", "back", "left", "right"), lights=("above", "side"))
        rakelib.render_raking(["TT_SkirtBand"], OUTD / "raking", views=("front", "back", "left", "right"), lights=("above", "side"))
        for side, sg in (("L", 1), ("R", -1)):              # the slit heads, square to the cloth there
            th = math.radians(56.9 * sg)
            rakelib.VIEWS[f"slit{side}"] = (math.sin(th), math.cos(th), 0.0)
            import bpy
            from mathutils import Vector
            d = Vector((math.sin(th), math.cos(th), 0))
            hit, tgt, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),
                                                      Vector((C0[0], C0[1], zw(97.9))) + d * 0.6, -d)
            tgt = tuple(tgt)                                 # the slit's top, z 97.7 [pieces.json v9]
            for light in ("above", "side"):
                rakelib.render_tile(["TT_Skirt"], tgt, f"slit{side}", light, OUTD / "raking" / f"TT_Skirt_slithead{side}_{light}.png", size=0.08)
        # pass 4: the inside (the facing), front half seen from behind and back half from the front, as two objects in
        # memory (one-sided culling is not on in the raking stage: each half alone, so the other half cannot hide it)
        sk = bpy.data.objects["TT_Skirt"]
        sd_ = [0] * len(sk.data.polygons)
        sk.data.attributes["TT_Side"].data.foreach_get("value", sd_)
        V_ = [sk.matrix_world @ v.co for v in sk.data.vertices]
        made = []
        import bmesh
        from mathutils import Vector as _V
        for nm_, front in (("TT_SkirtFacingFront", True), ("TT_SkirtFacingBack", False)):
            # pass 5: the facing (all of it: one continuous inner layer) cut cleanly by the plane y = C0's y, the other
            # half thrown away; pass 4 kept whole faces by their centres, a staircase the review read as ragged edges
            F_ = [tuple(p.vertices) for p, s_ in zip(sk.data.polygons, sd_) if s_ == 1]
            used = sorted({i for f in F_ for i in f})
            rm = {i: k for k, i in enumerate(used)}
            me = bpy.data.meshes.new(nm_)
            me.from_pydata([tuple(V_[i]) for i in used], [], [tuple(rm[i] for i in f) for f in F_])
            bmf = bmesh.new()
            bmf.from_mesh(me)
            geom = bmf.verts[:] + bmf.edges[:] + bmf.faces[:]
            bmesh.ops.bisect_plane(bmf, geom=geom, plane_co=_V((0, C0[1], 0)), plane_no=_V((0, 1, 0)),
                                   clear_inner=front, clear_outer=not front)
            bmf.to_mesh(me)
            bmf.free()
            me.shade_smooth()
            ob = bpy.data.objects.new(nm_, me)
            bpy.context.scene.collection.objects.link(ob)
            made.append(ob)
        bpy.context.view_layer.update()
        WORLD[0] = 0.3                   # the inside is concave: the sun's reflection falls away from the camera and the
        rakelib.render_raking(["TT_SkirtFacingFront"], OUTD / "raking", views=("back",), lights=("above", "side"))
        rakelib.render_raking(["TT_SkirtFacingBack"], OUTD / "raking", views=("front",), lights=("above", "side"))
        WORLD[0] = 0.08                  # tiles came out black at 0.08 [mine]
        # the ring loops: square to each side's rings, upper ring, the strap between, lower ring
        for side in ("L", "R"):
            cs, ns = [], []
            for k in (1, 2):
                o = bpy.data.objects[f"TT_SkirtRing_{side}{k}"]
                P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
                c = P.mean(0)
                n = np.linalg.svd(P - c)[2][2]
                if n[0] * (c[0] - C0[0]) + n[1] * (c[1] - C0[1]) < 0:
                    n = -n
                cs.append(c)
                ns.append(n)
            nm = (ns[0] + ns[1]) / np.linalg.norm(ns[0] + ns[1])
            rakelib.VIEWS[f"rings{side}"] = tuple(nm)
            for lab, c in (("upper", cs[0] + np.array((0, 0, 0.012))), ("strap", (cs[0] + cs[1]) / 2), ("lower", cs[1] - np.array((0, 0, 0.012)))):
                for light in ("above", "side"):
                    rakelib.render_tile(["TT_Skirt", "TT_SkirtLoops", f"TT_SkirtRing_{side}1", f"TT_SkirtRing_{side}2"], tuple(c),
                                        f"rings{side}", light, OUTD / "raking" / f"TT_SkirtLoops_{side}_{lab}_{light}.png", size=0.09)
        for ob in made:
            me = ob.data
            bpy.data.objects.remove(ob)
            bpy.data.meshes.remove(me)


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
    order = ["worn_front", "worn_back", "worn_left", "worn_right", "worn_34front", "worn_34back",
             "guides_front", "guides_back", "guides_left", "guides_right", "guides_slit", "guides_cb",
             "alone_front", "alone_back", "alone_left", "alone_above", "alone_below",
             "close_rings_face", "__photo", "__pack", "close_rings_right", "close_ring_upper_edge", "close_ring_lower_edge",
             "close_rings_above", "section_ring", "section_ring_top", "section_strap",
             "close_slit", "close_slit_open", "section_slit_mid", "close_slit_low", "close_slit_head_L", "close_slit_head_R", "close_hem", "section_cf_hem", "section_cb_hem",
             "close_band_side", "close_sideback_top_L", "close_sideback_top_R", "close_band_front", "close_band_above",
             "cut_band_front", "cut_band_side", "cut_band_cb", "cut_band_cb_left", "section_cf_band", "section_side_band", "section_cb_close",
             "close_cb", "close_cb_lap", "close_L_top_end_edge", "close_L_strap_end_edge"]
    tiles = []
    src = ROOT / "projects/tangerine-tide/reference/source/skirt-detail.png"
    pack = ROOT / "projects/tangerine-tide/reference/pack/left.png"
    pk = Image.open(pack).convert("RGB")
    pk = pk.crop((int(pk.width * 0.30), int(pk.height * 0.34), int(pk.width * 0.70), int(pk.height * 0.62)))
    pkp = OUTD / "_pack_left_crop.png"
    pk.save(pkp)
    for k in order:
        if k == "__photo":
            tiles.append(tile(src, "the user's photo (the authority)"))
        elif k == "__pack":
            tiles.append(tile(pkp, "pack left view (painted)"))
        elif (OUTD / f"{k}.png").exists():
            tiles.append(tile(OUTD / f"{k}.png", man.get(k, k)))
    rk = sorted((OUTD / "raking").glob("TT_Skirt_slithead*.png")) + sorted((OUTD / "raking").glob("TT_SkirtBand_*.png")) + \
        sorted(p for p in (OUTD / "raking").glob("TT_Skirt_*.png") if "slithead" not in p.stem) + \
        sorted((OUTD / "raking").glob("TT_SkirtFacing*.png")) + sorted((OUTD / "raking").glob("TT_SkirtLoops_*.png"))
    for p in rk:
        tiles.append(tile(p, "raking " + p.stem.replace("TT_SkirtBand_", "band ").replace("TT_SkirtFacingFront_", "facing (inside) front ")
                          .replace("TT_SkirtFacingBack_", "facing (inside) back ").replace("TT_SkirtLoops_", "loops ")
                          .replace("TT_Skirt_", "skirt ").replace("_", " ")))
    cols = 6
    w, h = tiles[0].size
    rows = math.ceil(len(tiles) / cols)
    im = Image.new("RGB", (cols * w + (cols + 1) * 8, rows * h + (rows + 1) * 8 + 96), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 10), opts.get("title", "Tangerine Tide skirt, clay pass 5, seams painted, 2026-12-12"), fill=(0, 0, 0), font=big)
    d.text((12, 54), "matt clay, one colour per piece (skirt orange, band purple, loops teal, rings blue-grey); sections by layer "
           "(outer orange, facing blue, turned edge yellow); views flipped to the game's handedness (her left on the right of a front view); "
           "rest pose, forearms and hands cut away; the tee (pale yellow) worn in the worn views, band close-ups and cuts; guides: painted lines from the attributes", fill=(60, 60, 60), font=font)
    for k, t in enumerate(tiles):
        im.paste(t, (8 + (k % cols) * (w + 8), 96 + 8 + (k // cols) * (h + 8)))
    im.save(SHEET)
    print("OUT", SHEET, im.size)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    if "outd" in opts:                   # a scratch folder for trial renders
        OUTD = Path(opts["outd"])
    if "bpy" in sys.modules:
        blender_main(opts)
    elif args and args[0] == "sheet":
        sheet(opts)
    else:
        raise SystemExit(__doc__)
