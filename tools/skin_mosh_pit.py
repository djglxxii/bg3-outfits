"""Mosh Pit stage 4 (rebuilt 2026-11-29): weights for all three items, each piece by what it is.

Sorted as references/skinning.md sorts them ("Sort every piece into one kind"):
- on the skin: the shorts (the body's weights at the nearest allowed skin, evened over 8 mm so the body's facets
  don't show); the crop top (skinlib.fitted_top_weights, its turned edge a trim read from its surface); the glove
  (the body's own right arm, which it was cut from);
- on another piece: belt, loops, yoke, pockets, pocket edges, coin pocket, fly, rip threads, pocket bags and fringe
  read the shorts where each point lies; the top's thread pieces read the top;
- a band round a limb moves as one ring: thigh bands, the crossed wrap, the forearm strap, the wound strips and
  the bracelets take the skin's weights where a ray from the limb's axis through each point lands, on that limb's
  own bones;
- rigid, one weight set each: the belt buckle, each emblem, each bangle, the arm buckle, each boot buckle, read
  under its centre;
- closed footwear: the boot's upper, sole and straps share one function of position (skinlib.FootwearWeights with
  its defaults, the Aerobics sneakers', which passed in game), so the boot moves as one.

Then each item is tested for crossings in check_garment's eight poses against its own rest count.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/skin_mosh_pit.py -- [--items=top,wraps,boots] [--save] [--no-poses]
  blender.cmd --background reference/game/workbench/mosh-pit-fs.blend ... -- --body=HUM_FS   (a refitted body:
      tools/refit_mosh_pit.py; the weights are read from that body's own skin and bones)
"""
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
ITEMS = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--items=")), "top,wraps,boots").split(",")
T0 = time.time()
MM = 0.001
BODY = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--body=")), "HUM_F")
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BW, BV = sl.vertex_weights(body), sl.world_verts(body)
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
ob_ = lambda n: bpy.data.objects[n]
report = {}
ARM = ("Shoulder", "Elbow", "Wrist", "Finger")
# Heights that bound the skin each piece reads. Body Type 1 keeps its numbers; another body takes them from its own
# joints, at the same places: the torso stops under the armpit, a thigh runs from 11 cm under the knee joint to
# 3.5 cm over the hip joint (Body Type 1: knee 0.563, hip 1.015).
if BODY == "HUM_F":
    TORSO_TOP, LEG_LO, LEG_HI = 1.30, 0.45, 1.05
else:
    TORSO_TOP = 1.30 * max(v.z for v in BV) / 1.573
    LEG_LO, LEG_HI = J("Knee_L").z - 0.113, J("Hip_L").z + 0.035


def share(i, keys, side=None):
    return sum(x for b, x in BW[i].items() if any(k in b for k in keys) and (side is None or b.endswith(side) or side + "_" in b))


