"""Harlequin Body Type 2, build 1.0.0.30: the jabot's top wing at the stock, seen from the user's side view.

The user's in-game picture (2026-12-10) is an elf in the elf idle, seen from his right in profile, the camera about level
with the collarbone. A thin light sliver showed where the jabot's top wing meets the stock and the waistcoat's neck edge.
1.0.0.28 measured the neck's cover from the front, 45 degrees either side and 30 degrees above and below only. This
script reproduces the side views, at rest and in posed frames of the game's loops, and says what is seen there.

  tools\\bin\\blender.cmd --background <blend> --python-exit-code 1 --python tools/render_harlequin_m_fix30.py --
      out=<folder> [poses=rest,ELF_M:idle-0.00,HUM_M:idle-0.00] [views=<name:az:el,...>] [render=1] [classify=1]
      [head=ELF_M_NKD_Head_A] [res=900] [json=<file>]
      poses=all [frames=8]: rest and every loop's frames (classification only, with render=0)

Never saves the workbench.

- Workbench renders (orthographic, culling off: the suit's shader is two-sided) with the game's normals
  (skinlib.GameNormals), flipped to the game's handedness. The body is drawn without the regions the top masks in game
  (Torso, Shoulders, arms, decolletage) and with a male head bound to the rig, so the neck moves with the pose. Skin is
  bright green so any see-through shows. Two colourings: clay, and one colour per piece.
- Classification (classify=1): rays along the view over a window round the jabot's top wing, every 0.25 mm. The first
  surface each ray meets is coloured by what it is: each piece's outside, its inside (the face turned away from the
  viewer: a shirt's or the stock's inner face, the waistcoat's lining), skin below the stock's top (what the stock and the
  jabot are there to cover) and skin above it (the neck, which shows anyway): each skin pixel by where the ray from it to
  the viewer leaves the stock's outer radius (in the posed neck's frame, the stock's 47 columns' top, base and radius):
  under the base = through the slot between the stock and the shirt (green, the fault), over the top = the neck above
  the collar (skin colour), between = past the band's edge (yellow-green). The green pixels are counted per view, their
  area and their widest run across the sliver in mm, and where they are on the body.
View az: 0 = front, -90 = his right, +90 = his left; el: degrees above level.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIECES = ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"]
COLOURS = {"HQM_Shirt": (.35, .3, .7), "HQM_Collar": (.2, .75, .8), "HQM_Waistcoat": (.95, .75, .15),
           "HQM_Buttons": (.6, .45, .25), "HQM_Cravat": (.95, .95, .95)}
# the classification colours: outside, inside of each piece; skin under / over the stock's top line
CLS = {"bg": (30, 30, 30), "HQM_Shirt": (90, 76, 180), "HQM_Shirt_in": (255, 60, 60),
       "HQM_Collar": (50, 190, 205), "HQM_Collar_in": (255, 140, 0), "HQM_Waistcoat": (240, 190, 40),
       "HQM_Waistcoat_in": (255, 0, 200), "HQM_Buttons": (150, 115, 60), "HQM_Buttons_in": (150, 115, 60),
       "HQM_Cravat": (235, 235, 235), "HQM_Cravat_in": (160, 160, 160),
       "skin_low": (0, 255, 0), "skin_band": (190, 230, 60), "skin_high": (230, 170, 150)}
MASK = (50, 30, 65, 80, 110, 130)
CY = -0.006                                  # the neck's centre (y) at the collar [measured: fit_harlequin_m_vanilla_cravat.CY]
# the user's view and its neighbours, and the old views for comparison [mine]
VIEWS = ("his-right-90:-90:0,his-right-90-up10:-90:10,his-right-85:-85:5,his-right-95:-95:5,his-right-80:-80:5,"
         "his-right-100:-100:5,his-right-70:-70:5,his-left-90:90:0,his-left-70:70:5,front:0:10,his-right-45:-45:10,"
         "his-left-45:45:10")


def main(opts):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    sys.path.insert(0, str(ROOT / "tools"))
    import anim_poses
    import meshlib as ml
    import skinlib as sl

    out = Path(opts["out"])
    if not out.is_absolute():
        out = ROOT / out
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    rig = bpy.data.objects["Armature"]
    body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
    pieces = [bpy.data.objects[n] for n in PIECES]
    code = ml.body_region_codes(body, MASK[0])
    hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in MASK)}
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
    bm.to_mesh(body.data)
    bm.free()

    head = opts.get("head", "ELF_M_NKD_Head_A")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / f"reference/game/workbench/build-harlequin-m-cravat/heads/{head}.gltf"))
    heads = []
    for o in [o for o in bpy.data.objects if o not in before]:
        if o.type == "MESH" and o.name == f"{head}_Mesh":
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
            for m in list(o.modifiers):
                o.modifiers.remove(m)
            o.modifiers.new("Armature", "ARMATURE").object = rig       # the head's groups are the rig's bones
            heads.append(o)
        else:
            o.hide_render = True
            if o.type == "MESH":
                o.hide_set(True)
    bpy.context.view_layer.update()
    for o in scene.objects:
        if o.type == "MESH" and o not in pieces + [body] + heads:
            o.hide_render = True
    visible = pieces + [body] + heads
    _C = np.array([tuple(v.co) for v in bpy.data.objects["HQM_Collar"].data.vertices])
    _A = np.degrees(np.arctan2(_C[:, 0], _C[:, 1] - CY))
    _o = np.argsort(_A)
    COLS = [np.sort(c) for c in np.split(_o, np.where(np.diff(_A[_o]) > 0.4)[0] + 1)]
    assert len(COLS) == 47

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        return m
    CLAY, SKIN = mat("F_Clay", (.82, .80, .76)), mat("F_Skin", (.1, .85, .2))
    PC = {n: mat("F_" + n, c) for n, c in COLOURS.items()}

    def paint(o, m):
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.data.update()

    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = False
    sh.show_backface_culling = False
    res = int(opts.get("res", 900))
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("F_Cam", bpy.data.cameras.new("F_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    shading = sl.GameNormals(rig)

    def pose(spec):
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.matrix_basis = Matrix.Identity(4)
        rig.data.pose_position = "POSE"
        if spec != "rest":
            lab, t = spec.rsplit("-", 1)
            rg, tag = lab.split(":", 1)
            files = {(r, tg): p for _l, tg, r, p in anim_poses.loop_files("HUM_M")}
            skel = anim_poses.Skeleton("HUM_M")
            anim_poses.apply(rig, anim_poses.world_deltas(skel, anim_poses.Animation(files[(rg, tag)]), float(t)))
        bpy.context.view_layer.update()

    def view_dir(az, el):
        a, e = math.radians(az), math.radians(el)
        return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))

    def posed_tris(o):
        dg = bpy.context.evaluated_depsgraph_get()
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        V = [o.matrix_world @ v.co for v in me.vertices]
        T = [tuple(t.vertices) for t in me.loop_triangles]
        ev.to_mesh_clear()
        return V, T

    views = [(n, float(a), float(e)) for n, a, e in (s.split(":") for s in opts.get("views", VIEWS).split(","))]
    poses = opts.get("poses", "rest,ELF_M:idle-0.00,HUM_M:idle-0.00").split(",")
    if poses == ["all"]:                         # rest and `frames` even times through every loop that wears HUM_M
        nf = int(opts.get("frames", 8))
        poses = ["rest"] + [f"{rg}:{tg}-{anim_poses.Animation(pa).length * k / nf:.2f}"
                            for _l, tg, rg, pa in anim_poses.loop_files("HUM_M") for k in range(nf)]
    report = {"head": head, "views": {n: [a, e] for n, a, e in views}, "poses": {}}
    win = float(opts.get("win", 0.09))           # classification window (m) [mine]
    pitch = float(opts.get("pitch", 0.00025))
    for spec in poses:
        pose(spec)
        tag = spec.replace(":", "-")
        # the jabot's top wing on his right, posed: the window's centre
        cV, _ = posed_tris(bpy.data.objects["HQM_Cravat"])
        cP = np.array([tuple(v) for v in cV])
        topz = cP[:, 2].max()
        wing = cP[(cP[:, 2] > topz - 0.015) & (cP[:, 0] < 0)]
        corner = wing[np.argmin(wing[:, 0])]
        centre = Vector((float(corner[0]) + 0.01, float(corner[1]) - 0.005, float(corner[2]) - 0.005))
        neck = rig.matrix_world @ rig.pose.bones["Neck_M"].head
        rest_neck = rig.matrix_world @ rig.data.bones["Neck_M"].head_local
        shift = neck - rest_neck
        prep = {"wing_corner": [round(float(c), 4) for c in corner], "neck_shift_mm": [round(c * 1000, 1) for c in shift]}
        # per piece trees; the stock's top, base and outer radius by column, in the posed neck's frame
        meshes = {o.name: posed_tris(o) for o in visible}
        colV = np.array([tuple(v) for v in meshes["HQM_Collar"][0]])
        pbn = rig.pose.bones["Neck_M"]
        Dn = rig.matrix_world @ pbn.matrix @ pbn.bone.matrix_local.inverted() @ rig.matrix_world.inverted()
        c0, upn = np.array(Dn @ Vector((0, CY, 1.60))), np.array((Dn.to_3x3() @ Vector((0, 0, 1))).normalized())
        ch = (colV - c0) @ upn
        crad = np.linalg.norm((colV - c0) - np.outer(ch, upn), axis=1)
        caz = np.degrees(np.arctan2(colV[:, 0] - c0[0], colV[:, 1] - c0[1]))
        tops_ = np.array([ch[c].max() for c in COLS])
        bases_ = np.array([ch[c].min() for c in COLS])
        rads_ = np.array([crad[c].max() for c in COLS])
        caz_ = np.array([float(np.median(caz[c])) for c in COLS])
        o_ = np.argsort(caz_)
        ext = np.concatenate([caz_[o_] - 360, caz_[o_], caz_[o_] + 360])

        def line(a, vals):
            return np.interp(a, ext, np.tile(vals[o_], 3))
        steps = np.arange(0, 0.15, 0.0005)

        def exit_class(p, d):
            """Where the ray from a skin point to the viewer leaves the stock's outer radius: over its top, under its
            base (through the slot between the stock and the shirt), or between (past the band's edge)."""
            q = np.array(p) + np.outer(steps, np.array(d)) - c0
            qh = q @ upn
            qr = np.linalg.norm(q - np.outer(qh, upn), axis=1)
            qa = np.degrees(np.arctan2(q[:, 0], q[:, 1]))
            k = np.where(qr > line(qa, rads_) + 0.0005)[0]
            k = k[0] if len(k) else len(steps) - 1
            if qh[k] >= line(qa[k], tops_) - 0.001:
                return "skin_high"
            if qh[k] <= line(qa[k], bases_) + 0.001:
                return "skin_low"
            return "skin_band"
        cx, cy_ = float(c0[0]), float(c0[1])
        trees = {n: BVHTree.FromPolygons(V, T, all_triangles=True) for n, (V, T) in meshes.items()}
        rep_pose = {"prep": prep, "views": {}}
        for vname, az, el in views:
            d = view_dir(az, el)
            right = Vector((0, 0, 1)).cross(d).normalized()
            up = d.cross(right).normalized()
            if opts.get("classify", "1") == "1":
                n = int(round(win / pitch))
                img = np.zeros((n, n, 3), np.uint8)
                lab = np.empty((n, n), object)
                hits3 = {}
                for r in range(n):
                    for c in range(n):
                        # pixel (r, c): r down, c to the picture's right, flipped as the renders are (game handedness)
                        p = centre + right * (-(c - n / 2) * pitch) + up * ((n / 2 - r) * pitch) + d * 1.0
                        best = None
                        for nm, t in trees.items():
                            h = t.ray_cast(p, -d, 2.0)
                            if h[0] is not None and (best is None or h[3] < best[3]):
                                best = (nm, h[0], h[1], h[3])
                        if best is None:
                            k = "bg"
                        else:
                            nm, loc, nrm, _ = best
                            if nm in PIECES:
                                # each piece's inside: a face turned away from the viewer. The suit's pieces are closed
                                # two-layer shells, so an outer face seen from inside the shell is "in"
                                k = nm if nrm.dot(d) > 0 else nm + "_in"
                            else:
                                k = exit_class(loc, d)
                            hits3[(r, c)] = (best[0], tuple(best[1]))
                        lab[r, c] = k
                        img[r, c] = CLS[k]
                low = np.array([[lab[r, c] == "skin_low" for c in range(n)] for r in range(n)])
                ins = {k: int(sum(1 for r in range(n) for c in range(n) if lab[r, c] == k))
                       for k in CLS if k.endswith("_in")}
                # the widest run across the sliver: twice the largest distance from a skin-low pixel to the nearest other
                ys, xs = np.nonzero(low)
                width = 0.0
                if len(ys):
                    oy, ox = np.nonzero(~low)
                    other = np.stack([oy, ox], 1)
                    for k in range(0, len(ys), max(1, len(ys) // 400)):
                        dd = np.sqrt(((other - (ys[k], xs[k])) ** 2).sum(1)).min()
                        width = max(width, float(dd))
                    width = 2 * width * pitch * 1000
                # each separate patch (4-connected): its size, widest run and where it is on the body
                blobs, seen_ = [], set()
                for y0, x0 in zip(ys, xs):
                    if (y0, x0) in seen_:
                        continue
                    stack, cells = [(y0, x0)], []
                    seen_.add((y0, x0))
                    while stack:
                        y1, x1 = stack.pop()
                        cells.append((y1, x1))
                        for y2, x2 in ((y1 + 1, x1), (y1 - 1, x1), (y1, x1 + 1), (y1, x1 - 1)):
                            if 0 <= y2 < n and 0 <= x2 < n and low[y2, x2] and (y2, x2) not in seen_:
                                seen_.add((y2, x2))
                                stack.append((y2, x2))
                    cc = np.array(cells)
                    oy, ox = np.nonzero(~low)
                    other = np.stack([oy, ox], 1)
                    wd = max(float(np.sqrt(((other - q) ** 2).sum(1)).min()) for q in cc[::max(1, len(cc) // 200)])
                    P3 = np.array([hits3[tuple(q)][1] for q in cc])
                    blobs.append(dict(px=len(cc), mm2=round(len(cc) * (pitch * 1000) ** 2, 2),
                                      widest_mm=round(2 * wd * pitch * 1000, 2),
                                      pixel_rc=[int(cc[:, 0].mean()), int(cc[:, 1].mean())],
                                      centre=[round(float(c), 4) for c in P3.mean(0)],
                                      az=round(math.degrees(math.atan2(P3[:, 0].mean() - cx, P3[:, 1].mean() - cy_)), 1)))
                blobs.sort(key=lambda b: -b["px"])
                pts = np.array([hits3[(r, c)][1] for r, c in zip(ys, xs)]) if len(ys) else np.zeros((0, 3))
                rep_pose["views"][vname] = dict(
                    skin_below_stock_px=int(low.sum()), skin_below_stock_mm2=round(float(low.sum()) * (pitch * 1000) ** 2, 2),
                    widest_mm=round(width, 2),
                    where=dict(x=[round(float(pts[:, 0].min()), 4), round(float(pts[:, 0].max()), 4)],
                               y=[round(float(pts[:, 1].min()), 4), round(float(pts[:, 1].max()), 4)],
                               z=[round(float(pts[:, 2].min()), 4), round(float(pts[:, 2].max()), 4)],
                               on={nm: int(sum(1 for r, c in zip(ys, xs) if hits3[(r, c)][0] == nm)) for nm in {hits3[(r, c)][0] for r, c in zip(ys, xs)}})
                    if len(pts) else None, inside_px=ins, patches=blobs[:6])
                big = np.repeat(np.repeat(img, 2, 0), 2, 1)
                bi = bpy.data.images.new("F_cls", big.shape[1], big.shape[0], alpha=False)
                px = np.concatenate([big[::-1].astype(np.float32) / 255, np.ones(big.shape[:2] + (1,), np.float32)], 2)
                bi.pixels.foreach_set(px.ravel())
                bi.filepath_raw = str(out / f"classify-{vname}-{tag}.png")
                bi.file_format = "PNG"
                bi.save()
                bpy.data.images.remove(bi)
                print("OUT", spec, vname, rep_pose["views"][vname]["skin_below_stock_px"], rep_pose["views"][vname]["widest_mm"])
            if opts.get("render", "1") == "1":
                for o in scene.objects:
                    o.hide_render = o not in visible and o is not cam
                cam.location = centre + d * 3
                cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
                cam.data.ortho_scale = float(opts.get("scale", .16))
                cam.data.clip_start, cam.data.clip_end = .1, 10
                cam.scale = (-1, 1, 1)
                with shading.shown(visible) as made:
                    for by_piece in (False, True):
                        for c_ in made:
                            nm = c_.name[:-5]
                            paint(c_, SKIN if nm not in PIECES else (PC[nm] if by_piece else CLAY))
                        scene.render.filepath = str(out / f"neck-{vname}-{tag}{'-pieces' if by_piece else ''}.png")
                        bpy.ops.render.render(write_still=True)
        report["poses"][spec] = rep_pose
    if "json" in opts:
        Path(opts["json"]).parent.mkdir(parents=True, exist_ok=True)
        Path(opts["json"]).write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("DONE", out)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(dict(a.split("=", 1) for a in args if "=" in a))
