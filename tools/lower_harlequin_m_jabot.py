"""Harlequin Body Type 2 (HUM_M), build 1.0.0.28: the jabot (HQM_Cravat) lowered onto the shirt front.

The r2 jabot was raised JAB_LIFT = 4 mm (tools/fit_harlequin_m_vanilla_cravat.py) so that its top covered the
collar's open front from 30 degrees above. With the collar closed at the centre front (tools/close_harlequin_m_collar.py)
there is no opening to cover, and the user asked for the jabot to lie lower, on the shirt. It is moved down as it lies:
every vertex the same, so no face or UV changes. Its weights near the collar are then taken again from the collar,
as the fit script holds them (BAND_HOLD: the collar's own within 3 mm, fading out by 12 mm), from the collar as it now
is: the collar's front, closed, has new weights, and the jabot pinned to it has to move with it (lowered on the r2
weights, the jabot crossed the collar's front by up to 1.5 mm in the human walk and run, 194 pairs). Then each piece it
could meet is checked at rest.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/lower_harlequin_m_jabot.py -- [drop=4] [hold=1] [hollow=<mm>] [--save | copy=<blend>] [json=<file>]

hollow=<mm>: lowered, the jabot's front frills dipped into the hollow between the pecs (4 points 5.3-6.0 mm inside the
tape line, against the 5 mm rule): bring the visible jabot below 156 cm out (+y) to that depth, fading over 10 mm.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
SAVE = "--save" in ARGS
DROP = float(OPT.get("drop", 4.0)) / 1000        # the r2 lift, taken back [the fit script's JAB_LIFT]
OUT = Path(OPT.get("json", ROOT / "reference/game/harlequin-bt2/fix-r1/jabot-lower.json"))
OTHERS = ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons"]
HOLD = (3.0 / 1000, 12.0 / 1000)                 # the fit script's BAND_HOLD [its own, mine]

cr = bpy.data.objects["HQM_Cravat"]
assert all(abs(cr.matrix_world[i][j] - (i == j)) < 1e-9 for i in range(4) for j in range(4)), "the cravat's frame is not the world's"


def tree_of(o):
    V, F = ml.world_mesh(o, True)
    return BVHTree.FromPolygons(V, F, all_triangles=True)


def clearances():
    """The cravat's nearest distance to each piece (mm), and the crossing pairs among them (ml.crossings)."""
    meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in ["HQM_Cravat"] + OTHERS}
    own, pairs = ml.crossings(meshes)
    P = [cr.matrix_world @ v.co for v in cr.data.vertices]
    near = {}
    for n in OTHERS:
        t = tree_of(bpy.data.objects[n])
        near[n] = round(min(t.find_nearest(p)[3] for p in P) * 1000, 2)
    return dict(own_cravat=own["HQM_Cravat"], pairs={f"{a} x {b}": v for (a, b), v in pairs.items() if "HQM_Cravat" in (a, b)},
                nearest_mm=near)


before = clearances()
for v in cr.data.vertices:
    v.co.z -= DROP
cr.data.update()
# the collar holds the jabot's top: its weights within HOLD[0], blended out by HOLD[1]
collar = bpy.data.objects["HQM_Collar"]
src = sl.SkinSource(collar)
ct = tree_of(collar)
names = {g.index: g.name for g in cr.vertex_groups}
held, changed = 0, 0.0
for v in (cr.data.vertices if OPT.get("hold", "1") == "1" else []):   # hold=0: the weights already held
    p = cr.matrix_world @ v.co
    q, _n, _k, d = ct.find_nearest(p)
    kb = sl.smooth((HOLD[1] - d) / (HOLD[1] - HOLD[0]))
    if kb <= 0:
        continue
    w0 = {names[g.group]: g.weight for g in v.groups if g.weight > 0}
    w = sl.finish(sl.add(sl.add({}, w0, 1 - kb), src.weights_at(q), kb))
    changed = max(changed, sum(abs(w.get(b, 0) - w0.get(b, 0)) for b in set(w) | set(w0)) / 2)
    held += 1
    for g in list(v.groups):
        cr.vertex_groups[g.group].remove([v.index])
    for b, x in w.items():
        (cr.vertex_groups.get(b) or cr.vertex_groups.new(name=b)).add([v.index], x, "REPLACE")
cr.data.update()


def hull_depths():
    """The visible jabot below 156 cm against the tape line, as the fit script's measure() takes it: mdsew.hull_depth of
    each point against the torso (body and shirt within 17 cm of the centre), mm. Returns (vertex indices, depths)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import mdsew
    me = cr.data
    V = np.array([tuple(cr.matrix_world @ v.co) for v in me.vertices])
    bV = np.array(ml.world_mesh(bpy.data.objects["HUM_M_NKD_Body_A_Mesh"], True)[0])
    sV = np.array(ml.world_mesh(bpy.data.objects["HQM_Shirt"], True)[0])
    wc = tree_of(bpy.data.objects["HQM_Waistcoat"])
    torso = np.vstack([bV[np.abs(bV[:, 0]) < 0.17], sV[np.abs(sV[:, 0]) < 0.17]])
    idx = np.array([i for i, p in enumerate(V) if p[2] < 1.56 and
                    wc.ray_cast(Vector(p) + Vector((0, 0.0003, 0)), Vector((0, 1, 0)), 0.3)[0] is None])
    return idx, mdsew.hull_depth(V[idx] / 0.001, torso / 0.001)


HOLLOW = float(OPT["hollow"]) / 1000 if "hollow" in OPT else None   # bring the jabot out of hollows to this depth [mine]
hollow = None
if HOLLOW is not None:
    R = 10.0 / 1000                                                 # the bulge's radius round each deep point [mine]
    idx, hd = hull_depths()
    first = round(float(hd.max()), 2)
    for _round in range(3):
        deep = [(i, d / 1000 - HOLLOW) for i, d in zip(idx, hd) if d / 1000 > HOLLOW]
        if not deep:
            break
        V = np.array([tuple(v.co) for v in cr.data.vertices])
        lift = np.zeros(len(V))
        for i, extra in deep:
            r = np.linalg.norm(V - V[i], axis=1)
            lift = np.maximum(lift, extra * np.array([sl.smooth(1 - x / R) for x in r]))
        for v, dy in zip(cr.data.vertices, lift):
            v.co.y += dy
        cr.data.update()
        idx, hd = hull_depths()
    hollow = dict(target_mm=HOLLOW * 1000, max_before_mm=first, max_after_mm=round(float(hd.max()), 2),
                  over_5mm=int((hd > 5).sum()), n=len(idx))
after = clearances()
rep = dict(drop_mm=DROP * 1000, before=before, after=after, weights_held_by_collar=held,
           weights_largest_change=round(changed, 3), hollow=hollow)
print("OUT", json.dumps(rep))
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(rep, indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
elif "copy" in OPT:
    bpy.ops.wm.save_as_mainfile(filepath=OPT["copy"], copy=True)
    print("OUT trial copy", OPT["copy"])
