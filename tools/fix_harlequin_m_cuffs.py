"""Harlequin Outfit, Body Type 2 (HUM_M), build 1.0.0.28: sew the shirt's cuffs back to its sleeves.

The fault (in game on 1.0.0.27, the user's back view of an elf): an open slit on the left forearm just above the cuff.
The cause: Larian's HUM_M_CLT_Shirt_B comes in through glTF split at its UV seams, so its sleeve, the cuff's outer and
inner faces and the ring inside the cuff's top are separate loose parts whose edges lie exactly on each other.
tools/create_harlequin_m_shirt.py then ran meshlib's order_layers / untangle_parts / smooth_crossings over the whole
shirt, which treat loose parts as layers laid through each other and step them apart: at the cuffs they moved the parts
off each other by up to 8.8 mm on the left and 8.0 on the right (more on the left, because order_layers picks each
pair's side once, by a majority vote that came out differently on the two sides). Larian's own shirt has no gap there.

The fix: meshlib.split_seams finds every seam that was one place in Shirt_B on the sleeves (|x| > 0.30 m), and
meshlib.sew_seams welds each at its mean place, the parts bending to meet over REACH; the welded vertex takes the mean
of the seam's weights, so the seam cannot open in motion; its corners the mean corner normal (the shading line goes);
UVs are per corner and do not change. Only the shirt's sleeves change.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/fix_harlequin_m_cuffs.py -- [--save] [json=<file>]

Without --save it measures what it would do and leaves the workbench as it was. [mine] marks my numbers.
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
OPTS = dict(a.split("=", 1) for a in ARGS if "=" in a)
OUT = Path(OPTS.get("json", ROOT / "reference/game/harlequin-bt2/fix-r1/cuffs.json"))
SRC = ROOT / "reference/game/harlequin-bt2/examples/HUM_M_CLT_Shirt_B.glb"
SLEEVE_X = float(OPTS.get("x", 0.30))   # the sleeves: past the shoulder joint (x 0.204) [mine]; x=0.19 (dry run
                          # only) reads the armhole's seams too
REACH = 20 * ml.MM        # the parts bend to meet their seam over this [mine]
FIT = 12 * ml.MM          # a seam chain moved further than this on average was rebuilt, not moved (the torso: 116-313 mm;
                          # the left cuff's inner ring moved 6.9 mm and is a seam) [mine]

rig = bpy.data.objects["Armature"]
sh = bpy.data.objects["HQM_Shirt"]


def where(p):
    """The seam's place: side, and t along the forearm from the wrist (mm; < 0 up the arm)."""
    s = "L" if p.x > 0 else "R"
    e = rig.matrix_world @ rig.data.bones["Elbow_" + s].head_local
    w = rig.matrix_world @ rig.data.bones["Wrist_" + s].head_local
    t = (p - w).dot((w - e).normalized())
    reg = "cuff" if t > -0.05 else ("forearm" if t > -0.27 else "upper arm")
    return s, reg, round(t * 1000, 1)


before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(SRC))
imported = [o for o in bpy.data.objects if o not in before]
src = next(o for o in imported if o.name == "HUM_M_CLT_Shirt_B_Mesh")
bpy.context.view_layer.update()


def tuck_zone(p0, p1):
    """create_harlequin_m_shirt.py cut every Shirt_B edge with both ends at 1.0 < z < 1.24 once (the tuck zone, which
    takes in the cuffs' lower half): one midpoint on that edge."""
    return int(all(1.0 < p[2] < 1.24 for p in (p0, p1)))


groups, rep = ml.split_seams(sh, src, keep=lambda co: abs(co[0]) > SLEEVE_X, fit=FIT, inserted=tuck_zone)
for o in imported:
    bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images):
    for d in list(coll):
        if d.users == 0:
            coll.remove(d)

W = [sh.matrix_world @ v.co for v in sh.data.vertices]
per = {}
for g in groups:
    c = sum((W[k] for k in g), Vector()) / len(g)
    s, reg, t = where(c)
    spread = max((W[a] - W[b]).length for a in g for b in g) / ml.MM
    e = per.setdefault(f"{s} {reg}", dict(seams=0, open_over_0_1mm=0, widest_mm=0.0, widest_at_t_mm=None))
    e["seams"] += 1
    e["open_over_0_1mm"] += spread > 0.1
    if spread > e["widest_mm"]:
        e["widest_mm"], e["widest_at_t_mm"] = round(spread, 2), t
rep["before_by_place"] = per


def sleeve_boundary():
    """Open (one-face) edges on the sleeves, by side and place."""
    cnt = {}
    for f in sh.data.polygons:
        for ek in f.edge_keys:
            cnt[ek] = cnt.get(ek, 0) + 1
    out = {}
    for (a, b), k in cnt.items():
        p = (sh.data.vertices[a].co + sh.data.vertices[b].co) / 2
        if k == 1 and abs(p.x) > SLEEVE_X:
            s, reg, _t = where(p)
            out[f"{s} {reg}"] = out.get(f"{s} {reg}", 0) + 1
    return out


n_before = len(sh.data.vertices)
rep["open_edges_before"] = sleeve_boundary()
rep["sew"] = ml.sew_seams(sh, groups, reach=REACH)
rep["open_edges_after"] = sleeve_boundary()
rep["shirt_vertices"] = [n_before, len(sh.data.vertices)]
assert not any(k.endswith("cuff") or k.endswith("forearm") for k in rep["open_edges_after"]), rep["open_edges_after"]
print("OUT", json.dumps(rep, indent=1))
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(rep, indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
