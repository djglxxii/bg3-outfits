"""Hello Owlie stage 4: weights for all three items, each piece by what it is (after tools/skin_mosh_pit.py).

- on the skin: the shorts (the body's weights at the nearest allowed skin, evened over 8 mm); the crop top
  (skinlib.fitted_top_weights); the jacket (the body's weights at the nearest skin, evened over 15 mm; no head or
  neck bones anywhere, so the collar stays with the shoulders when the head turns);
- on another piece: belt, loops, eyelets, yoke, pockets, fly, rip threads and their backing read the shorts; the
  fringe goes from the shorts to the leg; the chest patch reads the top; the zip and the back patch read the jacket;
- a band round a limb moves as one ring: the thigh bands;
- a strap held at both ends: each garter strap goes from the belt's weights at its top to the thigh band's at its
  foot, by height, so it stays a straight line between the two when the leg moves;
- rigid, one weight set each: the belt buckle; the garter's ring, hearts and sliders (the strap's weights at their
  own height); the O-ring, rivets, adjuster, small ring and charm (the thigh band's); each pom-pom;
- closed footwear: upper, sole, fur, cord, patch and pom-poms share skinlib.FootwearWeights, so the boot moves as one.

Then each item is tested for crossings in check_garment's eight poses, and the garter straps' stretch is measured.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/skin_hello_owlie.py -- [--items=top,jacket,boots] [--save] [--no-poses]
"""
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
ITEMS = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--items=")), "top,jacket,boots").split(",")
T0 = time.time()
MM, H0 = 0.001, 0.0068
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BW, BV = sl.vertex_weights(body), sl.world_verts(body)
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
ob_ = lambda n: bpy.data.objects[n]
report = {}
ARM = ("Shoulder", "Elbow", "Wrist", "Finger")


def share(i, keys, side=None):
    return sum(x for b, x in BW[i].items() if any(k in b for k in keys) and (side is None or b.endswith(side) or side + "_" in b))


def components(obj):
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


def rigid_each(obj, fn):
    """One weight set per connected part: fn(centre) gives it."""
    groups, V = components(obj)
    w = [None] * len(V)
    for g in groups:
        wc = sl.finish(fn(sum((V[i] for i in g), Vector()) / len(g)))
        for i in g:
            w[i] = dict(wc)
    return w, len(groups)


done = {}


def bind(name, weights):
    sl.bind(ob_(name), rig, weights)
    done[name] = sl.summary(ob_(name), weights)


def ring_at(p, s, src):
    """A band round the thigh: the skin's weights where the ray from the thigh's axis through p lands, that leg only."""
    a, b = J("Hip" + s), J("Knee" + s)
    ab = b - a
    t = max(-0.3, min(1.3, (p - a).dot(ab) / ab.dot(ab)))
    foot = a + ab * t
    hit = src.tree.ray_cast(foot, (p - foot).normalized(), 0.3)
    w = sl.interp(hit[0], src.tris[hit[2]], src.verts, src.weights) if hit[0] is not None else src.weights_at(p)
    other = "_R" if s == "_L" else "_L"
    return {k: v for k, v in w.items() if not (k.endswith(other) or other + "_" in k)}


