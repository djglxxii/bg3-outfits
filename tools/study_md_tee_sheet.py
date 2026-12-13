"""STUDY (2026-12-12, not production): pictures for the MD tee study.

  tools\\bin\\blender.cmd --background --python-exit-code 1 --python tools/study_md_tee_sheet.py -- mdblock
      clay renders of MD's own set-in tee block draped on Mia (front, both sides under the arm at front 3/4, alone)
      -> reference/game/tangerine-tide/md/tee-study/mdblock/render/
  python tools/study_md_tee_sheet.py sheet tags=E1,E2,... [labels=...]
      projects/tangerine-tide/pattern/md-tee-study.png: per drape, the tee alone from the front and the side under each
      arm (front 3/4), from render-<tag>/ (tools/render_tangerine_tide_md_tee.py's views), labelled with its key numbers
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "reference/game/tangerine-tide/md/tee-study"
MDBLOCK = STUDY / "mdblock"
import os
STUDY = STUDY / os.environ.get("TEE_STUDY_ROUND", "")   # [round 2] TEE_STUDY_ROUND=round2


def mdblock_render():
    import bpy
    import numpy as np
    from mathutils import Vector
    sys.path.insert(0, str(ROOT / "tools"))
    from study_md_tee_mdblock import read
    D = STUDY / "mdblock"
    out = D / "render"
    out.mkdir(exist_ok=True)
    M = json.loads((D / "mdblock-measure.json").read_text())
    fs = M["front_sign"]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    scene = bpy.context.scene

    def add(name, V, faces, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in V], [], faces)
        me.update()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(name, me)
        scene.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        return m
    clay, skin = mat("Clay", (.80, .77, .72)), mat("Skin", (.60, .49, .43))
    A, GA = read(D / "mia-avatar.obj", by_material=True)
    A[:, 1] *= fs
    A /= 1000.0
    body_f = [f for (g, m), F in GA.items() if g == "body" for f in F]
    if fs < 0:
        body_f = [f[::-1] for f in body_f]
    floor = float(A[sorted({i for (g, m), F in GA.items() if g.startswith("shoes") for f in F for i in f}), 2].min())
    av = add("Mia", A, body_f, skin)
    V, G = read(D / "drape-mdblock-1200.obj")
    V[:, 1] *= fs
    V /= 1000.0
    cloth = []
    for g, F in G.items():
        cloth.append(add("MD_" + g, V, [f[::-1] if fs < 0 else f for f in F], clay))
    for ob in cloth:                                   # drop the unused vertices of the shared list
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(ob.data)
        bm.free()
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity, sh.show_shadows = True, True
    sh.cavity_type = "BOTH"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("W")
    scene.world.color = (.93, .93, .93)
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = scene.render.resolution_y = 800
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.clip_start, cam.data.clip_end = .05, 10
    zb = floor + M["bust"]["z_mm"] / 1000
    hw = 0.15
    rows = np.array(M["rows_every_5mm"])
    r_ = rows[np.argmin(np.abs(rows[:, 0] - M["bust"]["z_mm"]))]
    hw = float(r_[2]) / 1000
    views = [("alone_front", (0, 1, 0.06), (0, 0, zb - 0.06), 0.62, False),
             ("worn_front", (0, 1, 0.04), (0, 0, zb - 0.09), 0.80, True),
             ("sidealone_her_left", (0.8, 0.6, 0.05), (0.8 * hw, 0, zb - 0.045), 0.24, False),
             ("sidealone_her_right", (-0.8, 0.6, 0.05), (-0.8 * hw, 0, zb - 0.045), 0.24, False)]
    for name, d_, tgt, size, worn in views:
        av.hide_render = not worn
        d_ = Vector(d_).normalized()
        cam.location = Vector(tgt) + d_ * 3
        cam.rotation_euler = (-d_).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = size
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    print("OUT", out)


def sheet(opts):
    from PIL import Image, ImageDraw, ImageFont
    tags = opts["tags"].split(",")
    labels = opts.get("labels", "").split("|") if opts.get("labels") else tags
    table = {r["tag"]: r for r in json.loads((STUDY / "table.json").read_text())}
    same = json.loads((STUDY / "fold-same-metric.json").read_text())
    try:
        font, small, big = ImageFont.truetype("arial.ttf", 20), ImageFont.truetype("arial.ttf", 16), ImageFont.truetype("arialbd.ttf", 30)
    except OSError:
        font = small = big = ImageFont.load_default()
    T = 360
    cols = [("front", "alone_front.png"), ("under her left arm (front 3/4)", "sidealone_side_under_the_arm__her_left__front_3_4.png"),
            ("under her right arm (front 3/4)", "sidealone_side_under_the_arm__her_right__front_3_4.png"),
            ("V-neck close-up", "close_V_neck.png")]
    mdb = {"front": "alone_front.png", "under her left arm (front 3/4)": "sidealone_her_left.png",
           "under her right arm (front 3/4)": "sidealone_her_right.png", "V-neck close-up": None}
    lab_w = 430
    W = lab_w + len(cols) * (T + 8) + 10
    H = 100 + len(tags) * (T + 10)
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 10), opts.get("title", "Marvelous Designer tee study: one change per drape (Tangerine Tide knit tee, HUM_F rest pose)"), fill=(0, 0, 0), font=big)
    d.text((12, 52), "clay, alone (no body); views flipped to the game's handedness (her left on the right of the front view); "
                     "numbers measured on each drape at frame 1200 (folds: cloth minus a local quadratic, 25 mm)", fill=(60, 60, 60), font=small)
    for c, (title, _) in enumerate(cols):
        d.text((lab_w + c * (T + 8) + 6, 76), title, fill=(30, 30, 30), font=small)
    for r, (tag, lab) in enumerate(zip(tags, labels)):
        y = 100 + r * (T + 10)
        d.rectangle([4, y, W - 4, y + T], outline=(220, 220, 220))
        d.text((12, y + 8), lab, fill=(0, 0, 0), font=font)
        if tag in table:
            t = table[tag]
            lines = [f"under the arm L/R max: {t['underarm_L_max/p95'].split('/')[0]} / {t['underarm_R_max/p95'].split('/')[0]} mm",
                     f"   p95: {t['underarm_L_max/p95'].split('/')[1]} / {t['underarm_R_max/p95'].split('/')[1]} mm",
                     f"bust dip 137 / 139.6: {t['bust_dip_137/139.6']} mm",
                     f"V edge bow L/R: {t['V_bow_L/R']} mm",
                     f"V point / band point: {t['V_point/band_cm']} cm",
                     f"hem mean / spread: {t['hem_mean/spread']}",
                     f"L-R p95 / max: {t['LR_p95/max']} mm",
                     f"noise front/back rms: {t['noise_front/back_rms']} mm",
                     f"crossings self/true/avatar: {t['crossings_self/true/avatar']}",
                     f"triangles: {t['triangles']}"]
            if "bust_stretch_across_F/B" in t:                   # [round 2]
                lines.append(f"bust stretch across F/B: {t['bust_stretch_across_F/B']} %  (area {t['bust_stretch_area_F/B']})")
            if tag in same:
                f_ = same[tag]["folds"]
                lines.append(f"REF band, max/p95 L: {f_['her_left'][0]}/{f_['her_left'][1]}  R: {f_['her_right'][0]}/{f_['her_right'][1]}")
            for k, s in enumerate(lines):
                d.text((12, y + 40 + 22 * k), s, fill=(50, 50, 50), font=small)
        elif tag == "mdblock":
            M = json.loads((MDBLOCK / "mdblock-measure.json").read_text())
            f = M["drape_folds_under_arm"]
            g_ = (same.get("mdblock") or json.loads((MDBLOCK.parent / "fold-same-metric.json").read_text())["mdblock"])["folds"]
            lines = ["MD's own block on MD's avatar Mia,", "her own pose (arm 53.8 deg below horiz.;",
                     "ours 33.7), pd 10 mm, MD's fabric, +4 % ease",
                     "cap 121 mm (0.29 x armhole), sleeve 300 mm",
                     f"REF band, max/p95 L: {g_['her_left'][0]}/{g_['her_left'][1]}  R: {g_['her_right'][0]}/{g_['her_right'][1]}",
                     "(REF band: 130 mm below the garment's", "underarm point, 55-125 deg round)", "not flipped: her left on the left"]
            for k, s in enumerate(lines):
                d.text((12, y + 40 + 22 * k), s, fill=(50, 50, 50), font=small)
        for c, (title, fn) in enumerate(cols):
            if tag == "mdblock":
                fn = mdb[title]
                p = MDBLOCK / "render" / fn if fn else None
            else:
                p = STUDY / tag / f"render-{tag}" / fn
            if p is None or not p.exists():
                continue
            t_ = Image.open(p).convert("RGB")
            t_.thumbnail((T, T))
            im.paste(t_, (lab_w + c * (T + 8), y))
    dst = ROOT / "projects/tangerine-tide/pattern" / opts.get("dst", "md-tee-study.png")
    im.save(dst)
    print("OUT", dst)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cmd = args[0] if args else ""
    opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
    if cmd == "mdblock":
        mdblock_render()
    elif cmd == "sheet":
        sheet(opts)
    else:
        raise SystemExit(__doc__)
