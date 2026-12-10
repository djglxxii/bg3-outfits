"""Raking-light glossy close-ups: renders made to show surface faults (dents, dimples, puckers, ridges) that even-lit
clay at whole-garment scale hides. Found 2026-12-10: a 5.5 mm dimple on the Harlequin BT2 waistcoat was seen only in
game, as a moving highlight on glossy cloth, and neither the reviewer nor the review renders showed it.

Each tile is an orthographic view of about 28 cm of surface [mine: at 1024 px, 0.27 mm a pixel, so a 5 mm dimple is
20 px across], on a glossy mid-grey material (roughness 0.3 [mine], no textures, via the view layer's material
override), lit by ONE sun 17 degrees [mine, the brief's 15-20] off the surface plane: from above, then from the side.
The mesh's own normals are used as they are (the game's, as exported). A dim world (0.03) keeps the shadow side from
going black. EEVEE (Next), 1024 px: 48 tiles (front, back, both sides, two lights) of HQM_Waistcoat in 7.2 s, the first one 1.5 s
for the shader compile [measured 2026-12-10].

Tiles cover each piece's front, back and both sides (the four horizontal directions), 2 cm overlapping, skipping tiles
with no surface facing the camera. File names: <piece>_<view>_r<row>c<col>_<light>.png, row 0 at the top, column 0 on
the camera's left. Nothing is saved to the .blend: the scene's settings are put back afterwards.

    import rakelib
    rakelib.render_raking(["HQM_Waistcoat"], "projects/<item>/review/raking")
    rakelib.render_tile(["HQM_Waistcoat"], (0.092, 0.134, 1.143), "front", "above", "dimple.png")
"""
import math
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

TILE = 0.28            # m of surface per tile [mine]
STEP = 0.26            # m between tile centres: 2 cm overlap
PIXELS = 1024
ELEVATION = 17.0       # degrees between the light and the surface plane [mine]
ROUGHNESS = 0.3        # [mine]
VIEWS = {"front": (0, 1, 0), "back": (0, -1, 0), "left": (-1, 0, 0), "right": (1, 0, 0)}   # toward the camera; +Y is her front
LIGHTS = ("above", "side")


def _engine():
    items = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    return next((e for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE") if e in items), "CYCLES")


class _Stage:
    """A camera, a sun, a dim world, a glossy override and only `objects` rendering; undone on exit."""

    def __init__(self, objects):
        self.objects = [bpy.data.objects[o] if isinstance(o, str) else o for o in objects]

    def __enter__(self):
        sc = self.scene = bpy.context.scene
        vl = self.vl = bpy.context.view_layer
        r = sc.render
        self.keep = dict(camera=sc.camera, world=sc.world, engine=r.engine, res=(r.resolution_x, r.resolution_y, r.resolution_percentage),
                         fmt=r.image_settings.file_format, view=(sc.view_settings.view_transform, sc.view_settings.look),
                         override=vl.material_override, transparent=r.film_transparent,
                         hide={o.name: o.hide_render for o in bpy.data.objects}, path=r.filepath)
        for o in bpy.data.objects:
            o.hide_render = o not in self.objects
        mat = bpy.data.materials.new("rake_glossy")
        mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1)
        bsdf.inputs["Roughness"].default_value = ROUGHNESS
        self.mat = mat
        vl.material_override = mat
        world = bpy.data.worlds.new("rake_world")
        world.use_nodes = True
        bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Color"].default_value = (0.03, 0.03, 0.03, 1)
        bg.inputs["Strength"].default_value = 1.0
        self.world = world
        sc.world = world
        r.engine = _engine()
        if r.engine == "CYCLES":
            sc.cycles.samples = 24
            sc.cycles.use_denoising = False
        r.resolution_x = r.resolution_y = PIXELS
        r.resolution_percentage = 100
        r.film_transparent = False
        r.image_settings.file_format = "PNG"
        sc.view_settings.view_transform, sc.view_settings.look = "Standard", "None"
        cam = bpy.data.cameras.new("rake_cam")
        cam.type, cam.clip_start, cam.clip_end = "ORTHO", 0.01, 20.0
        self.cam = bpy.data.objects.new("rake_cam", cam)
        sun = bpy.data.lights.new("rake_sun", "SUN")
        sun.energy, sun.angle = 4.0, math.radians(1.0)
        self.sun = bpy.data.objects.new("rake_sun", sun)
        for o in (self.cam, self.sun):
            sc.collection.objects.link(o)
        sc.camera = self.cam
        return self

    def __exit__(self, *exc):
        sc, r, k = self.scene, self.scene.render, self.keep
        cam_data, sun_data = self.cam.data, self.sun.data
        for o in (self.cam, self.sun):
            bpy.data.objects.remove(o)
        bpy.data.cameras.remove(cam_data)
        bpy.data.lights.remove(sun_data)
        sc.camera, sc.world, r.engine = k["camera"], k["world"], k["engine"]
        r.resolution_x, r.resolution_y, r.resolution_percentage = k["res"]
        r.image_settings.file_format, r.film_transparent, r.filepath = k["fmt"], k["transparent"], k["path"]
        sc.view_settings.view_transform, sc.view_settings.look = k["view"]
        self.vl.material_override = k["override"]
        for o in bpy.data.objects:
            if o.name in k["hide"]:
                o.hide_render = k["hide"][o.name]
        bpy.data.materials.remove(self.mat)
        bpy.data.worlds.remove(self.world)

    def shoot(self, centre, view, light, size, path):
        n = Vector(VIEWS[view])
        self.cam.location = Vector(centre) + n * 3.0
        self.cam.rotation_euler = (-n).to_track_quat("-Z", "Y").to_euler()
        self.cam.data.ortho_scale = size
        bpy.context.view_layer.update()
        up = Vector((0, 0, 1))
        right = self.cam.matrix_world.col[0].xyz.normalized()
        t = up if light == "above" else right
        s = n * math.sin(math.radians(ELEVATION)) + t * math.cos(math.radians(ELEVATION))   # toward the light
        self.sun.rotation_euler = s.to_track_quat("Z", "Y").to_euler()
        self.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)