# ---- item 1: top, shorts, belt, garters ---------------------------------------------------------------------------
if "top" in ITEMS:
    torso = sl.SkinSource(body, lambda t, c: max(share(i, ARM) for i in t.vertices) < 0.3 and c.z < 1.30, BW, BV)
    cut = ob_("HO_Cutoffs")
    pts = sl.world_verts(cut)
    w_cut = [sl.finish(torso.weights_at(p)) for p in pts]
    w_cut = [sl.finish(w) for w in sl.spatial_smooth(pts, w_cut, 0.008)]
    bind("HO_Cutoffs", w_cut)
    shorts_src = sl.SkinSource(cut, weights=w_cut)
    for n in ("HO_Belt", "HO_Loops", "HO_Eyelets", "HO_Yoke", "HO_BackPockets", "HO_PocketEdges", "HO_CoinPocket", "HO_Fly", "HO_RipThreads",
              "HO_PocketBags"):
        if n in bpy.data.objects:                                # no rip threads since the openings are hearts
            bind(n, from_surface(ob_(n), shorts_src))
    leg = {s: sl.SkinSource(body, lambda t, c, s=s: (c.x > 0) == (s == "_L") and 0.45 < c.z < 1.05 and max(share(i, ARM) for i in t.vertices) < 0.2, BW, BV)
           for s in ("_L", "_R")}
    side_of = lambda c: "_L" if c.x > 0 else "_R"
    w = []
    for p in sl.world_verts(ob_("HO_Fringe")):
        d = shorts_src.tree.find_nearest(p)[3]
        k = sl.smooth((d - 0.006) / 0.012)
        acc = {}
        sl.add(acc, shorts_src.weights_at(p), 1 - k)
        if k > 0:
            sl.add(acc, leg[side_of(p)].weights_at(p), k)
        w.append(sl.finish(acc))
    bind("HO_Fringe", w)
    w, _ = rigid_each(ob_("HO_Buckle"), shorts_src.weights_at)
    bind("HO_Buckle", w)
    top = ob_("HO_CropTop")
    w_top = sl.fitted_top_weights(top, body, "HO_Region", panel_tags=(40,), trims="surface")
    bind("HO_CropTop", w_top)
    top_src = sl.SkinSource(top, weights=w_top)
    bind("HO_Mascot", from_surface(ob_("HO_Mascot"), top_src))
    # the garters
    g = ob_("HO_Garters")
    GV = sl.world_verts(g)
    tag = [a.value for a in g.data.attributes["HO_Region"].data]
    vtag = {}
    for poly in g.data.polygons:
        for vi in poly.vertices:
            vtag[vi] = tag[poly.index]
    ends = {}
    for s in ("_L", "_R"):
        strap = [GV[i] for i in range(len(GV)) if vtag.get(i) == 40 and side_of(GV[i]) == s]
        top_p, bot_p = max(strap, key=lambda q: q.z), min(strap, key=lambda q: q.z)
        ends[s] = (top_p.z, bot_p.z, sl.finish(shorts_src.weights_at(top_p)), sl.finish(ring_at(bot_p, s, leg[s])))

    STRAP = next((a_.split("=", 1)[1] for a_ in ARGS if a_.startswith("--strap=")), "under")

    def strap_w(p):
        """The strap's weights at p. --strap=line: the belt's at its top and the thigh band's at its foot, by height
        (a straight line between the two; in a deep bend it cuts through the hip). --strap=under (the default): what
        lies under it there, the shorts above their hem and the leg below, eased over 3 cm across the hem, so it
        folds at the hip as the leg does and lies on the thigh."""
        s_ = side_of(p)
        zt, zb, wt, wb = ends[s_]
        acc = {}
        if STRAP == "line":
            t = min(1.0, max(0.0, (zt - p.z) / (zt - zb)))
            sl.add(acc, wt, 1 - t)
            sl.add(acc, wb, t)
            return acc
        q = Vector((p.x, p.y, p.z))
        d = shorts_src.tree.find_nearest(q)[3]
        k = sl.smooth((d - 0.012) / 0.030)                           # 0 on the shorts, 1 well below them
        sl.add(acc, shorts_src.weights_at(q), 1 - k)
        if k > 0:
            sl.add(acc, ring_at(q, s_, leg[s_]), k)
        return acc

    w = []
    for i, p in enumerate(GV):
        w.append(sl.finish(strap_w(p) if vtag.get(i) == 40 else ring_at(p, side_of(p), leg[side_of(p)])))
    bind("HO_Garters", w)

    def hardware(c):
        zt, zb, wt, wb = ends[side_of(c)]
        return strap_w(c) if c.z > zb + 0.012 else wb                 # on the strap, or at the thigh band and below it

    for n in ("HO_GarterMetal", "HO_Hearts"):
        w, k = rigid_each(ob_(n), hardware)
        bind(n, w)
        report[f"{n}_rigid_parts"] = k
    report["garter_strap_ends"] = {s: dict(top_cm=round((v[0] + H0) * 100, 1), foot_cm=round((v[1] + H0) * 100, 1),
                                           top=dict(sorted(v[2].items(), key=lambda kv: -kv[1])[:3]), foot=dict(sorted(v[3].items(), key=lambda kv: -kv[1])[:3]))
                                   for s, v in ends.items()}

