"""Tangerine Tide boots: raking-light glossy close-ups (rakelib's method) with the side light from BOTH sides at once, so
no half of a round shaft falls into shadow (pass 1's one-sided tiles left their far half dark). Reads the workbench,
saves nothing; rakelib itself is not changed: its stage gets a second sun here, mirrored about the view, for the light
named "sides".

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-boots.blend --python-exit-code 1
      --python tools/render_tangerine_tide_boots_raking.py -- [objects=TT_BootShaft,TT_BootFoot] [out=<folder>]
      [tile=<m>] [step=<m>] [left=1] [halves=TT_BootLining] [down=1] [down_objects=<names>]
Then: python outfit.py strip-metadata <folder>.

Options (v2 clay 3; without them it runs as before):
  tile, step   rakelib's tile size and spacing in metres (defaults 0.28 and 0.26), for closer tiles;
  left=1       render copies of the pieces holding only her left boot (x > 0), so a tile is not shared with the right;
  halves=...   these pieces (left boot only) cut into back, front, outer and inner halves about the boot's middle, each
               seen from the opposite side, so their INSIDE faces are tiled (a lining);
  down=1       one lit view straight down into her left boot's shaft (down_shaft_lit.png): down_objects, default
               TT_BootUpper,TT_BootLining.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import rakelib  # noqa: E402

args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
objects = args.get("objects", "TT_BootShaft,TT_BootFoot").split(",")
out = Path(args.get("out", "projects/tangerine-tide-boots/review/boots-clay/raking"))
out = out if out.is_absolute() else ROOT / out

_shoot = rakelib._Stage.shoot


def shoot(self, centre, view, light, size, path):
    """'sides': one sun from the camera's right and one from its left, each 17 degrees off the surface, half strength."""
    if light != "sides":
        return _shoot(self, centre, view, light, size, path)
    n = Vector(rakelib.VIEWS[view])
    self.cam.location = Vector(centre) + n * 3.0
    self.cam.rotation_euler = (-n).to_track_quat("-Z", "Y").to_euler()
    self.cam.data.ortho_scale = size
    bpy.context.view_layer.update()
    right = self.cam.matrix_world.col[0].xyz.normalized()
    e = math.radians(rakelib.ELEVATION)
    if not hasattr(self, "sun2"):
        d2 = bpy.data.lights.new("rake_sun2", "SUN")
        d2.angle = self.sun.data.angle
        self.sun2 = bpy.data.objects.new("rake_sun2", d2)
        self.scene.collection.objects.link(self.sun2)
    energy = self.sun.data.energy
    self.sun.data.energy = self.sun2.data.energy = energy * 0.6
    for sun, t in ((self.sun, right), (self.sun2, -right)):
        s = n * math.sin(e) + t * math.cos(e)
        sun.rotation_euler = s.to_track_quat("Z", "Y").to_euler()
    self.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    self.sun.data.energy = energy


_exit = rakelib._Stage.__exit__


def exit_(self, *exc):
    if hasattr(self, "sun2"):
        data = self.sun2.data
        bpy.data.objects.remove(self.sun2)
        bpy.data.lights.remove(data)
        del self.sun2
    return _exit(self, *exc)


rakelib._Stage.shoot = shoot
rakelib._Stage.__exit__ = exit_

tile = float(args.get("tile", rakelib.TILE))
step = float(args.get("step", rakelib.STEP))
temp = []


def part_copy(name, keep, suffix):
    """A temporary copy of object `name` holding only the faces whose world centre passes keep(x, y, z)."""
    import bmesh
    src = bpy.data.objects[name]
    me = src.data.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    M = src.matrix_world
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(M @ f.calc_center_median())], context="FACES")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name + suffix, me)
    ob.matrix_world = M.copy()
    bpy.context.scene.collection.objects.link(ob)
    temp.append(ob)
    return ob


if args.get("left") == "1":
    objects = [part_copy(o, lambda c: c.x > 0, "_left").name for o in objects]
if objects and objects != [""]:
    rakelib.render_raking(objects, out, tuple(rakelib.VIEWS), ("above", "sides"), tile=tile, step=step)

for name in filter(None, args.get("halves", "").split(",")):
    whole = part_copy(name, lambda c: c.x > 0, "_tmp")
    vs = [whole.matrix_world @ v.co for v in whole.data.vertices]
    cx, cy = sum(v.x for v in vs) / len(vs), sum(v.y for v in vs) / len(vs)
    for half, keep, view in (("backhalf", lambda c: c.y < cy, "front"), ("fronthalf", lambda c: c.y > cy, "back"),
                             ("outerhalf", lambda c: c.x > cx, "left"), ("innerhalf", lambda c: c.x < cx, "right")):
        ob = part_copy(name, lambda c, k=keep: c.x > 0 and k(c), "_" + half)
        rakelib.render_raking([ob.name], out, (view,), ("above", "sides"), tile=tile, step=step)

if args.get("down") == "1":
    pieces = [part_copy(o, lambda c: c.x > 0, "_down") for o in args.get("down_objects", "TT_BootUpper,TT_BootLining").split(",")]
    vs = [ob.matrix_world @ v.co for ob in pieces for v in ob.data.vertices]
    top = max(v.z for v in vs)
    ring = [v for v in vs if v.z > top - 0.01]
    centre = sum(ring, Vector()) / len(ring)
    centre.z = top - 0.09
    n = Vector((0.0, -0.25, 1.0)).normalized()                       # toward the camera: above and a little behind
    with rakelib._Stage(pieces) as st:
        st.cam.location = centre + n * 3.0
        st.cam.rotation_euler = (-n).to_track_quat("-Z", "Y").to_euler()
        st.cam.data.ortho_scale = 0.15
        st.sun.rotation_euler = Vector((0.06, 0.1, 1.0)).normalized().to_track_quat("Z", "Y").to_euler()   # nearly straight down
        st.sun.data.energy = 4.0
        bg = next(nd for nd in st.world.node_tree.nodes if nd.type == "BACKGROUND")
        bg.inputs["Strength"].default_value = 6.0                       # a dim fill, so the walls' shading reads
        st.scene.render.filepath = str(out / "down_shaft_lit.png")
        bpy.ops.render.render(write_still=True)
    print("RAKING down view ->", out / "down_shaft_lit.png")

for ob in temp:
    me = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
