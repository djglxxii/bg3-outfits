"""Crosswind Outfit, stage 4: skin weights for the suit top's bodysuit and stand collar (HUM_F).

Run after tools/create_crosswind_bodysuit.py and tools/create_crosswind_collar.py, which rebuild their pieces and so
drop the weights:

  blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/skin_crosswind_bodysuit.py -- [--save] [--collar-sigma=6]

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib; tools/skin_harlequin_motley.py is the
model for the body (that bodysuit passed in game). Kinds:
- CW_SuitTop lies on the skin and copies the body's weights at the nearest allowed skin point: never a triangle the
  arm bones mostly move. Its turned edges (rim 3, facing 4) copy its own shell (1, 2). Where the shell bridges the seat
  cleft and the crotch its weights are smoothed (Harlequin's "seat" zone).
- CW_SuitCollar stands on the bodysuit and up the neck: its foot takes the bodysuit's weights where it is sewn on; its
  top takes the neck's skin (the body above 1.40 and head B's neck), the face bones folded into Head_M (the throat
  moves with the head: skinning.md, "fold its face bones into Head_M", the Pop Princess choker, passed in game); the
  two blend by the row's height up the stand (smoothstep), averaged over COLLAR_SIGMA so the band moves as one; the
  lining takes the outer layer's weights row for row (a stacked layer shares one weight field).
Each vertex keeps at most four influences, normalized (skinlib.finish). Numbers without a source are [mine].
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
RIG, BODY = "Armature", "HUM_F_NKD_Body_A_Mesh"
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"
ARM_BONES = ("Shoulder", "Elbow", "Wrist", "Finger")
LIMB = ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Cup")
COLLAR_SIGMA = float(OPT.get("collar-sigma", 6.0)) * 0.001     # skinning.md: a neck band averaged over about 6 mm
NA, NR = 96, 14                                                # create_crosswind_collar.py: columns, stand rows
FOOT_ROWS = 1                                                  # rows 0-1: the foot, on the bodysuit [mine]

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
    print("OUT", name, str(info[name])[:300])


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
    tag = obj.data.attributes["CW_Region"]
    out = set()
    for poly, t in zip(obj.data.polygons, tag.data):
        if t.value in tags:
            out |= set(poly.vertices)
    return out


# ---- the bodysuit: the body's weights, the seat and crotch smoothed, the turned edges on the shell's
suit = bpy.data.objects["CW_SuitTop"]
V = sl.world_verts(suit)
w = [sl.finish(SKIN.weights_at(p)) for p in V]
w = smooth_weights(suit, w, lambda p: p.z < 1.03 and p.y < -0.012, 10, 0.5)
shell, tag = region_verts(suit, {1, 2}), suit.data.attributes["CW_Region"]
trim = region_verts(suit, {3, 4}) - shell
src = sl.SkinSource(suit, keep=lambda t, c: tag.data[t.polygon_index].value in (1, 2), weights=w, verts=V)
for i in trim:
    w[i] = sl.finish(src.weights_at(V[i]))
print(f"OUT CW_SuitTop: {len(trim)} trim vertices follow the shell")
bind("CW_SuitTop", w)

# ---- the neck's skin: the body above 1.40 (no arm) and head B's neck, face bones folded into Head_M
old = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(HEAD))
new = [o for o in bpy.data.objects if o not in old]
ho = next(o for o in new if o.name.startswith("HUM_F_NKD_Head_B_Mesh") and "LOD" not in o.name)
HWraw, HVv = sl.vertex_weights(ho), sl.world_verts(ho)
HWd = []
for q in HWraw:
    d = {b: x for b, x in q.items() if b in RIGB}
    face = sum(x for b, x in q.items() if b not in RIGB)
    if face > 0:
        d["Head_M"] = d.get("Head_M", 0.0) + face
    HWd.append(sl.finish(d) if d else {"Head_M": 1.0})
ho.data.calc_loop_triangles()
head_tris = [tuple(t.vertices) for t in ho.data.loop_triangles if sum((HVv[i] for i in t.vertices), Vector()).z / 3 < 1.63]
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


# ---- the collar: foot on the bodysuit, top on the neck, blended up the stand; the lining row for row
col = bpy.data.objects["CW_SuitCollar"]
CV = sl.world_verts(col)
NROW = len(CV) // (2 * NA)
suit_src = sl.SkinSource(suit, weights=results["CW_SuitTop"], verts=sl.world_verts(suit))
outer = [2 * (i * NA + j) for i in range(NROW) for j in range(NA)]       # vertex order: (outer, lining) per (row, col)
cw = [None] * len(CV)
for k in outer:
    i = (k // 2) // NA
    s = min(1.0, i / (NR - 1))
    f = s * s * (3 - 2 * s)
    wf = suit_src.weights_at(CV[k])
    wn = neck_at(CV[k])
    cw[k] = sl.finish(sl.add(sl.add({}, wf, 1.0 - f), wn, f))
OP = [CV[k] for k in outer]
OW = sl.spatial_smooth(OP, [cw[k] for k in outer], COLLAR_SIGMA)
for k, wk in zip(outer, OW):
    i = (k // 2) // NA
    if i <= FOOT_ROWS:          # the sewn foot keeps the bodysuit's own weights, unsmoothed (the bodysuit came through
        wk = suit_src.weights_at(CV[k])   # it over the back of the shoulder in the elf's idle when smoothed)
    cw[k] = sl.finish(wk)
    cw[k + 1] = dict(cw[k])
bind("CW_SuitCollar", cw)
top = {}
for j in range(NA):
    sl.add(top, cw[2 * ((NROW - 1) * NA + j)], 1.0 / NA)
foot = {}
for j in range(NA):
    sl.add(foot, cw[2 * j], 1.0 / NA)
print("OUT collar top (mean)", {b: round(x, 3) for b, x in sorted(top.items(), key=lambda e: -e[1])[:6]})
print("OUT collar foot (mean)", {b: round(x, 3) for b, x in sorted(foot.items(), key=lambda e: -e[1])[:6]})
for o in new:                                               # the head was only read
    bpy.data.objects.remove(o, do_unlink=True)

(ROOT / "projects/crosswind-clothes/review/stage4-bodysuit-skin.json").write_text(
    json.dumps({k: str(v) for k, v in info.items()}, indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
