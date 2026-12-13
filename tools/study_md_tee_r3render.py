"""STUDY round 3 (2026-12-12, not production): clay renders of one MD tee drape, OUTER LAYER ONLY (no thickness), on the
true body in the rest pose with the outfit's skirt appended READ-ONLY from the workbench (never saved), in the six views
of projects/tangerine-tide-clothes/review/tee-comparison.png plus close-ups. With a neckband piece ("Band") in the drape it
is shown in blue in the guides view (it is the band that would be painted); without one, the painted band is drawn 20 mm
inside the neck edge (3D distance to the edge, close to the surface distance at 20 mm).

  tools\\bin\\blender.cmd --background reference/game/tangerine-tide/md/workbench-snapshot.blend --python-exit-code 1
      --python tools/study_md_tee_r3render.py -- tag=T0 [out=<folder>] [which=full|underarm] [res=800]
"""
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
STUDY = ROOT / "reference/game/tangerine-tide/md/tee-study" / os.environ.get("TEE_STUDY_ROUND", "round3")
WB = ROOT / "reference/game/workbench/tangerine-tide.blend"
SOLE, YC = -0.00676, -0.010
SKIRT = ("TT_Skirt", "TT_SkirtBand", "TT_SkirtLoops", "TT_SkirtRing_L1", "TT_SkirtRing_L2", "TT_SkirtRing_R1", "TT_SkirtRing_R2")
STRIPES = (133.3, 130.1, 126.8, 123.5)
STRIPE_W, BAND_TOP, NECK_W = 0.8, 120.0, 0.020
SIX = [("worn front", "worn", (0, 1, 0.04)), ("worn three-quarter front", "worn", (0.75, 1, 0.08)),
       ("worn her left", "worn", (1, 0, 0.03)), ("worn back", "worn", (0, -1, 0.04)),
       ("alone front", "alone", (0, 1, 0.06)), ("worn front, painted guides", "guides", (0, 1, 0.04))]
CLOSE = [("side under the arm, her left (front 3-4)", (0.8, 0.6, 0.05), (0.12, 0.0, 1.335), 0.24),
         ("side under the arm, her right (front 3-4)", (-0.8, 0.6, 0.05), (-0.12, 0.0, 1.335), 0.24),
         ("V-neck", (0, 1, 0.1), (0, 0.06, 1.455), 0.22),
         ("underarm (her left, from below front)", (0.55, 0.75, -0.45), (0.13, 0.0, 1.40), 0.22),
         ("back neck", (0, -1, 0.35), (0, -0.07, 1.545), 0.22)]


def slug(s):
    return "".join(c if c.isalnum() else "_" for c in s).strip("_")


