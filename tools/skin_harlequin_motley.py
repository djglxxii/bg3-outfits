"""Harlequin Outfit, stage 4: skin weights for the Motley item's pieces (HUM_F).

Run after the create_harlequin_* scripts, which rebuild their pieces and so drop the weights:

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/skin_harlequin_motley.py -- [--save]

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib; tools/skin_aerobics_leotard.py is the
model (that leotard passed in game). Kinds:
- HQ_Motley lies on the skin and copies the body's weights at the nearest allowed skin point: never a triangle the
  arm bones mostly move. Its turned edges (rim 3, facing 4) copy its own shell (1, 2). Where the shell bridges the
  seat cleft and the crotch its weights are smoothed (the Aerobics "seat-ext" zone).
- HQ_Band and HQ_Piping follow the Motley (nearest point).
- HQ_Straps lie on the skin: the body's weights at the nearest allowed skin point, averaged over STRAP_SIGMA so a
  strap's width moves as one.
- HQ_Hardware: each ring, slider and clip is rigid on the straps' weights at its centre, and the straps under it
  blend to those weights (skinlib.stiff_patch).
- HQ_Choker: the band and its clasp are rigid on the neck skin under the band (the body above 1.40 and head B's
  neck, face bones left out: tools/skin_sock_hop_scarf.py). The pendant is rigid on the band's weights moved
  PENDANT_CHEST of the way to the chest it rests on (at 0.5 it went
  3-4.5 mm into the chest through the sneak and sprint; 0.9 since 2026-12-01); the ring takes the band's, the link blends between by height.
Each vertex keeps at most four influences, normalized (skinlib.finish). Numbers without a source are [mine].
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
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
RIG, BODY = "Armature", "HUM_F_NKD_Body_A_Mesh"
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"
ARM_BONES = ("Shoulder", "Elbow", "Wrist", "Finger")
LIMB = ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Cup")
STRAP_SIGMA = 0.005
PENDANT_CHEST = float(OPT.get("pendant-chest", 0.0))
FACE_MAX = 0.05
BAND_SIGMA = 0.006
MM = 0.001

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
rig = bpy.data.objects[RIG]
body = bpy.data.objects[BODY]
RIGB = {b.name for b in rig.data.bones}
BW = sl.vertex_weights(body)
BV = sl.world_verts(body)


def share(w, bones):
    return sum(x for b, x in w.items() if b.startswith(bones))


SKIN = sl.SkinSource(body, lambda tri, c: max(share(BW[i], ARM_BONES) for i in tri.vertices) < 0.5, BW, BV)
results, info = {}, {}


def bind(name, w):
    obj = bpy.data.objects[name]
    w = [sl.finish(x) for x in w]
    sl.bind(obj, rig, w)
    results[name] = w
    info[name] = sl.summary(obj, w)
    print("OUT", str(info[name])[:300])


def source(names):
    return [sl.SkinSource(bpy.data.objects[n], weights=results[n]) for n in names]


def nearest(srcs, p):
    best = None
    for s in srcs:
        q, _, k, d = s.tree.find_nearest(p)
        if best is None or d < best[0]:
            best = (d, sl.interp(q, s.tris[k], s.verts, s.weights))
    return best[1]


def smooth_weights(obj, weights, test, iters, alpha):
    V = sl.world_verts(obj)
    nb = [[] for _ in V]
    for e in obj.data.edges:
        a, b = e.vertices
        nb[a].append(b)
        nb[b].append(a)
    sel = [i for i, p in enumerate(V) if test(p) and nb[i]]
    w = list(weights)
    for _ in range(iters):
        new = {}
        for i in sel:
            avg = {}
            for j in nb[i]:
                sl.add(avg, w[j], 1.0 / len(nb[i]))
            new[i] = sl.add(sl.add({}, w[i], 1.0 - alpha), avg, alpha)
        for i, x in new.items():
            w[i] = x
    print(f"OUT {obj.name}: {len(sel)} vertices smoothed ({iters} passes)")
    return w


def region_verts(obj, tags):
    tag = obj.data.attributes["HQ_Region"]
    out = set()
    for poly, t in zip(obj.data.polygons, tag.data):
        if t.value in tags:
            out |= set(poly.vertices)
    return out


# ---- the Motley: the body's weights, the seat and crotch smoothed, the turned edges on the shell's
mot = bpy.data.objects["HQ_Motley"]
V = sl.world_verts(mot)
w = [sl.finish(SKIN.weights_at(p)) for p in V]
w = smooth_weights(mot, w, lambda p: p.z < 1.03 and p.y < -0.012, 10, 0.5)
shell, tag = region_verts(mot, {1, 2}), mot.data.attributes["HQ_Region"]
trim = region_verts(mot, {3, 4}) - shell
src = sl.SkinSource(mot, keep=lambda t, c: tag.data[t.polygon_index].value in (1, 2), weights=w, verts=V)
for i in trim:
    w[i] = sl.finish(src.weights_at(V[i]))
print(f"OUT HQ_Motley: {len(trim)} trim vertices follow the shell")
bind("HQ_Motley", w)

# ---- the band and the piping follow the Motley
for name in [n for n in ("HQ_Band", "HQ_Piping") if n in bpy.data.objects]:      # the band is painted since 1.0.0.5
    s = source(["HQ_Motley"])
    bind(name, [nearest(s, p) for p in sl.world_verts(bpy.data.objects[name])])

# ---- the straps on the skin, each width moving as one
st = bpy.data.objects["HQ_Straps"]
SV = sl.world_verts(st)
sw = sl.spatial_smooth(SV, [sl.finish(SKIN.weights_at(p)) for p in SV], STRAP_SIGMA)

# A strap's end grows out of the piping (create_harlequin_straps.py, Worn.join): within JOIN_R of the piping it takes the
# piping's weights, blended out over that distance, so the join doesn't slide open in a pose (1.4 mm in the 36 degree
# twist with skin weights) [JOIN_R mine]
JOIN_R = 0.012
_pv, _pf = ml.world_mesh(bpy.data.objects["HQ_Piping"], triangles=True)
_ptree = BVHTree.FromPolygons([tuple(v) for v in _pv], _pf, all_triangles=True)
_psrc = source(["HQ_Piping"])
_n = 0
for i, p in enumerate(SV):
    hit = _ptree.find_nearest(p, JOIN_R)
    if hit[0] is None:
        continue
    t = 1.0 - hit[3] / JOIN_R
    f = t * t * (3 - 2 * t)
    sw[i] = sl.finish(sl.add(sl.add({}, sw[i], 1.0 - f), nearest(_psrc, p), f))
    _n += 1
print(f"OUT HQ_Straps: {_n} vertices near the piping follow it")

# ---- the hardware: each piece rigid on the straps under it, the straps stiffened round it
hw = bpy.data.objects["HQ_Hardware"]
HV = sl.world_verts(hw)
faces = [tuple(p.vertices) for p in hw.data.polygons]
comp = ml.mesh_components(faces, len(HV))
vcomp = {}
for f, c in zip(faces, comp):
    for i in f:
        vcomp[i] = int(c)
strap_src = sl.SkinSource(st, weights=sw, verts=SV)
hwW = [None] * len(HV)
pieces = []
for c in sorted(set(vcomp.values())):
    ids = [i for i, k in vcomp.items() if k == c]
    centre = sum((HV[i] for i in ids), Vector()) / len(ids)
    radius = max((HV[i] - centre).length for i in ids)
    wc = sl.finish(strap_src.weights_at(centre))
    pieces.append((centre, radius, wc))
    for i in ids:
        hwW[i] = dict(wc)
for centre, radius, wc in pieces:
    sw = sl.stiff_patch(SV, sw, centre, wc, radius, radius + 10 * MM)
bind("HQ_Straps", sw)
bind("HQ_Hardware", hwW)
print(f"OUT HQ_Hardware: {len(pieces)} rigid pieces, radii {sorted(round(r / MM) for _, r, _ in pieces)} mm")

# ---- the choker on the neck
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
NV = list(BV) + list(HVv)
NW = list(BW) + HWd
NT = body_tris + [tuple(i + n0 for i in t) for t in head_tris]
neck_tree = BVHTree.FromPolygons(NV, NT, all_triangles=True)


def neck_at(p):
    q, _, k, _ = neck_tree.find_nearest(p)
    return sl.interp(q, NT[k], NV, NW)


ch = bpy.data.objects["HQ_Choker"]
CV = sl.world_verts(ch)
cfaces = [tuple(p.vertices) for p in ch.data.polygons]
ccomp = ml.mesh_components(cfaces, len(CV))
ctag = ch.data.attributes["HQ_Region"].data
vc, vt = {}, {}
for f, c, t in zip(cfaces, ccomp, ctag):
    for i in f:
        vc[i], vt[i] = int(c), t.value
band_ids = [i for i, t in vt.items() if t == 12]
band_w = {}
for i in band_ids:
    sl.add(band_w, neck_at(CV[i]), 1.0 / len(band_ids))
band_w = sl.finish(band_w)
groups = {}
for i, c in vc.items():
    if vt[i] != 12:
        groups.setdefault(c, []).append(i)
front = sorted((g for g in groups.values() if sum(CV[i].y for i in g) > 0), key=lambda g: -sum(CV[i].z for i in g) / len(g))
assert len(front) == 3, f"{len(front)} front pieces on the choker (ring, link, pendant expected)"
ring_g, link_g, gem_g = front
gem_low = min((CV[i] for i in gem_g), key=lambda p: p.z)
chest_w = sl.finish(SKIN.weights_at(gem_low))
front_w = None                                              # the band's weights where the ring hangs: its front middle
pend_w = None
# The band follows the neck skin under it, averaged over BAND_SIGMA so its two faces and its height move as one (the
# Sock Hop scarf's band, passed in game). Rigid on the average, it went 3.4-4.5 mm into the neck's base through the
# sneak, where the neck bends under it. The clasp and the ring take the band's weights where they sit.
band_pts = [CV[i] for i in band_ids]
band_sm = sl.spatial_smooth(band_pts, [sl.finish(neck_at(p)) for p in band_pts], BAND_SIGMA)
from mathutils.kdtree import KDTree
bkd = KDTree(len(band_pts))
for k, p in enumerate(band_pts):
    bkd.insert(p, k)
bkd.balance()
ring_c = sum((CV[i] for i in ring_g), Vector()) / len(ring_g)
front_w = band_sm[bkd.find(ring_c)[1]]
# The pendant hangs from the ring, so it moves with the band's front. On the chest's weights (0.9, test build 1.0.0.1) it
# stayed put while the choker turned with her head: "as if glued to the chest" (the user, 2026-12-01). PENDANT_CHEST is how
# far its weights still lean to the chest it rests against.
pend_w = sl.finish(sl.add(sl.add({}, front_w, 1.0 - PENDANT_CHEST), chest_w, PENDANT_CHEST))
cw = [dict(band_w) for _ in CV]
for k, i in enumerate(band_ids):
    cw[i] = band_sm[k]
for g in groups.values():
    if g is not link_g and g is not gem_g:
        c = sum((CV[i] for i in g), Vector()) / len(g)
        wg = band_sm[bkd.find(c)[1]]
        for i in g:
            cw[i] = dict(wg)
for i in gem_g:
    cw[i] = dict(pend_w)
z_hi, z_lo = max(CV[i].z for i in link_g), min(CV[i].z for i in link_g)
for i in link_g:
    t = (z_hi - CV[i].z) / (z_hi - z_lo)
    cw[i] = sl.finish(sl.add(sl.add({}, front_w, 1.0 - t), pend_w, t))
bind("HQ_Choker", cw)
print("OUT choker band", {b: round(x, 3) for b, x in band_w.items()}, "pendant", {b: round(x, 3) for b, x in pend_w.items()})
for o in new:                                               # the head was only read
    bpy.data.objects.remove(o, do_unlink=True)

(ROOT / "projects/harlequin/review/stage4-motley-skin.json").write_text(json.dumps({k: str(v) for k, v in info.items()}, indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
