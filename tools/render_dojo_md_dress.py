"""Dojo Outfit, the dress: render a Marvelous Designer drape in clay, alone and worn, and count its crossings
(after tools/render_santa_enchantress_md_skirt.py). Reads the workbench; saves nothing.

  tools\\bin\\blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1
      --python tools/render_dojo_md_dress.py -- tag=a [frame=600] [res=800]
          projects/dojo/md/render-<tag>/*.png, measure-<tag>.json
  python tools/render_dojo_md_dress.py sheets tag=a
          projects/dojo/pattern/drape-<tag>-alone.png, drape-<tag>-worn.png (then strip their metadata)

The obi stand-in (frozen, it holds the dress at the waist in MD) is drawn dark and see-through in the worn views and
left out of the views alone. Renders are flipped to the game's handedness: her left on the right of a front view.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
D = ROOT / "projects/dojo/md"
PAT = ROOT / "projects/dojo/pattern"
VIEWS_ALONE = [("front", (0, 1, 0.08)), ("back", (0, -1, 0.08)), ("her left", (1, 0, 0.05)), ("her right", (-1, 0, 0.05)),
               ("3/4 front", (0.7, 1, 0.12)), ("3/4 back", (-0.7, -1, 0.12)), ("from above", (0.02, 0.25, 1)),
               ("pieces, front", (0, 1, 0.08))]
VIEWS_WORN = [("front", (0, 1, 0.05)), ("back", (0, -1, 0.05)), ("her left", (1, 0, 0.03)), ("her right", (-1, 0, 0.03)),
              ("3/4 front left", (0.75, 1, 0.08)), ("3/4 front right", (-0.75, 1, 0.08)),
              ("3/4 back left", (0.75, -1, 0.08)), ("close: neck and bust", (0.25, 1, 0.15)),
              ("close: the crossing", (-0.15, 1, 0.05)), ("close: her right shoulder", (-0.8, 0.6, 0.5)),
              ("close: back neck", (0, -1, 0.3)), ("close: her left shoulder", (0.8, 0.6, 0.5)),
              ("close: her left armpit", (1, 0.45, 0.1)), ("close: her right armpit", (-1, 0.45, 0.1))]
PIECE_RGB = {"Front R": (.85, .45, .40), "Front L": (.90, .70, .35), "Back L": (.45, .60, .85), "Back R": (.55, .80, .65),
             "Collar": (.95, .95, .92), "Front panel": (.75, .55, .80), "Back panel": (.50, .75, .80)}


def blender_main(opts):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import mdlib

    tag, frame = opts.get("tag", "a"), opts.get("frame", "600")
    out = D / f"render-{tag}{opts.get('suffix', '')}"
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    dg = bpy.context.evaluated_depsgraph_get()
    bm_body = bmesh.new()
    bm_body.from_object(body, dg)
    bm_body.transform(body.matrix_world)
    body_bvh = BVHTree.FromBMesh(bm_body)
    for o in list(scene.objects):
        if o.type == "MESH" and o is not body:
            o.hide_render = True

    V, pieces = mdlib.read_obj(str(D / f"drape-{tag}-{frame}.obj"))
    objs, obi = [], None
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
        if "Obi" in name:
            obi = ob
        else:
            objs.append(ob)
    if opts.get("thick"):                                 # the dress brought in (tools/dojo_bring_in.py): a GLB of
        for ob in objs:                                   # the thick dress and the band's lengths, replacing the drape
            bpy.data.objects.remove(ob)
        objs = []
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(ROOT / opts["thick"]))
        for ob in set(bpy.data.objects) - before:
            if ob.type == "MESH":
                ob.name = "MD_Collar band " + ob.name if "collar" in ob.name else "MD_Dress"
                ob.data.materials.clear()
                objs.append(ob)
            else:
                ob.hide_render = True
    if opts.get("band"):                                  # the collar band made apart (tools/dojo_collar_band.py), a GLB
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(ROOT / opts["band"]))
        for ob in set(bpy.data.objects) - before:
            if ob.type == "MESH":
                ob.name = "MD_Collar band"
                ob.data.materials.clear()
                objs.append(ob)
            else:
                ob.hide_render = True
        band = next(o for o in objs if o.name.startswith("MD_Collar band"))
        bb = bmesh.new()
        bb.from_mesh(band.data)
        bb.transform(band.matrix_world)
        bmesh.ops.triangulate(bb, faces=bb.faces[:])
        band_bvh = BVHTree.FromBMesh(bb)
        dress = bmesh.new()
        for ob in objs:
            if ob is not band:
                dress.from_mesh(ob.data)
        dress_bvh = BVHTree.FromBMesh(dress)
        gaps = []
        for v in bb.verts:
            loc, nrm, _, d = dress_bvh.find_nearest(v.co)
            gaps.append(d * 1000)
        import numpy as _np
        g = _np.array(gaps)
        print("BAND", dict(crossing_dress=len(band_bvh.overlap(dress_bvh)), crossing_body=len(band_bvh.overlap(body_bvh)),
                           to_dress_mm_min=round(float(g.min()), 2), p5=round(float(_np.percentile(g, 5)), 2),
                           under_1p5mm=int((g < 1.5).sum()), of=len(g)), flush=True)
    print("PIECES", [o.name for o in objs], "obi", obi.name if obi else None, flush=True)

    bm = bmesh.new()
    for ob in objs:
        bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table()
    cloth_bvh = BVHTree.FromBMesh(bm)
    W = np.array([v.co[:] for v in bm.verts])
    fv = [set(v.index for v in f.verts) for f in bm.faces]
    self_x = {tuple(sorted(p)) for p in cloth_bvh.overlap(cloth_bvh) if p[0] != p[1] and not (fv[p[0]] & fv[p[1]])}
    inside = 0
    for p in W:
        loc, nrm, _, _ = body_bvh.find_nearest(Vector(p))
        if loc is not None and (Vector(p) - loc).dot(nrm) < 0:
            inside += 1
    low = {o.name: round(min((o.matrix_world @ v.co).z for v in o.data.vertices) * 100, 1) for o in objs}
    meas = dict(drape=f"drape-{tag}-{frame}.obj", band=opts.get("band"), self_crossing_face_pairs=len(self_x),
                vertices_inside_body=inside, vertices=len(W), triangles=len(bm.faces), lowest_cm=low)
    (D / f"measure-{tag}{opts.get('suffix', '')}.json").write_text(json.dumps(meas, indent=1))
    print("MEASURE", json.dumps(meas), flush=True)

    def mat(name, rgb, alpha=1.0):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, alpha)
        m.roughness = 1.0
        return m
    CLAY, SKIN = mat("Clay", (.78, .74, .68)), mat("Skin", (.62, .50, .44))
    if opts.get("band") or opts.get("thick"):             # the outfit's colours, so the band reads against the dress
        CLAY = mat("ClayRed", (.62, .16, .14))
        WHITE = mat("Band", (.93, .92, .88))
    PM = {k: mat(f"P_{k}", c) for k, c in PIECE_RGB.items()}
    for ob in objs:
        ob.data.materials.append(CLAY)
    if obi:
        obi.data.materials.append(mat("Obi", (.15, .15, .17)))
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
            colour = name.startswith("pieces")
            for ob in objs:
                key = next((k for k in PIECE_RGB if k in ob.name), None)
                ob.data.materials[0] = PM[key] if (colour and key) else (
                    WHITE if ((opts.get("band") or opts.get("thick")) and ob.name.startswith("MD_Collar band")) else CLAY)
            d = Vector(d).normalized()
            close = name.startswith("close")
            t = Vector(target) + (Vector((0, 0, .32)) if close else Vector())
            if name == "close: the crossing":
                t = Vector((0, 0, 1.38))
            elif "shoulder" in name:
                t = Vector((.075 if "left" in name else -.075, 0, 1.53))
            elif name == "close: back neck":
                t = Vector((0, -.08, 1.49))
            elif "armpit" in name:
                t = Vector((.13 if "left" in name else -.13, 0, 1.36))
            cam.location = t + d * 3
            cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            cam.data.ortho_scale = scale * ((.45 if name == "close: neck and bust" else .2) if close else 1)
            cam.scale = (-1, 1, 1)
            scene.render.filepath = str(out / f"{prefix}_{name.replace(' ', '_').replace('/', '-').replace(':', '').replace(',', '')}.png")
            bpy.ops.render.render(write_still=True)
    shoot(VIEWS_ALONE, set(objs), (0, 0, 1.11), 1.05, "alone")
    shoot(VIEWS_WORN, set(objs) | {body} | ({obi} if obi else set()), (0, 0, 1.08), 1.2, "worn")
    print("OUT rendered", out, flush=True)


def sheets(opts):
    from PIL import Image, ImageDraw, ImageFont
    tag = opts.get("tag", "a") + opts.get("suffix", "")
    R = D / f"render-{tag}"
    meas = json.loads((D / f"measure-{tag}.json").read_text())
    try:
        font, big = ImageFont.truetype("arial.ttf", 22), ImageFont.truetype("arialbd.ttf", 30)
    except OSError:
        font = big = ImageFont.load_default()
    T = 520

    def fn(n):
        return n.replace(' ', '_').replace('/', '-').replace(':', '').replace(',', '')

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
    sub = (f"matt clay; {meas['self_crossing_face_pairs']} self-crossing face pairs, {meas['vertices_inside_body']} of "
           f"{meas['vertices']} points inside the body; views flipped to the game's handedness (her left on the right)")
    grid([tile(R / f"alone_{fn(n)}.png", n) for n, _ in VIEWS_ALONE], 4,
         f"Dojo dress, Marvelous Designer drape {tag}: alone, off the body", sub).save(PAT / f"drape-{tag}-alone.png")
    grid([tile(R / f"worn_{fn(n)}.png", n) for n, _ in VIEWS_WORN], 4,
         f"Dojo dress, Marvelous Designer drape {tag}: worn (rest pose); dark band = the obi stand-in that holds it", sub
         ).save(PAT / f"drape-{tag}-worn.png")
    print("OUT", PAT / f"drape-{tag}-alone.png", PAT / f"drape-{tag}-worn.png")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    if "bpy" in sys.modules:
        blender_main(opts)
    elif args and args[0] == "sheets":
        sheets(opts)
    else:
        raise SystemExit(__doc__)