def main(opts):
    import bmesh
    import bpy
    from mathutils import Vector
    import mdlib
    tag = opts["tag"]
    out = Path(opts.get("out", STUDY / tag / "r3render"))
    out.mkdir(parents=True, exist_ok=True)
    which = opts.get("which", "full")
    scene = bpy.context.scene
    bpy.data.objects["Armature"].data.pose_position = "REST"
    for o in list(scene.objects):
        if o.type == "MESH" and o.name != "HUM_F_NKD_Body_A_Mesh":
            o.hide_render = True
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    # the skirt, appended read-only (the workbench may be being saved by another agent: retry)
    for k in range(10):
        try:
            with bpy.data.libraries.load(str(WB), link=False) as (src, dst):
                dst.objects = [n for n in src.objects if n in SKIRT]
            break
        except Exception as ex:                                   # noqa: BLE001
            print("RETRY workbench read", k, ex, flush=True)
            time.sleep(20)
    skirt = [o for o in dst.objects if o is not None]
    for o in skirt:
        scene.collection.objects.link(o)
        o.parent = None if o.parent and o.parent.name not in bpy.data.objects else o.parent
    print("SKIRT", [o.name for o in skirt], flush=True)
    # the drape (outer layer), hold strips left out
    V, pieces = mdlib.read_obj(str(STUDY / tag / f"drape-{tag}-{opts.get('frame', '1200')}.obj"))
    F, band_f = [], []
    for name, faces in pieces:
        if name.startswith("Hold"):
            continue
        for f in faces:
            (band_f if name == "Band" else F).append(f)
    has_band = bool(band_f)

    def make(name, faces, mat_):
        used = sorted({i for f in faces for i in f})
        idx = {v: j for j, v in enumerate(used)}
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(V[i]) for i in used], [], [[idx[i] for i in f] for f in faces])
        me.update()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(name, me)
        scene.collection.objects.link(ob)
        # outward: away from the torso's axis
        s_ = sum(1 if Vector((p.center.x, p.center.y - YC, 0)).dot(p.normal) > 0 else -1 for p in me.polygons)
        if s_ < 0:
            for p in me.polygons:
                p.flip()
            me.update()
        ob.data.materials.append(mat_)
        return ob

    def mat(name, rgb):
        m_ = bpy.data.materials.new(name)
        m_.diffuse_color = (*rgb, 1)
        m_.roughness = 1.0
        return m_
    CLAY, SKIN, SKIRTC, BLUE = mat("Clay", (.80, .77, .72)), mat("Skin", (.60, .49, .43)), mat("SkirtClay", (.55, .58, .64)), \
        mat("Guide", (.12, .25, .78))
    tee = make("R3_Tee", F, CLAY)
    band = make("R3_Band", band_f, CLAY) if has_band else None
    body.data.materials.clear()
    body.data.materials.append(SKIN)
    for o in skirt:
        o.data.materials.clear()
        o.data.materials.append(SKIRTC)
    # the guides copy: subdivided (about 2 mm), faces blue by height (stripes, hem band) and by distance to the neck edge
    g = tee.copy()
    g.data = tee.data.copy()
    g.name = "R3_TeeGuides"
    scene.collection.objects.link(g)
    bm = bmesh.new()
    bm.from_mesh(g.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    bm.verts.ensure_lookup_table()
    g.data.materials.append(BLUE)
    if not has_band:
        P = np.array([v.co[:] for v in bm.verts])
        bnd = np.array([v.co[:] for v in bm.verts if v.is_boundary and (v.co.z - SOLE) * 100 > 141.0 and abs(v.co.x) < 0.10])
    for f in bm.faces:
        c = f.calc_center_median()
        zc = (c.z - SOLE) * 100
        blue = zc <= BAND_TOP or any(abs(zc - s) <= STRIPE_W / 2 for s in STRIPES)
        if not has_band and not blue and zc > 140.0 and len(bnd):
            blue = np.linalg.norm(bnd - np.array(c[:]), axis=1).min() <= NECK_W
        f.material_index = 1 if blue else 0
    bm.to_mesh(g.data)
    bm.free()
    g.data.update()
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity, sh.show_shadows, sh.show_specular_highlight = True, True, False
    sh.cavity_type = "BOTH"
    sh.show_backface_culling = False
    if scene.world is None:
        scene.world = bpy.data.worlds.new("W")
    scene.world.color = (.93, .93, .93)
    scene.view_settings.view_transform = "Standard"
    res = int(opts.get("res", 800))
    scene.render.resolution_x = scene.render.resolution_y = res
    cam = bpy.data.objects.new("R3_Cam", bpy.data.cameras.new("R3_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.clip_start, cam.data.clip_end = .05, 10
    gar = [tee] + ([band] if band else [])
    sets = {"worn": set(gar) | {body} | set(skirt), "alone": set(gar),
            "guides": {g, body} | set(skirt) | ({band} if band else set())}

    def shoot(name, shown, d_, target, scale):
        for o in scene.objects:
            if o.type == "MESH":
                o.hide_render = o not in shown
        if band:
            band.data.materials[0] = BLUE if g in shown else CLAY
        d_ = Vector(d_).normalized()
        cam.location = Vector(target) + d_ * 3
        cam.rotation_euler = (-d_).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.scale = (-1, 1, 1)                                    # the game's handedness: her left on the right of a front view
        scene.render.filepath = str(out / f"{slug(name)}.png")
        bpy.ops.render.render(write_still=True)
    if which == "full":
        for name, kind, d_ in SIX:
            tgt, sc = ((0, YC, SOLE + 1.36), .62) if kind == "alone" else ((0, YC, SOLE + 1.33), .80)
            shoot(name, sets[kind], d_, tgt, sc)
        for name, d_, tgt, size in CLOSE:
            shoot("close " + name, sets["worn"], d_, (tgt[0], tgt[1], SOLE + tgt[2]), size)
    else:
        name, d_, tgt, size = CLOSE[0]
        shoot("close " + name, sets["worn"], d_, (tgt[0], tgt[1], SOLE + tgt[2]), size)
    print("RENDERED", out, flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(dict(a.split("=", 1) for a in args if "=" in a))
