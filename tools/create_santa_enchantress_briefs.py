"""Santa's Enchantress briefs for HUM_F (part of the camp clothes item, projects/santa-enchantress-clothes). Stage 3.

Route (pieces.json briefs): cut from Larian's human underwear, HUM_F_CLT_Humans_Underwear_A (reference/game/vanilla/
underwear), its lower half, by our Pop Princess briefs (tools/create_pop_princess_briefs.py): the bra's pieces go,
Larian's geometry and weights stay. Plain red under the skirt, seen through the slit; the clothes item hides the
character's own briefs (Underwear_Panties), so the two pairs never overlap. Nothing is trimmed off the briefs unless
they reach the skirt's top (TRIM). The private repo may hold Larian-derived meshes (the user, 2026-12-14).

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_briefs.py -- [--save]
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
STRIP_TOP = float(OPT["strip-top"]) if "strip-top" in OPT else None
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-briefs.json"
ELF = ROOT / "reference/game/vanilla/underwear/HUM_F_CLT_Humans_Underwear_A.gltf"
TRIM = 1.02                          # nothing above this: at 1.09 the briefs' sides crossed the skirt, which hugs the hips (814 pairs); at 1.02 they are 1.9 mm inside its lining at the least [mine]
COLL, MAT, NAME = "SE_ClothesItem", "SE_Clothes", "SE_Briefs"

rig = bpy.data.objects["Armature"]
for old in [o for o in bpy.data.objects if o.name == NAME or o.name.startswith(NAME + ".")]:
    bpy.data.objects.remove(old, do_unlink=True)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(ELF))
new = [o for o in bpy.data.objects if o not in before]
uw = next(o for o in new if o.type == "MESH" and o.name.startswith("HUM_F_CLT_Humans_Underwear_A_Mesh") and "LOD" not in o.name)
mw = uw.matrix_world.copy()
uw.data.transform(mw)
uw.parent = None
uw.matrix_world = Matrix.Identity(4)
for o in new:
    if o is not uw:
        bpy.data.objects.remove(o, do_unlink=True)
n0 = len(uw.data.vertices)
bm = bmesh.new()
bm.from_mesh(uw.data)
seen, parts = set(), []
for f0 in bm.faces:                                  # its connected pieces: the bra's go, the briefs' stay
    if f0.index in seen:
        continue
    stack, part = [f0], []
    seen.add(f0.index)
    while stack:
        f = stack.pop()
        part.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in seen:
                    seen.add(g.index)
                    stack.append(g)
    parts.append(part)
lows = [min(v.co.z for f in part for v in f.verts) for part in parts]
bmesh.ops.delete(bm, geom=[f for part, z0 in zip(parts, lows) if z0 > 1.15 for f in part], context="FACES")
def back_strip(f):
    return STRIP_TOP is not None and all(v.co.y < -0.02 and abs(v.co.x) < 0.03 and v.co.z <= STRIP_TOP for v in f.verts)


bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v.co.z > TRIM for v in f.verts) and not back_strip(f)],
                 context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(uw.data)
bm.free()
for a_ in list(uw.data.color_attributes):
    uw.data.color_attributes.remove(a_)
keep = uw.data.uv_layers.active
for layer in [lay for lay in uw.data.uv_layers if lay != keep]:
    uw.data.uv_layers.remove(layer)
keep.name = "UVMap"                                  # Larian's layout for now; stage 5 places it in the item's atlas
uw.name = uw.data.name = NAME
uw.data.materials.clear()
uw.data.materials.append(bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT))
coll = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
for c in list(uw.users_collection):
    c.objects.unlink(uw)
coll.objects.link(uw)
uw.parent = rig
uw.matrix_parent_inverse = rig.matrix_world.inverted()
mods = [m for m in uw.modifiers if m.type == "ARMATURE"]
arm_mod = mods[0] if mods else uw.modifiers.new("Armature", "ARMATURE")
arm_mod.object = rig
V = [v.co.copy() for v in uw.data.vertices]
zs = [v.z for v in V]
bones = {b.name for b in rig.data.bones}
groups = [g.name for g in uw.vertex_groups]
short = sum(1 for v in uw.data.vertices if abs(sum(g.weight for g in v.groups) - 1) > 0.01)
print(f"OUT briefs: {sum(z0 <= 1.15 for z0 in lows)} of {len(parts)} pieces kept, cut at z {TRIM}: {len(V)} of {n0} vertices, "
      f"{len(uw.data.polygons)} faces, z {min(zs):.3f}..{max(zs):.3f}; groups not on the rig: "
      f"{[g for g in groups if g not in bones]}; vertices not summing to 1: {short}")

# --- checks at rest: the body, the skirt (outside and lining) --------------------------------------------------------
me = {NAME: ml.world_mesh(uw, triangles=True)}
SKIRT = "SE_Skirt"                 # the skirt to check against
skirt = bpy.data.objects.get(SKIRT)
if skirt is not None:
    me[SKIRT] = ml.world_mesh(skirt, triangles=True)
own, pairs = ml.crossings(me, against=list(me))
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
SKIN = BVHTree.FromPolygons([body.matrix_world @ v.co for v in body.data.vertices], [tuple(p.vertices) for p in body.data.polygons])
TB = BVHTree.FromPolygons(me[NAME][0], me[NAME][1], all_triangles=True)
so = ml.skin_offsets(V, SKIN)
print(f"OUT self crossings {own[NAME]}; crossing the skirt {pairs.get((NAME, SKIRT), 0)}; crossing the body "
      f"{len(TB.overlap(SKIN))}; off the skin mm min {so.min():.2f} median {np.median(so):.2f} max {so.max():.2f}")
gap = None
if skirt is not None:                                # how far inside the skirt's lining each brief point is
    lin_t = [i for i, p in enumerate(skirt.data.polygons) if skirt.data.attributes["SE_Region"].data[i].value == 82]
    SV = [skirt.matrix_world @ v.co for v in skirt.data.vertices]
    TL = BVHTree.FromPolygons(SV, [tuple(skirt.data.polygons[i].vertices) for i in lin_t])
    d = []
    for v in V:
        q, nrm, _, dist = TL.find_nearest(v)
        d.append(dist if (v - q).dot(nrm) > 0 else -dist)      # the lining faces in: in front of it is inside the skirt
    d = np.array(d) / ml.MM
    gap = dict(min=round(float(d.min()), 2), median=round(float(np.median(d)), 2))
    print(f"OUT briefs inside the skirt's lining by mm: min {d.min():.2f}, median {np.median(d):.2f} "
          f"({int((d < 0).sum())} points outside it)")
REPORT.write_text(json.dumps(dict(vertices=len(V), faces=len(uw.data.polygons), z=[min(zs), max(zs)], trim=TRIM,
                                  crossings_self=own[NAME], crossings_skirt=pairs.get((NAME, SKIRT), 0),
                                  crossings_body=len(TB.overlap(SKIN)), off_skin_mm=[float(so.min()), float(np.median(so))],
                                  inside_lining_mm=gap), indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
