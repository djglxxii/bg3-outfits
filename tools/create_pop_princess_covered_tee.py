"""Pop Princess covered tee (2026-12-03), stage 3: the Y2K Street Outfit's tee, lifted, with a plain turned hem.

The user: "I'm also interested in creating a second tee that does not expose the breasts. I would simply lift what we have
from Y2K Street Outfit and leave out the lettuce-hem"; then a second body item (this tee + the same skirt and briefs) and
the crop tee's look (Charisma 20 logo, Wonderbringer plum, the same knit and folds).

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\pop-princess.blend --python-exit-code 1
      --python tools/create_pop_princess_covered_tee.py -- [--save]

The shipped tee (Y2K_Tee in reference/game/workbench/y2k.blend, passed in game) is the source, not a regeneration: the
shared cloth library has changed since, and today's generator bridges under the bust up to 11 mm differently [measured].
At the hem the two agree to 0.2 mm, so:
- tools/create_y2k_tee.py runs here twice, --hem=lettuce and --hem=plain: same body (HUM_F), same shell vertex order;
  their difference on the shell is exactly the waves' offsets (within 15 mm of the edge);
- the shipped shell minus those offsets is the shell with a straight hem;
- the plain run's turned hem (the sleeves' roll and an 11 mm facing, 1.1 mm inside) goes on, each column moved with
  its edge vertex.
Region tags as the crop tee's (create_pop_princess_top.py): hem_in 66 (the generator's 67). Weights and UVs come after.
"""
import runpy
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
NAME, COLL, MAT, ATTR = "PP_TeeCovered", "PP_TeeCoveredItem", "PP_TeeCovered", "PP_Region"
Y2K = ROOT / "reference/game/workbench/y2k.blend"
GEN = ROOT / "tools/create_y2k_tee.py"
SCRATCH = ROOT / "temp/y2k/pp-covered-gen.json"

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
# the shipped tee
with bpy.data.libraries.load(str(Y2K), link=False) as (src, dst):
    dst.objects = ["Y2K_Tee"]
shipped_ob = dst.objects[0]
shipped_ob.name = "_y2k_shipped"
SH = np.array([shipped_ob.matrix_world @ v.co for v in shipped_ob.data.vertices])
print(f"OUT shipped Y2K tee: {len(SH)} vertices, {len(shipped_ob.data.polygons)} faces")


def generate(hem):
    sys.argv = [sys.argv[0], "--", f"--hem={hem}", f"--name=_gen_{hem}", "--coll=_gen", f"--report={SCRATCH}"]
    runpy.run_path(str(GEN), run_name="__main__")
    o = bpy.data.objects[f"_gen_{hem}"]
    P = np.array([o.matrix_world @ v.co for v in o.data.vertices])
    tags = np.array([d.value for d in o.data.attributes["Y2K_Region"].data])
    return o, P, [tuple(p.vertices) for p in o.data.polygons], tags


lo, LP, LF, _ = generate("lettuce")
po, PP, PF, PT = generate("plain")
assert len(LP) == len(SH), (len(LP), len(SH))
M = (len(LP) - len(PP)) // 3                       # the lettuce bead has 9 rows, the turned hem 6
NS = len(LP) - 9 * M                               # shell vertices: the same indices in all three
assert NS == len(PP) - 6 * M and NS > 0
assert np.abs(SH[:NS] - LP[:NS]).max() < 0.012 and np.abs(SH[:NS] - LP[:NS])[np.abs(LP[:NS, 2] - 1.25) < 0.02].max() < 0.003
wave = PP[:NS] - LP[:NS]
print(f"OUT waves removed: {int((np.linalg.norm(wave, axis=1) > 1e-6).sum())} shell vertices moved, at most "
      f"{np.linalg.norm(wave, axis=1).max() * 1000:.1f} mm; hem columns {M}")
shell = SH[:NS] + wave
# each turned-hem column follows its edge vertex (the nearest shell vertex to its first row, 0.5 mm away)
hem = PP[NS:].copy()
edge_of = [int(np.argmin(np.linalg.norm(PP[:NS] - PP[NS + c], axis=1))) for c in range(M)]
corr = shell[edge_of] - PP[edge_of]
for r in range(6):
    hem[r * M:(r + 1) * M] += corr
print(f"OUT hem columns moved with their edge: median {np.median(np.linalg.norm(corr, axis=1)) * 1000:.2f} mm, "
      f"max {np.linalg.norm(corr, axis=1).max() * 1000:.2f} mm")
V = np.vstack([shell, hem])
tags = np.where(PT == 67, 66, PT)
for o in (lo, po, shipped_ob):
    bpy.data.objects.remove(o, do_unlink=True)
if "_gen" in bpy.data.collections:
    bpy.data.collections.remove(bpy.data.collections["_gen"])
for m in [m for m in bpy.data.meshes if m.users == 0]:
    bpy.data.meshes.remove(m)

if COLL not in bpy.data.collections:
    c = bpy.data.collections.new(COLL)
    bpy.context.scene.collection.children.link(c)
part = ml.Part()
part.add([Vector(p) for p in V], PF, list(tags))
obj, tris = ml.make_object(NAME, part, COLL, MAT, tag_attr=ATTR)
names = {60: "front", 61: "back", 62: "sleeve", 63: "band", 64: "band_in", 65: "sleeve_in", 66: "hem_in"}
print(f"OUT {NAME}: {len(V)} vertices, {tris} triangles", {names[t]: int((tags == t).sum()) for t in sorted(set(tags))})

# gate: crossings (itself, the skirt), the skin
me = {NAME: ml.world_mesh(obj, triangles=True)}
others = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in ("PP_Skirt",)}
own, between = ml.crossings(dict(me, **others), against=[NAME])
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BT = ml.world_mesh(body, triangles=True)
skin = BVHTree.FromPolygons(BV, BT, all_triangles=True)
tt = BVHTree.FromPolygons(me[NAME][0], me[NAME][1], all_triangles=True)
so = ml.skin_offsets(me[NAME][0], skin) if hasattr(ml, "skin_offsets") else None
print(f"OUT self crossings {own[NAME]}, with the skirt {between}, crossing the body {len(tt.overlap(skin))}")
if so is not None:
    print(f"OUT off the skin mm: min {so.min():.2f} p1 {np.percentile(so, 1):.2f} median {np.median(so):.2f}")
zs = V[:, 2]
print(f"OUT z {zs.min():.3f}-{zs.max():.3f}; hem lowest at the front {V[:NS][np.abs(V[:NS, 0]) < 0.01][:, 2].min():.3f}, "
      f"skirt top {max((bpy.data.objects['PP_Skirt'].matrix_world @ v.co).z for v in bpy.data.objects['PP_Skirt'].data.vertices):.3f}")
for c in obj.users_collection:
    if c.name != COLL:
        c.objects.unlink(obj)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
