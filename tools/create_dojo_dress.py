"""Dojo Outfit: the dress into the workbench (stage 3a). Reads the dress brought in to Sculta (tools/dojo_bring_in.py,
projects/dojo/md/dress-<tag>.glb: the welded 1.5 mm dress and the collar band) and makes:
- DJ_Dress: the dress, DJ_Region 1 (its faces as Sculta tagged them don't survive the GLB; the whole shell is cloth).
- DJ_CollarBand: the band, one closed tape (its two lengths unioned at the centre-back seam in Sculta), DJ_Region 2.
In collection DJ_Dress, material DJ_Dress.

  tools\\bin\\blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1
      --python tools/create_dojo_dress.py -- [--tag=m1] [--save]
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
TAG = OPT.get("tag", "m1")
COLL, MAT, ATTR = "DJ_Dress", "DJ_Dress", "DJ_Region"
TAGS = dict(dress=1, collar=2)
REPORT = ROOT / "projects/dojo-clothes/review/stage3-dress.json"

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(ROOT / f"projects/dojo/md/dress-{TAG}.glb"))
new = [o for o in bpy.data.objects if o not in before]


def part_of(objs):
    bm = bmesh.new()
    for o in objs:
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    return bm


dress_objs = [o for o in new if o.type == "MESH" and "collar" not in o.name]
band_objs = [o for o in new if o.type == "MESH" and "collar" in o.name]
out = {}
for name, objs, tag in (("DJ_Dress", dress_objs, TAGS["dress"]), ("DJ_CollarBand", band_objs, TAGS["collar"])):
    bm = part_of(objs)
    n0 = len(bm.verts)
    # the dress: its pieces' GLB copies rejoined at 0.02 mm; the band: only the vertices the GLB split for its normals
    # (exact), since its union seam has sliver faces a coarser weld collapses into crossings
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5 if name == "DJ_Dress" else 1e-7)
    inner = []                                      # the band comes in one solid (its seam unioned in Sculta)
    bmesh.ops.delete(bm, geom=list(set(inner)), context="FACES_ONLY")
    bm.verts.ensure_lookup_table()
    edges_open = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    edges_nm = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    part = ml.Part()
    part.add([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], [tag] * len(bm.faces))
    obj, tris = ml.make_object(name, part, COLL, MAT, tag_attr=ATTR)
    obj["dj_stage"] = "3a"
    out[name] = dict(tris=tris, welded=n0 - len(bm.verts), inner_faces_removed=len(set(inner)), open_edges=edges_open,
                     nonmanifold_edges=edges_nm)
    bm.free()
for o in new:
    bpy.data.objects.remove(o, do_unlink=True)
me = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in ("DJ_Dress", "DJ_CollarBand")}
own, between = ml.crossings(me)
out["crossings_self"], out["crossings_between"] = own, {"%s/%s" % k: v for k, v in between.items()}
print("OUT", json.dumps(out))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(source=f"projects/dojo/md/dress-{TAG}.glb", **out), indent=1) + "\n")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