def _world_points(obj):
    me = obj.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    M = np.array(obj.matrix_world)
    nm = np.empty(len(me.vertices) * 3)
    me.vertex_normals.foreach_get("vector", nm)
    return co @ M[:3, :3].T + M[:3, 3], nm.reshape(-1, 3) @ M[:3, :3].T


def render_tile(objects, centre, view, light, path, size=TILE):
    """One close-up of `size` m of surface round `centre` (world), seen from `view` ("front", "back", "left", "right"),
    lit from `light` ("above" or "side")."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with _Stage(objects) as st:
        st.shoot(centre, view, light, size, path)


def render_raking(objects, outdir, views=tuple(VIEWS), lights=LIGHTS, tile=TILE, step=STEP, verbose=True):
    """Close-ups covering every listed piece's surface from each view, under each light; returns the list of files."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    made = []
    t0 = time.time()
    objs = [bpy.data.objects[o] if isinstance(o, str) else o for o in objects]
    for obj in objs:
        P, N = _world_points(obj)
        for view in views:
            n = np.array(VIEWS[view], float)
            right = np.cross((0, 0, 1), n)    # the camera's right when it looks along -n, up being +Z
            facing = N @ n > 0.2
            if not facing.any():
                continue
            Pf = P[facing]
            h, z = Pf @ right, Pf[:, 2]
            cols = max(1, math.ceil((np.ptp(h) - tile) / step) + 1) if np.ptp(h) > tile else 1
            rows = max(1, math.ceil((np.ptp(z) - tile) / step) + 1) if np.ptp(z) > tile else 1
            h0, z1 = (h.min() + h.max()) / 2 - step * (cols - 1) / 2, (z.min() + z.max()) / 2 + step * (rows - 1) / 2
            with _Stage([obj]) as st:
                for r_ in range(rows):
                    for c_ in range(cols):
                        hc, zc = h0 + c_ * step, z1 - r_ * step
                        inside = (abs(h - hc) <= tile / 2) & (abs(z - zc) <= tile / 2)
                        if inside.sum() < 20:
                            continue
                        # depth: the middle of the surface seen in this tile
                        d = float((Pf[inside] @ n).mean())
                        centre = right * hc + np.array((0, 0, zc)) + n * d
                        for light in lights:
                            f = outdir / f"{obj.name}_{view}_r{r_}c{c_}_{light}.png"
                            st.shoot(tuple(centre), view, light, tile, f)
                            made.append(f)
    if verbose:
        print(f"RAKING {len(made)} renders in {time.time() - t0:.1f} s ({_engine()}, {PIXELS} px) -> {outdir}")
    return made
