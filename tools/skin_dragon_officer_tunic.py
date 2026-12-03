"""Dragon Officer Outfit, stage 4: skin weights for the tunic and the leather worn on it (HUM_F, projects/dragon-officer-tunic).

Run on the saved workbench (the dress, its details and the leather pieces built):

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/skin_dragon_officer_tunic.py -- [--save]
  blender.cmd --background reference/game/workbench/dragon-officer-fs.blend ... -- --body=HUM_FS [--save]
      (a refitted body: tools/refit_dragon_officer.py; the dress's body and sleeves take Larian's own weights for that
      body, from its version of the doublet, reference/game/larian/doublet/<BODY>_CLT_Doublet_Rich_A.gltf: Body Type 3's
      skeleton has no Shoulder_Twist bones)

Each piece by what it is (references/skinning.md):
- DO_Dress, the body and sleeves: Larian's own weights, as the doublet came (proven in the game's motion);
- its skirt (grown below the cut): the skin's weights at the nearest place, smoothed across the panel (SKIRT_SIGMA), and
  eased from the cut edge's own weights over the first EASE below it, so the join does not hinge;
- its edge cord: the weights of the cloth edge it is bound on;
- DO_Belt and DO_HipStrap: bands on the dress: the dress's weights under them, smoothed along the band, one set across
  the band's width;
- DO_Buckle, each ring and each stud: rigid, the weights of the band it is set on, under its middle;
- DO_Pauldrons: as Larian's own shoulder pads: each point the dress's weights under it, smoothed within its plate.
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SKIRT_SIGMA = float(OPT.get("skirt-sigma", 0.035))   # m [mine]
MID_X = float(OPT.get("mid-x", 0.05))            # m from the centre line where a skirt point is its own leg's alone [mine]
EASE = 0.06                                          # m below the cut [mine]
PLATE_SIGMA = float(OPT.get("plate-sigma", 0.045))   # m [mine]

BODY = OPT.get("body", "HUM_F")
rig = bpy.data.objects["Armature"]
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
Z_BAND = (0.70, 1.25) if BODY == "HUM_F" else (0.70, 1.40)     # torso and thighs, arms left out (Body Type 3: ~12% taller)
dress = bpy.data.objects["DO_Dress"]


def out(*a):
    print("OUT", *a, flush=True)


def mix(a, b, t):
    acc = {}
    sl.add(acc, a, 1 - t)
    sl.add(acc, b, t)
    return sl.finish(acc)


def islands(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    seen, res = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        st, comp = [v], []
        seen.add(v.index)
        while st:
            a = st.pop()
            comp.append(a.index)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen:
                    seen.add(b.index)
                    st.append(b)
        res.append(comp)
    bm.free()
    return res


# ---- the dress
DV, DW = sl.world_verts(dress), sl.vertex_weights(dress)
me = dress.data
reg = me.attributes["DO_Region"].data
vreg = [9] * len(DV)
for p in me.polygons:
    for i in p.vertices:
        vreg[i] = min(vreg[i], reg[p.index].value)
skirt = [i for i in range(len(DV)) if vreg[i] == 3]
cord = [i for i in range(len(DV)) if vreg[i] == 4]
larian = [i for i in range(len(DV)) if vreg[i] in (1, 2)]
cut_z = max(DV[i].z for i in skirt)
src = sl.SkinSource(body, lambda tri, c: abs(c.x) < 0.30 and Z_BAND[0] < c.z < Z_BAND[1])
raw = [sl.finish(src.weights_at(DV[i])) for i in skirt]
smooth = sl.spatial_smooth([DV[i] for i in skirt], raw, SKIRT_SIGMA)
# In game (1.0.0.1) the skirt parted between the legs from behind in the sneak, "almost like she is wearing shorts": each
# half followed its own thigh right up to the middle. Toward the middle a point now takes the mean of its own weights and
# the same weights for the other leg (L and R swapped), half and half at the centre line, its own alone from MID_X out:
# the cloth between the legs spans them.
def swap(b):
    if "_L_" in b:
        return b.replace("_L_", "_R_")
    if "_R_" in b:
        return b.replace("_R_", "_L_")
    if b.endswith("_L"):
        return b[:-2] + "_R"
    if b.endswith("_R"):
        return b[:-2] + "_L"
    return b


for k, i in enumerate(skirt):
    m = float(np.clip((MID_X - abs(DV[i].x)) / (MID_X - 0.02), 0, 1))
    m = 0.5 * m * m * (3 - 2 * m)
    if m > 0:
        smooth[k] = mix(smooth[k], {swap(b): x for b, x in smooth[k].items()}, m)
kd = KDTree(len(larian))
for k, i in enumerate(larian):
    kd.insert(DV[i], k)
kd.balance()
W = [sl.finish(w) for w in DW]
if BODY != "HUM_F":
    # Larian's own weights for this body: its version of the doublet the dress was cut from, at the nearest point
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / f"reference/game/larian/doublet/{BODY}_CLT_Doublet_Rich_A.gltf"))
    added = [o for o in bpy.data.objects if o not in before]
    lar = max((o for o in added if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    lsrc = sl.SkinSource(lar)
    gaps = []
    for i in larian:
        q, _, _, d = lsrc.tree.find_nearest(DV[i])
        gaps.append(d)
        W[i] = sl.finish(lsrc.weights_at(DV[i]))
    gaps = np.array(gaps) * 1000
    out(f"DO_Dress: Larian's {BODY} doublet weights; the dress lies from it: median {np.median(gaps):.1f} mm, "
        f"95% {np.percentile(gaps, 95):.1f}, largest {gaps.max():.1f}")
    for o in added:
        bpy.data.objects.remove(o, do_unlink=True)
    missing = {b for w in W for b in w} - {b.name for b in rig.data.bones}
    assert not missing, f"bones not in this rig: {missing}"
for k, i in enumerate(skirt):
    _, j, _ = kd.find(Vector((DV[i].x, DV[i].y, cut_z)))
    t = float(np.clip((cut_z - DV[i].z) / EASE, 0, 1))
    t = t * t * (3 - 2 * t)
    W[i] = mix(W[larian[j]], smooth[k], t)
cloth = larian + skirt
kd2 = KDTree(len(cloth))
for k, i in enumerate(cloth):
    kd2.insert(DV[i], k)
kd2.balance()
for i in cord:
    _, j, _ = kd2.find(DV[i])
    W[i] = W[cloth[j]]
sl.bind(dress, rig, W)
hem = [i for i in skirt if DV[i].z < min(DV[k].z for k in skirt) + 0.05]
bones = {}
for i in hem:
    for b, x in W[i].items():
        bones[b] = bones.get(b, 0) + x / len(hem)
out(f"DO_Dress: {len(larian)} points keep Larian's weights, {len(skirt)} skirt points from the skin (smoothed {1000 * SKIRT_SIGMA:.0f} mm), {len(cord)} cord points from their edge")
out("the hem's mean weights:", {b: round(x, 2) for b, x in sorted(bones.items(), key=lambda e: -e[1])[:6]})

# ---- what lies on the dress
dsrc = sl.SkinSource(dress, lambda tri, c: reg[tri.polygon_index].value != 4, W, DV)


def at(p):
    return sl.finish(dsrc.weights_at(p))


for name in ("DO_Belt", "DO_HipStrap"):
    o = bpy.data.objects[name]
    V = sl.world_verts(o)
    w = sl.spatial_smooth(V, [at(p) for p in V], 0.03)
    sl.bind(o, rig, w)
    out(f"{name}: {len(V)} points on the dress's weights under them, smoothed 30 mm")
bands = {n: sl.SkinSource(bpy.data.objects[n]) for n in ("DO_Belt", "DO_HipStrap")}
for name in ("DO_Buckle", "DO_Rings", "DO_Studs", "DO_RingKeepers", "DO_VialL"):
    o = bpy.data.objects[name]
    V = sl.world_verts(o)
    w = [None] * len(V)
    isl = islands(o)
    if name.startswith("DO_Vial"):
        # A vial and its chain are one rigid thing on the strap's weights where its ring hangs, as the ring is. Clean in the
        # walk and the stride; the bulb goes into the dress in six of 22 test poses (pelvis tilt and twist, spine back and
        # twist, sit, kneel: 66-110 crossings), where the strap follows Spine1 and the skirt under the bulb the pelvis.
        # Tried and worse: half the dress's weights under the bulb (the chain's first link through the ring in 15 poses),
        # and a blend stepping link by link down the chain (links through each other in the walk).
        top = max(V, key=lambda p: p.z)
        wc = sl.finish(bands["DO_HipStrap"].weights_at(top))
        sl.bind(o, rig, [wc] * len(V))
        out(f"{name}: one rigid part: {', '.join(f'{k} {v:.2f}' for k, v in sorted(wc.items(), key=lambda kv: -kv[1]))}")
        continue
    for comp in isl:
        c = sum((V[i] for i in comp), Vector()) / len(comp)
        near = min(bands.values(), key=lambda s: (s.tree.find_nearest(c)[0] - c).length)   # the band it is set on
        wc = sl.finish(near.weights_at(c))
        for i in comp:
            w[i] = wc
    sl.bind(o, rig, w)
    out(f"{name}: {len(isl)} rigid part(s), each on its band's weights under its middle")

# ---- the pauldrons: as Larian weights its own shoulder pads (HUM_F_ARM_Bandit_A_Shoulderpads, Astarion's: Scapula and
# Chest by the neck, the upper arm's twist bones over the sleeve, per vertex, not rigid plates): each point takes the
# dress's weights under it, smoothed within its own plate so a plate bends as one sheet
o = bpy.data.objects["DO_Pauldrons"]
V = sl.world_verts(o)
w = [None] * len(V)
raw_p = [at(p) for p in V]
joint = sl.spatial_smooth(V, raw_p, PLATE_SIGMA)         # across the plates too: where two overlap they move as one
n_pl = 0
for comp in islands(o):
    if len(comp) <= 100:                                 # a stud: rigid, its plate's weights under its middle
        c = sum((V[i] for i in comp), Vector()) / len(comp)
        k = min((i for i in range(len(V)) if i not in set(comp)), key=lambda i: (V[i] - c).length)
        for i in comp:
            w[i] = joint[k]
        continue
    for i in comp:
        w[i] = joint[i]
    n_pl += 1
sl.bind(o, rig, w)
tot = {}
for ws in w:
    for b_, x in ws.items():
        tot[b_] = tot.get(b_, 0) + x / len(w)
out(f"DO_Pauldrons: {n_pl} plates on the dress's weights under them (smoothed {1000 * PLATE_SIGMA:.0f} mm); mean", {b_: round(x, 2) for b_, x in sorted(tot.items(), key=lambda e: -e[1])[:6]})
if SAVE:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
