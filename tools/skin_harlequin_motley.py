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

Gnome (--body=GNO_F, on reference/game/workbench/harlequin-gno.blend; gnome plan stage E, 2026-12-17): the same rules
on her body, her head B's neck and her skeleton. The body heights (the seat zone's top 1.03, the clips' 0.88, the neck
skin's foot 1.40) are Body Type 1's carried to her by the body map (the median height of the map's pairs within 10 mm);
the head's top (1.63, 30 mm over Body Type 1's chin) is 30 mm over hers (1.09 m, review/gnome/stageA-neck.json).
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
BODY_KEY = OPT.get("body", "HUM_F")
RIG, BODY = "Armature", f"{BODY_KEY}_NKD_Body_A_Mesh"
HEAD = ROOT / ("reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf" if BODY_KEY == "HUM_F"
               else f"reference/game/workbench/build-harlequin-{BODY_KEY[:3].lower()}/heads/{BODY_KEY}_NKD_Head_B.gltf")
SEAT_TOP, NECK_FOOT, HEAD_TOP = 1.03, 1.40, 1.63
RING_PELVIS = float(OPT["ring-pelvis"]) if "ring-pelvis" in OPT else None   # --ring-pelvis=k: the thigh rings' Root_M share x k
ARM_BONES = ("Shoulder", "Elbow", "Wrist", "Finger")
LIMB = ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Cup")
STRAP_SIGMA = 0.005
CLIP_BELOW = 0.88                 # the garter's hardware below this height is on the welt (the clips at z .84-.87, the connectors at .895)
if BODY_KEY != "HUM_F":
    _m = np.load(ROOT / f"reference/game/bodies/map_HUM_F_{BODY_KEY}.npz")
    _a, _b = _m["pos_a"][:, 1], _m["pos_b"][:, 1]           # glTF y is up

    def carried(h, win=0.01):
        return float(np.median(_b[np.abs(_a - h) < win]))
    SEAT_TOP, CLIP_BELOW, NECK_FOOT = carried(SEAT_TOP), carried(CLIP_BELOW), carried(NECK_FOOT)
    HEAD_TOP = {"GNO_F": 1.09 + 0.03}[BODY_KEY]           # her chin 1.088-1.092 (stageA-neck.json) + Body Type 1's 30 mm
    print(f"OUT {BODY_KEY}: seat zone under {SEAT_TOP:.3f}, clips under {CLIP_BELOW:.3f}, neck skin {NECK_FOOT:.3f}-{HEAD_TOP:.3f}")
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
w = smooth_weights(mot, w, lambda p: p.z < SEAT_TOP and p.y < -0.012, 10, 0.5)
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
    if RING_PELVIS is not None and centre.z < SEAT_TOP:     # a thigh ring (the cups' rings are higher)
        # It sits on the thigh, so it follows the thigh: the pelvis's share of its weights scaled by RING_PELVIS. On the
        # gnome the strap weights at her ring, 45 mm under her hip joint, gave the pelvis 0.17 (Body Type 1's, 70 mm
        # under: 0.06), and her raised thigh rose through the ring (gnome plan §12.2).
        wc = sl.finish({b: x * (RING_PELVIS if b == "Root_M" else 1.0) for b, x in wc.items()})
    pieces.append((centre, radius, wc))
    for i in ids:
        hwW[i] = dict(wc)
# The garter (the drop straps, their connector rings, clips and buttons): its own object, exported with the Motley (in
# the shoes item 1.0.0.20-1.0.0.22, the Motley's again from 1.0.0.23): its straps on the skin, its hardware rigid on
# them, the clips with the welt, and the loop round the thigh ring stiffened to the ring's weights.
go = bpy.data.objects.get("HQ_Garter")
if go is not None:
    GV = sl.world_verts(go)
    gtag = go.data.attributes["HQ_Region"].data
    gfaces = [tuple(p.vertices) for p in go.data.polygons]
    gcomp = ml.mesh_components(gfaces, len(GV))
    gmetal = set()
    for k_, f in enumerate(gfaces):
        if gtag[k_].value != 10:
            gmetal.update(f)
    gw = sl.spatial_smooth(GV, [sl.finish(SKIN.weights_at(p)) for p in GV], STRAP_SIGMA)
    g_src = sl.SkinSource(go, keep=lambda t_, c_: gtag[t_.polygon_index].value == 10, weights=gw, verts=GV)
    gpieces = []
    gvc = {}
    for f, c in zip(gfaces, gcomp):
        for i in f:
            gvc[i] = int(c)
    _low = [i for i in gmetal if GV[i].z < CLIP_BELOW]              # each leg's clip and button: one rigid thing, one set of weights
    _welt = {s_: sum((GV[i] for i in _low if (GV[i].x > 0) == s_), Vector()) / max(1, sum(1 for i in _low if (GV[i].x > 0) == s_))
             for s_ in (True, False)}
    for c in sorted({gvc[i] for i in gmetal}):
        ids = [i for i in gmetal if gvc[i] == c]
        centre = sum((GV[i] for i in ids), Vector()) / len(ids)
        radius = max((GV[i] - centre).length for i in ids)
        if centre.z < CLIP_BELOW:
            centre = _welt[centre.x > 0]
            radius = max((GV[i] - centre).length for i in ids)
        # the clip and its button grip the stocking's welt, so they move as the welt does: the skin's own weights there,
        # as the stocking takes them above z .40 (tools/skin_harlequin_boots.py); on the strap's (smoothed over
        # STRAP_SIGMA) they met the welt in the human idle (4-6 pairs, z .84) [mine]
        wc = sl.finish(SKIN.weights_at(centre) if centre.z < CLIP_BELOW else g_src.weights_at(centre))
        gpieces.append((centre, radius, wc))
        for i in ids:
            gw[i] = dict(wc)
    _gs = [i for i in range(len(GV)) if i not in gmetal]
    _gsv = [GV[i] for i in _gs]
    _gsw = [gw[i] for i in _gs]
    for centre, radius, wc in pieces + gpieces:                  # the Motley's thigh rings too: the drop strap loops round them
        far = 25 * MM if centre.z < CLIP_BELOW else 10 * MM     # the clip's loop eased over more strap: at 10 mm it crossed the clip (idle, 3 pairs)
        _gsw = sl.stiff_patch(_gsv, _gsw, centre, wc, radius + (8 * MM if centre.z < CLIP_BELOW else 0), radius + far)
    for i, w_ in zip(_gs, _gsw):
        gw[i] = w_
    for centre, radius, wc in gpieces:                           # the Motley's straps near the garter's hardware, as before
        sw = sl.stiff_patch(SV, sw, centre, wc, radius, radius + 10 * MM)