# ---- item 2: the jacket ------------------------------------------------------------------------------------------
if "jacket" in ITEMS:
    whole = sl.SkinSource(body, None, BW, BV) if True else None
    jk = ob_("HO_Jacket")
    pts = sl.world_verts(jk)
    no_head = lambda w_: {k: v for k, v in w_.items() if not any(h in k for h in ("Head", "Neck", "Jaw", "Eye"))} or w_
    w_j = [sl.finish(no_head(whole.weights_at(p))) for p in pts]
    # The MD jacket is evened over 50 mm, not 15: crossings with the arms forward (check_garment's pose) fell 4,296
    # (15 mm), 1,611 (30), 690 (50), 911 (70); arms raised 6-20; the other six poses none. Keeping the body panels on
    # the torso's bones made it worse (3,795 at 30 mm, 1,304 at 50): their fold is at the armhole seam (2026-11-30).
    md_ = jk.data.attributes.get("HO_MDPiece") is not None
    JK_SIGMA = float(next((a.split("=", 1)[1] for a in ARGS if a.startswith("--jk-sigma=")), "0.05" if md_ else "0.015"))
    JK_TORSO = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--jk-torso=")), "0") == "1"
    if JK_TORSO and jk.data.attributes.get("HO_MDPiece") is not None:
        # --jk-torso=1 (a trial, not the default): every vertex of the fronts, back and bands follows the torso only;
        # the sleeves and cuffs keep the arm, and the smoothing below joins the two across the armhole seam.
        pieces_ = json.loads(jk["md_pieces"])
        on_body = [False] * len(jk.data.vertices)
        on_arm = [False] * len(jk.data.vertices)
        mdp = jk.data.attributes["HO_MDPiece"].data
        for poly in jk.data.polygons:
            arm_ = pieces_[mdp[poly.index].value].startswith(("Sleeve", "Cuff"))
            for v_ in poly.vertices:
                (on_arm if arm_ else on_body)[v_] = True
        torso = lambda w_: {k: v for k, v in w_.items() if not any(a in k for a in ARM)} or w_
        w_j = [sl.finish(torso(w_)) if on_body[i] and not on_arm[i] else w_ for i, w_ in enumerate(w_j)]
        report["jacket_torso_only_vertices"] = sum(1 for i in range(len(w_j)) if on_body[i] and not on_arm[i])
    w_j = [sl.finish(w_) for w_ in sl.spatial_smooth(pts, w_j, JK_SIGMA)]
    bind("HO_Jacket", w_j)
    j_src = sl.SkinSource(jk, weights=w_j)
    for n in ("HO_JacketMascot", "HO_Zip", "HO_JacketFur"):
        if n in bpy.data.collections["HO_Jacket"].objects:        # the MD jacket's first build has no fur (2026-11-30)
            bind(n, from_surface(ob_(n), j_src))

# ---- item 3: the boots -------------------------------------------------------------------------------------------
if "boots" in ITEMS:
    FW = sl.FootwearWeights(rig)
    for n in ("HO_BootUpper", "HO_BootSole", "HO_BootFur", "HO_BootCord", "HO_BootMascot"):
        bind(n, [sl.finish(FW(p)) for p in sl.world_verts(ob_(n))])
    w, k = rigid_each(ob_("HO_PomPoms"), FW)
    bind("HO_PomPoms", w)
    report["pom_poms_rigid_parts"] = k

report["bound"] = {n: s for n, s in done.items()}
# ---- poses: crossings against each item's own rest count ----------------------------------------------------------
if "--no-poses" not in ARGS:
    poses = sl.standard_poses(rig)
    sets = dict(top=[o.name for o in bpy.data.collections["HO_Top"].objects], jacket=[o.name for o in bpy.data.collections["HO_Jacket"].objects],
                boots=[o.name for o in bpy.data.collections["HO_Boots"].objects])
    for item in ITEMS:
        res = sl.pose_crossings(rig, [ob_(n) for n in sets[item]], poses)
        tot = {p: sum(r.get("self", {}).values()) + sum(r.get("pairs", {}).values()) for p, r in res.items()}
        worst = max(tot, key=tot.get) if tot else None
        report[f"pose_crossings_{item}"] = dict(total_by_pose=tot, worst=worst, worst_detail=res.get(worst) if worst else None)
report["seconds"] = round(time.time() - T0, 1)
out = ROOT / "projects/hello-owlie/review"
out.mkdir(parents=True, exist_ok=True)
(out / "stage4-weights.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {json.dumps(v, default=str)[:900]}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