def components(obj):
    """Vertex index lists of the connected parts of a mesh (points at one place count as joined)."""
    me = obj.data
    V = sl.world_verts(obj)
    root = list(range(len(V)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    seen = {}
    for i, p in enumerate(V):
        k = (round(p.x, 5), round(p.y, 5), round(p.z, 5))
        if k in seen:
            root[find(i)] = find(seen[k])
        seen.setdefault(k, i)
    for e in me.edges:
        root[find(e.vertices[0])] = find(e.vertices[1])
    groups = {}
    for i in range(len(V)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values()), V


def from_surface(obj, src):
    return [sl.finish(src.weights_at(p)) for p in sl.world_verts(obj)]


def rigid_each(obj, src):
    """One weight set per connected part, read from src under the part's centre."""
    groups, V = components(obj)
    w = [None] * len(V)
    for g in groups:
        c = sum((V[i] for i in g), Vector()) / len(g)
        wc = sl.finish(src.weights_at(c))
        for i in g:
            w[i] = dict(wc)
    return w, len(groups)


def ring_weights(obj, a, b, src, allow):
    """A band round a limb: each point reads the skin where the ray from the limb's axis through it lands."""
    out = []
    ab = b - a
    for p in sl.world_verts(obj):
        t = max(-0.3, min(1.3, (p - a).dot(ab) / ab.dot(ab)))
        foot = a + ab * t
        d = (p - foot).normalized()
        hit = src.tree.ray_cast(foot, d, 0.3)
        if hit[0] is None:
            w = src.weights_at(p)
        else:
            w = sl.interp(hit[0], src.tris[hit[2]], src.verts, src.weights)
        w = {k: v for k, v in w.items() if allow(k)}
        out.append(sl.finish(w))
    return out


done = {}


def bind(name, weights):
    sl.bind(ob_(name), rig, weights)
    done[name] = sl.summary(ob_(name), weights)


# ---- item 1: the top and the shorts ----------------------------------------------------------------------------
if "top" in ITEMS:
    torso = sl.SkinSource(body, lambda t, c: max(share(i, ARM) for i in t.vertices) < 0.3 and c.z < TORSO_TOP, BW, BV)
    cut = ob_("MP_Cutoffs")
    pts = sl.world_verts(cut)
    w_cut = [sl.finish(torso.weights_at(p)) for p in pts]
    w_cut = [sl.finish(w) for w in sl.spatial_smooth(pts, w_cut, 0.008)]
    bind("MP_Cutoffs", w_cut)
    shorts_src = sl.SkinSource(cut, weights=w_cut)
    for n in ("MP_Belt", "MP_Loops", "MP_Yoke", "MP_BackPockets", "MP_PocketEdges", "MP_CoinPocket", "MP_Fly", "MP_RipThreads"):
        bind(n, from_surface(ob_(n), shorts_src))
    # What hangs below the shorts follows the leg it hangs against: within 6 mm of the shorts a point reads the shorts,
    # from 18 mm it reads that leg's skin, a smooth step between (skinning.md, "Blend between kinds by distance").
    # Read from the shorts alone, the pocket bags stayed with the pelvis and crossed 941 times in the sit pose.
    thigh_src = {s: sl.SkinSource(body, lambda t, c, s=s: (c.x > 0) == s and LEG_LO < c.z < LEG_HI and max(share(i, ARM) for i in t.vertices) < 0.2, BW, BV)
                 for s in (True, False)}
    for n in ("MP_PocketBags", "MP_Fringe"):
        w = []
        for p in sl.world_verts(ob_(n)):
            d = shorts_src.tree.find_nearest(p)[3]
            k = sl.smooth((d - 0.006) / 0.012)
            acc = {}
            sl.add(acc, shorts_src.weights_at(p), 1 - k)
            if k > 0:
                sl.add(acc, thigh_src[p.x > 0].weights_at(p), k)
            w.append(sl.finish(acc))
        bind(n, w)
    w, n_ = rigid_each(ob_("MP_Buckle"), shorts_src)
    bind("MP_Buckle", w)
    top = ob_("MP_CropTop")
    w_top = sl.fitted_top_weights(top, body, "MP_Region", panel_tags=(40,), trims="surface")
    bind("MP_CropTop", w_top)
    top_src = sl.SkinSource(top, weights=w_top)
    bind("MP_TopThreads", from_surface(ob_("MP_TopThreads"), top_src))
    w, n_ = rigid_each(ob_("MP_Emblems"), top_src)
    bind("MP_Emblems", w)
    report["emblems_rigid_parts"] = n_

# ---- item 2: bands, wraps, bracelets, the glove ------------------------------------------------------------------
if "wraps" in ITEMS:
    side_of = lambda c: "_L" if c.x > 0 else "_R"
    leg = {s: sl.SkinSource(body, lambda t, c, s=s: (c.x > 0) == (s == "_L") and LEG_LO < c.z < LEG_HI and max(share(i, ARM) for i in t.vertices) < 0.2, BW, BV)
           for s in ("_L", "_R")}
    arm = {s: sl.SkinSource(body, lambda t, c, s=s: min(share(i, ARM, s) for i in t.vertices) > 0.5, BW, BV) for s in ("_L", "_R")}
    not_other = lambda s: (lambda k: not (k.endswith("_R" if s == "_L" else "_L") or ("_R_" if s == "_L" else "_L_") in k))
    arm_only = lambda s: (lambda k: any(a_ in k for a_ in ARM) and (k.endswith(s) or s + "_" in k))

    def by_side(name, fn):
        """Weights for a piece whose parts are on both sides: each connected part by its own side."""
        groups, V = components(ob_(name))
        w = [None] * len(V)
        for g in groups:
            s = side_of(sum((V[i] for i in g), Vector()) / len(g))
            part = fn(s, [V[i] for i in g])
            for i, wi in zip(g, part):
                w[i] = wi
        return w

    def ring_part(s, pts, a, b, src, allow):
        out = []
        ab = b - a
        for p in pts:
            t = max(-0.3, min(1.3, (p - a).dot(ab) / ab.dot(ab)))
            foot = a + ab * t
            hit = src.tree.ray_cast(foot, (p - foot).normalized(), 0.3)
            w = sl.interp(hit[0], src.tris[hit[2]], src.verts, src.weights) if hit[0] is not None else src.weights_at(p)
            out.append(sl.finish({k: v for k, v in w.items() if allow(k)}))
        return out

    thigh = lambda s, pts: ring_part(s, pts, J("Hip" + s), J("Knee" + s), leg[s], not_other(s))
    bind("MP_ThighTapes", by_side("MP_ThighTapes", thigh))
    bind("MP_CrossWrap", by_side("MP_CrossWrap", thigh))
    fore = lambda s, pts: ring_part(s, pts, J("Elbow" + s), J("Wrist" + s), arm[s], arm_only(s))

    def whole_arm(s, pts):                                       # the wound strips cross the elbow: the nearer of the two bones' axes
        out = []
        sh, el, wr = J("Shoulder" + s), J("Elbow" + s), J("Wrist" + s)
        for p in pts:
            a, b = (sh, el) if (p - el).dot(el - sh) < 0 else (el, wr)
            out += ring_part(s, [p], a, b, arm[s], arm_only(s))
        return out

    bind("MP_ArmStrap", by_side("MP_ArmStrap", fore))
    bind("MP_ArmWrapDark", by_side("MP_ArmWrapDark", whole_arm))
    bind("MP_ArmWrapLight", by_side("MP_ArmWrapLight", whole_arm))
    bind("MP_Bracelets", by_side("MP_Bracelets", fore))
    for n in ("MP_Bangles", "MP_ArmBuckle"):                     # rigid: one set each, on the forearm's own bones
        groups, V = components(ob_(n))
        w = [None] * len(V)
        for g in groups:
            c = sum((V[i] for i in g), Vector()) / len(g)
            s = side_of(c)
            wc = fore(s, [c])[0]
            for i in g:
                w[i] = dict(wc)
        bind(n, w)
    glove = ob_("MP_Glove")
    bind("MP_Glove", [sl.finish({k: v for k, v in arm["_R"].weights_at(p).items() if arm_only("_R")(k)}) for p in sl.world_verts(glove)])

# ---- item 3: the boots -----------------------------------------------------------------------------------------
if "boots" in ITEMS:
    FW = sl.FootwearWeights(rig)
    for n in ("MP_BootUpper", "MP_BootSole", "MP_BootStraps"):
        bind(n, [sl.finish(FW(p)) for p in sl.world_verts(ob_(n))])
    groups, V = components(ob_("MP_BootBuckles"))
    w = [None] * len(V)
    for g in groups:
        wc = sl.finish(FW(sum((V[i] for i in g), Vector()) / len(g)))
        for i in g:
            w[i] = dict(wc)
    bind("MP_BootBuckles", w)
    report["boot_buckles_rigid_parts"] = len(groups)

report["bound"] = {n: s for n, s in done.items()}
# ---- poses: crossings against each item's own rest count ----------------------------------------------------------
if "--no-poses" not in ARGS:
    poses = sl.standard_poses(rig)
    sets = dict(top=[o.name for o in bpy.data.collections["MP_Top"].objects], wraps=[o.name for o in bpy.data.collections["MP_Wraps"].objects],
                boots=[o.name for o in bpy.data.collections["MP_Boots"].objects])
    for item in ITEMS:
        res = sl.pose_crossings(rig, [ob_(n) for n in sets[item]], poses)
        tot = {p: sum(r.get("self", {}).values()) + sum(r.get("pairs", {}).values()) for p, r in res.items()}
        worst = max(tot, key=tot.get) if tot else None
        report[f"pose_crossings_{item}"] = dict(total_by_pose=tot, worst=worst, worst_detail=res.get(worst) if worst else None)
report["seconds"] = round(time.time() - T0, 1)
out = ROOT / "projects/mosh-pit/review"
out.mkdir(parents=True, exist_ok=True)
(out / ("stage4-weights.json" if BODY == "HUM_F" else f"stage4-weights-{BODY.lower()}.json")).write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {json.dumps(v, default=str)[:900]}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
