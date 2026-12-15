"""Santa's Enchantress Outfit, stage 4: skin weights for the choker (HUM_F, projects/santa-enchantress-choker).

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/skin_santa_enchantress_choker.py -- [--save]

As the Harlequin choker (tools/skin_harlequin_motley.py, the choker section; passed in game): the band follows the neck
skin under it (the body above 1.40 and head B's neck, face bones left out), averaged over BAND_SIGMA so its faces and
its height move as one; the tab, the ring, the jump ring and the hook take the band's weights where they sit; the bell
the band's front weights moved BELL_CHEST of the way to the chest it rests on (Harlequin's pendant: 0.0 since the
user's "as if glued to the chest", 2026-12-01).
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

SAVE = "--save" in sys.argv
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"
LIMB = ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Cup")
ARM_BONES = ("Shoulder", "Elbow", "Wrist", "Finger")
FACE_MAX, BAND_SIGMA, BELL_CHEST = 0.05, 0.006, 0.0   # 0.3 tried: the rings it hangs by then twisted through each other
TAG_BAND, TAG_BELL, TAG_CLAP = 130, 132, 133

rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
RIGB = {b.name for b in rig.data.bones}
BW, BV = sl.vertex_weights(body), sl.world_verts(body)


def share(w, bones):
    return sum(x for b, x in w.items() if b.startswith(bones))


SKIN = sl.SkinSource(body, lambda tri, c: max(share(BW[i], ARM_BONES) for i in tri.vertices) < 0.5, BW, BV)
old = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(HEAD))
new = [o for o in bpy.data.objects if o not in old]
ho = next(o for o in new if o.name.startswith("HUM_F_NKD_Head_B_Mesh") and "LOD" not in o.name)
HWraw, HVv = sl.vertex_weights(ho), sl.world_verts(ho)
face = [sum(x for b, x in q.items() if b not in RIGB) for q in HWraw]
HWd = [sl.finish({b: x for b, x in q.items() if b in RIGB}) if sum(x for b, x in q.items() if b in RIGB) > 0 else {"Head_M": 1.0}
       for q in HWraw]
ho.data.calc_loop_triangles()
head_tris = [tuple(t.vertices) for t in ho.data.loop_triangles
             if sum((HVv[i] for i in t.vertices), Vector()).z / 3 < 1.63 and max(face[i] for i in t.vertices) < FACE_MAX]
body.data.calc_loop_triangles()
body_tris = [tuple(t.vertices) for t in body.data.loop_triangles
             if sum((BV[i] for i in t.vertices), Vector()).z / 3 > 1.40 and max(share(BW[i], LIMB) for i in t.vertices) < 0.05]
n0 = len(BV)
NV, NW = list(BV) + list(HVv), list(BW) + HWd
NT = body_tris + [tuple(i + n0 for i in t) for t in head_tris]
neck_tree = BVHTree.FromPolygons(NV, NT, all_triangles=True)
for o in new:                                           # the head was only read
    bpy.data.objects.remove(o, do_unlink=True)


def neck_at(p):
    q, _, k, _ = neck_tree.find_nearest(p)
    return sl.interp(q, NT[k], NV, NW)


ch = bpy.data.objects["SE_Choker"]
CV = sl.world_verts(ch)
cfaces = [tuple(p.vertices) for p in ch.data.polygons]
ctag = [d.value for d in ch.data.attributes["SE_Region"].data]
vt = {}
for f, t in zip(cfaces, ctag):
    for i in f:
        vt[i] = t
comp = ml.mesh_components(cfaces, len(CV))
_cv = {}
for f, c in zip(cfaces, comp):
    for i in f:
        _cv[i] = int(c)
_bc = {}
for i, t in vt.items():
    if t == TAG_BAND:
        _bc[_cv[i]] = _bc.get(_cv[i], 0) + 1
MAIN = max(_bc, key=_bc.get)                       # the band itself; the underlap at the back is the other velvet piece
band_ids = [i for i, t in vt.items() if t == TAG_BAND and _cv[i] == MAIN]
band_pts = [CV[i] for i in band_ids]
band_sm = sl.spatial_smooth(band_pts, [sl.finish(neck_at(p)) for p in band_pts], BAND_SIGMA)
bkd = KDTree(len(band_pts))
for k, p in enumerate(band_pts):
    bkd.insert(p, k)
bkd.balance()
front = Vector((0.0, max(p.y for p in band_pts), min(p.z for p in band_pts)))
front_w = band_sm[bkd.find(front)[1]]
bell_ids = [i for i, t in vt.items() if t in (TAG_BELL, TAG_CLAP)]
bell_low = min((CV[i] for i in bell_ids), key=lambda p: p.z)
bell_w = sl.finish(sl.add(sl.add({}, front_w, 1.0 - BELL_CHEST), sl.finish(SKIN.weights_at(bell_low)), BELL_CHEST))
cw = []
for i, p in enumerate(CV):
    t = vt.get(i)
    if t == TAG_BAND:
        cw.append(band_sm[band_ids.index(i)] if False else None)
    else:
        cw.append(None)
for k, i in enumerate(band_ids):
    cw[i] = band_sm[k]
comp = ml.mesh_components(cfaces, len(CV))
by_comp = {}
for f, c in zip(cfaces, comp):
    for i in f:
        by_comp.setdefault(int(c), set()).add(i)
full_band = [None] * len(CV)
for k, i in enumerate(band_ids):
    full_band[i] = band_sm[k]
band_tris = []
for f, t, c in zip(cfaces, ctag, comp):
    if t == TAG_BAND and int(c) == MAIN:
        band_tris += [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]
band_tree = BVHTree.FromPolygons(CV, band_tris, all_triangles=True)
TAG_RING = 134
ring_comps = [list(ids) for ids in by_comp.values() if all(vt[i] == TAG_RING for i in ids)]
top_ring = max(ring_comps, key=lambda ids: sum(CV[i].z for i in ids) / len(ids))
for c, ids in by_comp.items():
    ids = list(ids)
    if all(vt[i] == TAG_RING for i in ids) and ids is not top_ring and set(ids) != set(top_ring):
        for i in ids:                                  # the jump ring and the bell's own loop swing with the bell
            cw[i] = dict(bell_w)
        continue
    if all(cw[i] is not None for i in ids):
        continue
    if all(vt[i] == 135 for i in ids):              # the hook, its plate and the bar: one piece of hardware, rigid on
        bk = [i for i in band_ids if CV[i].y < 0]   # the band's weights at the centre back, where they cross the join
        cb = min(bk, key=lambda i: abs(CV[i].x) + abs(CV[i].z - sum(CV[j].z for j in bk) / len(bk)))
        for i in ids:
            cw[i] = dict(full_band[cb])
        continue
    if all(vt[i] == 131 for i in ids) or all(vt[i] == TAG_BAND for i in ids):       # the tab, the hook and the bar lie on the band: the band's weights beside each point
        for i in ids:                              # interpolated on the band's face under it, as the band's own faces are
            q, _, k, _ = band_tree.find_nearest(CV[i])
            cw[i] = sl.finish(sl.interp(q, band_tris[k], CV, full_band))
        continue
    if any(vt[i] in (TAG_BELL, TAG_CLAP) for i in ids):
        w = bell_w
    else:                                              # the tab, the rings, the hook: the band's weights where they sit
        cen = sum((CV[i] for i in ids), Vector()) / len(ids)
        w = band_sm[bkd.find(cen)[1]]
    for i in ids:
        cw[i] = dict(w)
cw = [sl.finish(w) for w in cw]
sl.bind(ch, rig, cw)
print("OUT", str(sl.summary(ch, cw))[:300])
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
