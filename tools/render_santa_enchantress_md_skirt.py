"""Santa's Enchantress skirt (FORKED from tools/render_santa_enchantress_md_skirt.py): measure a Marvelous Designer drape on the full-resolution body and render it in clay, alone
and worn (tools/santa_enchantress_md_skirt.py makes the drape). Reads a read-only copy of the workbench; saves nothing.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/render_santa_enchantress_md_skirt.py -- tag=v1 [frame=900] [res=800] [raking=1]
          reference/game/santa-enchantress/md/measure-<tag>.json and render-<tag>/*.png
  python tools/render_santa_enchantress_md_skirt.py sheets tag=v1
          projects/santa-enchantress/pattern/drape-alone.png, drape-worn.png (then strip their metadata)

Stand-off: along a ray from the hips' centre c0 at a height and an angle, the cloth's outer face minus the skin
(the body's first hit from outside), and minus the tape line (body-sections.json, the slice's convex hull).
Renders are flipped to the game's handedness (as the other review renders): her left is on the right of a front view.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
D = ROOT / "reference/game/santa-enchantress/md"
PAT = ROOT / "projects/santa-enchantress/pattern"
SOLE = -0.00676
C0 = (0.0001, -0.0199)
VIEWS_ALONE = [("front", (0, 1, 0.08)), ("back", (0, -1, 0.08)), ("her left", (1, 0, 0.05)), ("her right", (-1, 0, 0.05)),
               ("3/4 front", (0.7, 1, 0.12)), ("3/4 back", (-0.7, -1, 0.12)), ("from above", (0.02, 0.25, 1)),
               ("from below", (0.02, 0.25, -1))]
VIEWS_WORN = [("front", (0, 1, 0.05)), ("back", (0, -1, 0.05)), ("her left", (1, 0, 0.03)), ("her right", (-1, 0, 0.03)),
              ("3/4 front left", (0.75, 1, 0.08)), ("3/4 front right", (-0.75, 1, 0.08)), ("3/4 back left", (0.75, -1, 0.08)),
              ("3/4 back right", (-0.75, -1, 0.08))]


def blender_main(opts):
    import bmesh
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import mdlib

    tag, frame = opts.get("tag", "v1"), opts.get("frame", "900")
    out = D / f"render-{tag}"
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    bpy.data.objects["Armature"].data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    dg = bpy.context.evaluated_depsgraph_get()
    be = body.evaluated_get(dg)
    bm_body = bmesh.new()
    bm_body.from_object(body, dg)
    bm_body.transform(body.matrix_world)
    body_bvh = BVHTree.FromBMesh(bm_body)

    # ------------------------------------------------------------------ the drape: one object per piece, and welded
    V, pieces = mdlib.read_obj(str(D / f"drape-{tag}-{frame}.obj"))
    objs = []
    for name, faces in pieces:
        used = sorted({i for f in faces for i in f})
        idx = {v: j for j, v in enumerate(used)}
        me = bpy.data.meshes.new(f"MD_{name}")
        me.from_pydata([tuple(V[i]) for i in used], [], [[idx[i] for i in f] for f in faces])
        me.update()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(f"MD_{name}", me)
        scene.collection.objects.link(ob)
        objs.append(ob)
    bm = bmesh.new()
    for ob in objs:
        bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    cloth_bvh = BVHTree.FromBMesh(bm)
    W = np.array([v.co[:] for v in bm.verts])
    weld = bpy.data.meshes.new("MD_Skirt")
    bm.to_mesh(weld)
    for p in weld.polygons:
        p.use_smooth = True
    skirt = bpy.data.objects.new("MD_Skirt", weld)
    scene.collection.objects.link(skirt)
    skirt.hide_render = True

    # ------------------------------------------------------------------ measure
    S = json.loads((PAT / "body-sections.json").read_text())
    zS, Rh = np.array(S["z_cm"]), np.array(S["r_mm"])

    def ray_r(bvh, zcm, tdeg):
        d = Vector((math.sin(math.radians(tdeg)), math.cos(math.radians(tdeg)), 0))
        c = Vector((C0[0], C0[1], SOLE + zcm / 100))
        side = Vector((d.y, -d.x, 0))
        for off in (0, .002, -.002, .004, -.004):        # on the midline a ray can slip through the body's centre seam
            hit = bvh.ray_cast(c + d * .6 + side * off, -d, .6)
            if hit[0] is not None:
                return ((hit[0] - side * off) - c).length * 1000
        return None

    def tape(zcm, tdeg):
        return float(np.interp(zcm, zS, Rh[:, int(round(tdeg)) % 360]))

    # under the seat: the height below the fullest seat where the back's skin (30 deg off the cleft) falls in fastest
    zz = np.arange(86.0, 101.0, 0.25)
    rb = np.array([np.nanmean([ray_r(body_bvh, z, t) or np.nan for t in (150, 210)]) for z in zz])   # through the buttocks
    z_under = float(zz[np.nanargmax(np.gradient(rb))])           # radius grows fastest going up = the fold
    heights = {"waist top (band, 110.8)": 110.8, "waist seam (band, 108.2)": 108.2, "below the waist seam (skirt, 107.6)": 107.6,
               "fullest seat (101.0)": 101.0, "widest hip (97.0)": 97.0,
               f"under the seat ({z_under:.1f})": z_under, "hem (86.6)": 86.6}
    angles = {"front": 0, "side L": 90, "back": 180, "side R": 270, "front 20 L": 20, "front 20 R": 340,
              "back 20 L": 160, "back 20 R": 200}
    standoff = {}
    for hn, z in heights.items():
        row = {}
        for an, t in angles.items():
            rc, rs = ray_r(cloth_bvh, z, t), ray_r(body_bvh, z, t)
            row[an] = dict(off_skin=None if rc is None or rs is None else round(rc - rs, 1),
                           off_tape=None if rc is None else round(rc - tape(z, t), 1))
        standoff[hn] = row

    # the hem: open edges low on the skirt
    bnd = [v for v in bm.verts if any(e.is_boundary for e in v.link_edges)]
    P = np.array([v.co[:] for v in bnd])
    low = P[P[:, 2] < SOLE + 0.95]
    ang = (np.degrees(np.arctan2(low[:, 0] - C0[0], low[:, 1] - C0[1])) + 360) % 360
    hem = []
    for a0 in range(0, 360, 5):
        m = (ang >= a0) & (ang < a0 + 5)
        if m.any():
            hem.append((a0 + 2.5, float((low[m][:, 2].min() - SOLE) * 100)))
    hz = np.array([h for _, h in hem])
    hem_out = dict(min_cm=round(hz.min(), 2), at_deg=hem[int(hz.argmin())][0], max_cm=round(hz.max(), 2),
                   at_deg_max=hem[int(hz.argmax())][0], spread_mm=round(10 * (hz.max() - hz.min()), 1),
                   target_cm=86.3, every_5deg=[(a, round(h, 2)) for a, h in hem])

    # slits: each pair of hem corners (centre front and side panel) and how far apart; the side corner's stand-off
    def piece_pts(key):
        ob = next(o for o in objs if key in o.name)
        return np.array([tuple(ob.matrix_world @ v.co) for v in ob.data.vertices])

    def sang(Q):
        return np.degrees(np.arctan2(Q[:, 0] - C0[0], Q[:, 1] - C0[1]))   # signed, + toward +x (_L)
    slits = {}
    cfP = piece_pts("Centre")
    for side, sg in (("L", 1), ("R", -1)):
        sdP = piece_pts(f"Side {side}")
        cl = cfP[cfP[:, 2] < cfP[:, 2].min() + .012]
        sl = sdP[sdP[:, 2] < sdP[:, 2].min() + .012]
        a_c = cl[np.argmax(sang(cl) * sg)]
        a_s = sl[np.argmin(sang(sl) * sg)]
        # the slit's top: the highest point where the two pieces' edges part by more than 1 mm
        gaps = []
        for z in np.arange(0.855, 1.0, 0.002) + SOLE:              # to above the slit's top (z 97.7 since drape v5)
            c_ = cfP[np.abs(cfP[:, 2] - z) < .0025]
            s_ = sdP[np.abs(sdP[:, 2] - z) < .0025]
            if len(c_) and len(s_):
                p, q = c_[np.argmax(sang(c_) * sg)], s_[np.argmin(sang(s_) * sg)]
                gaps.append(((z - SOLE) * 100, float(np.linalg.norm(p - q) * 1000)))
        t_corner = float(abs(sang(a_s[None])[0]))
        rs = ray_r(body_bvh, (a_s[2] - SOLE) * 100, t_corner if sg > 0 else 360 - t_corner)
        rc = math.hypot(a_s[0] - C0[0], a_s[1] - C0[1]) * 1000
        # the side panel's hem 3 cm further back, for the corner's flare
        t_back = t_corner + math.degrees(30 / rc)
        rb_ = ray_r(cloth_bvh, (a_s[2] - SOLE) * 100 + .3, t_back if sg > 0 else 360 - t_back)
        rsb = ray_r(body_bvh, (a_s[2] - SOLE) * 100 + .3, t_back if sg > 0 else 360 - t_back)
        slits[side] = dict(gap_at_hem_mm=round(float(np.linalg.norm(a_c - a_s) * 1000), 1),
                           gap_by_height=[(round(z, 1), round(g, 1)) for z, g in gaps[::3]],
                           side_corner_off_skin_mm=None if rs is None else round(rc - rs, 1),
                           side_hem_3cm_behind_off_skin_mm=None if (rb_ is None or rsb is None) else round(rb_ - rsb, 1))

    # left against right: every vertex mirrored across x = c0x, to the nearest point of the drape
    M = W.copy()
    M[:, 0] = 2 * C0[0] - M[:, 0]
    dm = np.array([(cloth_bvh.find_nearest(Vector(p))[0] - Vector(p)).length * 1000 for p in M])
    lr = dict(p50=round(float(np.median(dm)), 2), p95=round(float(np.percentile(dm, 95)), 2), max=round(float(dm.max()), 2),
              where_max_z_cm=round(float((W[dm.argmax(), 2] - SOLE) * 100), 1), where_max_x_mm=round(float(W[dm.argmax(), 0] * 1000), 1))

    # crossings: the drape with itself (faces sharing no vertex) and with the body
    pairs = cloth_bvh.overlap(cloth_bvh)
    fv = [set(v.index for v in f.verts) for f in bm.faces]
    self_x = sorted({tuple(sorted(p)) for p in pairs if p[0] != p[1] and not (fv[p[0]] & fv[p[1]])})
    body_x = cloth_bvh.overlap(body_bvh)
    # inside the body: welded vertices whose nearest body point's normal faces away from them
    inside = 0
    for p in W:
        loc, nrm, _, _ = body_bvh.find_nearest(Vector(p))
        if loc is not None and (Vector(p) - loc).dot(nrm) < 0:
            inside += 1
    meas = dict(drape=f"drape-{tag}-{frame}.obj", z_under_seat_cm=round(z_under, 2), standoff_mm=standoff, hem=hem_out,
                slits=slits, left_right_mm=lr, self_crossing_face_pairs=len(self_x),
                body_crossing_face_pairs=len(body_x), vertices_inside_body=inside, triangles=len(bm.faces),
                vertices=len(W))
    (D / f"measure-{tag}.json").write_text(json.dumps(meas, indent=1))
    print("MEASURE", json.dumps({k: v for k, v in meas.items() if k not in ("standoff_mm",)})[:3000], flush=True)

    # ------------------------------------------------------------------ render: matt clay, Workbench
    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        m.roughness = 1.0
        return m
    CLAY, BAND, SKIN = mat("Clay", (.78, .74, .68)), mat("ClayBand", (.62, .58, .53)), mat("Skin", (.62, .50, .44))
    for ob in objs:
        ob.data.materials.append(BAND if "Waistband" in ob.name else CLAY)
    body.data.materials.clear()
    body.data.materials.append(SKIN)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity, sh.show_shadows, sh.show_specular_highlight = True, True, False
    sh.cavity_type = "BOTH"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("W")
    scene.world.color = (.93, .93, .93)
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    res = int(opts.get("res", 800))
    scene.render.resolution_x = scene.render.resolution_y = res
    cam = bpy.data.objects.new("MD_Cam", bpy.data.cameras.new("MD_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.clip_start, cam.data.clip_end = .05, 10

    def shoot(views, shown, target, scale, prefix):
        for o in scene.objects:
            if o.type == "MESH":
                o.hide_render = o not in shown
        for name, d in views:
            d = Vector(d).normalized()
            cam.location = Vector(target) + d * 3
            up = "Y" if abs(d.z) < .9 else "Y"
            cam.rotation_euler = (-d).to_track_quat("-Z", up).to_euler()
            cam.data.ortho_scale = scale
            cam.scale = (-1, 1, 1)
            scene.render.filepath = str(out / f"{prefix}_{name.replace(' ', '_').replace('/', '-')}.png")
            bpy.ops.render.render(write_still=True)
    centre = (C0[0], C0[1], SOLE + 1.015)
    if opts.get("only") != "raking":
        shoot(VIEWS_ALONE, set(objs), centre, .62, "alone")
        shoot(VIEWS_WORN, set(objs) | {body}, (C0[0], C0[1], SOLE + 1.00), .78, "worn")
    if opts.get("raking", "1") == "1":
        import rakelib
        enter = rakelib._Stage.__enter__

        def brighter(self):                      # a brighter world than rakelib's 0.03, so no tile goes black (v5) [mine]
            r = enter(self)
            bg = next(n for n in self.world.node_tree.nodes if n.type == "BACKGROUND")
            bg.inputs["Color"].default_value = (0.08, 0.08, 0.08, 1)
            return r
        rakelib._Stage.__enter__ = brighter
        skirt.hide_render = False
        for ob in objs:
            ob.hide_render = True
        rakelib.render_raking([skirt], out / "raking", views=("front", "back", "left", "right"), lights=("above", "side"))
    print("OUT rendered", out, flush=True)


# ===================================================================================================== sheets (PIL)
def sheets(opts):
    from PIL import Image, ImageDraw, ImageFont
    tag = opts.get("tag", "v1")
    R = D / f"render-{tag}"
    try:
        font, big = ImageFont.truetype("arial.ttf", 22), ImageFont.truetype("arialbd.ttf", 30)
    except OSError:
        font = big = ImageFont.load_default()
    T = 520

    def tile(path, label, size=T):
        im = Image.open(path).convert("RGB")
        im.thumbnail((size, size))
        c = Image.new("RGB", (size, size + 34), (243, 243, 243))
        c.paste(im, ((size - im.width) // 2, 34 + (size - im.height) // 2))
        ImageDraw.Draw(c).text((10, 5), label, fill=(30, 30, 30), font=font)
        return c

    def grid(tiles, cols, title, sub):
        w, h = tiles[0].size
        rows = math.ceil(len(tiles) / cols)
        im = Image.new("RGB", (cols * w + (cols + 1) * 10, rows * h + (rows + 1) * 10 + 90), (255, 255, 255))
        d = ImageDraw.Draw(im)
        d.text((12, 10), title, fill=(0, 0, 0), font=big)
        d.text((12, 52), sub, fill=(60, 60, 60), font=font)
        for k, t in enumerate(tiles):
            im.paste(t, (10 + (k % cols) * (w + 10), 90 + 10 + (k // cols) * (h + 10)))
        return im
    alone = [tile(R / f"alone_{n.replace(' ', '_').replace('/', '-')}.png", n) for n, _ in VIEWS_ALONE]
    grid(alone, 4, f"Santa's Enchantress skirt, Marvelous Designer drape {tag} (slit cut as a V, no centre-back flare): alone, off the body",
         "outer layer only, matt clay (band darker); views flipped to the game's handedness: her left on the right of the "
         "front view").save(PAT / "drape-alone.png")
    src = R / "_source_skirt_crop.png"
    Image.open(ROOT / "projects/santa-enchantress/reference/source/santas-enchantress.png").convert("RGB").crop((280, 540, 700, 800)).save(src)
    pack = Image.open(ROOT / "projects/santa-enchantress/reference/pack/front.png").convert("RGB").crop((640, 960, 1400, 1440))
    pk = R / "_pack_front_crop.png"
    pack.save(pk)
    worn = [tile(R / f"worn_{n.replace(' ', '_').replace('/', '-')}.png", n) for n, _ in VIEWS_WORN]
    tiles = [worn[0], tile(src, "the user's photo (authority)"), tile(pk, "pack front view")] + worn[1:]
    rk = sorted((R / "raking").glob("*.png"))
    pick = [R / "raking" / f"MD_Skirt_{v}_{rc}_side.png" for v in ("front", "back", "left", "right") for rc in ("r0c0", "r1c0")]
    pick = [p for p in pick if p.exists()]
    tiles += [tile(p, "raking " + p.stem.replace("MD_Skirt_", "").replace("_", " ")) for p in pick]
    grid(tiles, 4, f"Santa's Enchantress skirt, Marvelous Designer drape {tag}: worn (rest pose)",
         "matt clay on the HUM_F body; row 1: front beside the source photo and the pack's front; last rows: raking light "
         "(glossy, 17 deg) close-ups").save(PAT / "drape-worn.png")
    print("OUT", PAT / "drape-alone.png", PAT / "drape-worn.png")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    if "bpy" in sys.modules:
        blender_main(opts)
    elif args and args[0] == "sheets":
        sheets(opts)
    else:
        raise SystemExit(__doc__)