for centre, radius, wc in pieces:
    sw = sl.stiff_patch(SV, sw, centre, wc, radius, radius + 10 * MM)
bind("HQ_Straps", sw)
bind("HQ_Hardware", hwW)
if go is not None:
    bind("HQ_Garter", gw)
    print(f"OUT HQ_Garter: {len(GV)} vertices, {len(gpieces)} rigid pieces")
print(f"OUT HQ_Hardware: {len(pieces)} rigid pieces, radii {sorted(round(r / MM) for _, r, _ in pieces)} mm")

# ---- the choker on the neck
old = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(HEAD))
new = [o for o in bpy.data.objects if o not in old]
ho = next(o for o in new if o.name.startswith(f"{BODY_KEY}_NKD_Head_B_Mesh") and "LOD" not in o.name)
HWraw, HVv = sl.vertex_weights(ho), sl.world_verts(ho)
face = [sum(x for b, x in q.items() if b not in RIGB) for q in HWraw]
HWd = [sl.finish({b: x for b, x in q.items() if b in RIGB}) if sum(x for b, x in q.items() if b in RIGB) > 0 else {"Head_M": 1.0}
       for q in HWraw]
ho.data.calc_loop_triangles()
head_tris = [tuple(t.vertices) for t in ho.data.loop_triangles
             if sum((HVv[i] for i in t.vertices), Vector()).z / 3 < HEAD_TOP and max(face[i] for i in t.vertices) < FACE_MAX]
body.data.calc_loop_triangles()
body_tris = [tuple(t.vertices) for t in body.data.loop_triangles
             if sum((BV[i] for i in t.vertices), Vector()).z / 3 > NECK_FOOT and max(share(BW[i], LIMB) for i in t.vertices) < 0.05]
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
# since the garment review (2026-12-06) the ring hangs from a bail under the band, and the diamond from its own bail on
# the link: five pieces, the bail and the ring on top, then the link (the tallest of the rest), the diamond's bail, and
# the diamond (the lowest)
assert len(front) == 5, f"{len(front)} front pieces on the choker (bail, ring, link, diamond's bail, diamond expected)"
bail_g, ring_g = front[0], front[1]
_low = front[2:]
gem_g = min(_low, key=lambda g: min(CV[i].z for i in g))
link_g = max((g for g in _low if g is not gem_g), key=lambda g: max(CV[i].z for i in g) - min(CV[i].z for i in g))
gbail_g = next(g for g in _low if g is not gem_g and g is not link_g)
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
    if g is not link_g and g is not gem_g and g is not gbail_g:
        c = sum((CV[i] for i in g), Vector()) / len(g)
        wg = band_sm[bkd.find(c)[1]]
        for i in g:
            cw[i] = dict(wg)
for i in gem_g + gbail_g:                                  # the diamond and its bail move as one
    cw[i] = dict(pend_w)
z_hi, z_lo = max(CV[i].z for i in link_g), min(CV[i].z for i in link_g)
for i in link_g:
    t = (z_hi - CV[i].z) / (z_hi - z_lo)
    cw[i] = sl.finish(sl.add(sl.add({}, front_w, 1.0 - t), pend_w, t))
bind("HQ_Choker", cw)
print("OUT choker band", {b: round(x, 3) for b, x in band_w.items()}, "pendant", {b: round(x, 3) for b, x in pend_w.items()})
for o in new:                                               # the head was only read
    bpy.data.objects.remove(o, do_unlink=True)

(ROOT / OPT.get("report", "projects/harlequin/review/stage4-motley-skin.json")).write_text(json.dumps({k: str(v) for k, v in info.items()}, indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
