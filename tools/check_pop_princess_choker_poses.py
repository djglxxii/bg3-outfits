"""Pose tests for the skinned Pop Princess Choker and Navel Bar (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      [--python tools/skin_pop_princess_choker.py] --python tools/check_pop_princess_choker_poses.py
      -- [json=<path>] [poses=rest,...] [loops=idle,walk,...] [synthetic=0] [choker=PP_Choker] [bar=PP_NavelBar|none]
         [under=PP_Skirt,...]

choker=HQ_Choker bar=none on reference/game/workbench/harlequin.blend measures the Harlequin choker's band (passed in game,
same weighting method) as the baseline. Places are given at rest: the angle round the neck (0 the throat, 90 the wearer's
left, 180 the nape) and the height.

Deformed in numpy (the game's linear blend skinning), as tools/check_sock_hop_scarf_poses.py does. Per pose, against rest:
- choker_body, choker_head: new triangle crossings of the choker with the drawn body above 1.30 (not the forearms and
  hands) and with head B's neck, jaw and chin (under 1.68), and how far they stand out through it (mm along its normal).
  Closed round the neck, an upper bound: skin beside its inside counts too.
- head_body: the baseline, the bare body through head B's neck in the same pose (mm out of the head): where the two
  meshes part on their own, nothing worn on either can do better.
- choker_gap: the choker's distance off head B's neck (mm, signed along the neck's normal; under 0 is inside): min and
  p50 over the band's vertices. At rest it stands 3-4.5 mm off a typical neck (developer-handbook, 2026-12-03).
- stretch: the choker's edge lengths against rest (p1, p99, max); the largest round the band and up it; where the
  furthest from rest are.
- skin_stretch: head B's own throat skin under the band (z 1.56-1.59, within 40 degrees of the throat): p1 and max, the
  baseline for the band's stretch. front_height: the band's height at the throat against rest.
- bar_skin: each ball's centre off the posed skin (mm, signed), against its rest height: does a ball sink in or lift off.
- bar_<piece>: the bar's nearest distance to each skirt and tee in the same pose (mm), and new crossings with it.
- arms: crossings of either piece with the forearms and hands (the pose's doing, not the weights').
Loops: the game's HUM_F idle, walk, run, sprint and tools/cloth_cover.py's animations, plus a look up, a look around and
the arm-raising casts; long ones are sampled at most 30 times.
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
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import cloth_cover as cc_  # noqa: E402
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
JSON = Path(opts.get("json", ROOT / "projects/pop-princess-choker/review/stage4-poses.json"))
ANIMS = dict(cc_.ANIMS, idle="IDLE_Still_Peace_01", look_up="CUST_LookUpAngry_01_Loop",
             look_around="CUST_Investigating_LookingAround_01", fly_cast="CMBT_Skill_Fly_01_Cast",
             power="CMBT_Skill_Power_01_Attack", ascend="CMBT_Skill_JumpFlight_01_Ascend")
DEFAULT_LOOPS = "idle,walk,run,sprint,sneak,sneak_walk,jump,landing,pick_up,praying,sit_ground,corpse,inspect,flowers," \
                "look_up,look_around,fly_cast,power,ascend"
CHOKER, BAR = opts.get("choker", "PP_Choker"), opts.get("bar", "PP_NavelBar")
BAR = None if BAR == "none" else BAR
UNDER = [n for n in opts.get("under", "PP_Skirt,PP_SkirtCovered,PP_Top,PP_TeeCovered").split(",") if n in bpy.data.objects] if BAR else []
BALLS = {"lower": np.array([0.0, 0.1176, 1.1649]), "upper": np.array([0.0001, 0.1167, 1.1795])}   # [create script's]
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"


def load(o, head=False):
    me = o.data
    me.calc_loop_triangles()
    P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles])
    names = {g.index: g.name for g in o.vertex_groups}
    W = np.zeros((len(P), len(BONES)))
    for v in me.vertices:
        for g in v.groups:
            if names[g.group] in IX and g.weight > 0:
                W[v.index, IX[names[g.group]]] = g.weight
    if head:                                                    # the face's own bones hang under Head_M
        W[:, IX["Head_M"]] += np.maximum(0, 1 - W.sum(1))
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    return dict(P=P, T=T, W=W, C=P[T].mean(1))


for n in [CHOKER] + ([BAR] if BAR else []):
    assert bpy.data.objects[n].vertex_groups, f"{n} has no weights: run tools/skin_pop_princess_choker.py first"
CH = load(bpy.data.objects[CHOKER])
if CHOKER != "PP_Choker":                                      # the band only: the Harlequin choker's region 12
    ob = bpy.data.objects[CHOKER]
    tag = ob.data.attributes.get("HQ_Region")
    if tag is not None:
        keep = np.array([tag.data[t.polygon_index].value == 12 for t in ob.data.loop_triangles])
        CH["T"], CH["C"] = CH["T"][keep], CH["C"][keep]
NB = load(bpy.data.objects[BAR]) if BAR else None
M = {n: load(bpy.data.objects[n]) for n in UNDER}
B = load(body)
FORE = [IX[b] for b in BONES if any(k in b for k in ("Elbow", "Wrist", "Finger", "Thumb", "Cup"))]
fore = B["W"][:, FORE].sum(1)[B["T"]].mean(1) > 0.5
BT_NECK = B["T"][~fore & (B["C"][:, 2] > 1.30)]
BT_BELLY = B["T"][~fore & (np.linalg.norm(B["C"] - BALLS["lower"], axis=1) < 0.08)]
AT = B["T"][fore]
old = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(HEAD))
ho = next(o for o in bpy.data.objects if o not in old and o.name.startswith("HUM_F_NKD_Head_B_Mesh") and "LOD" not in o.name)
H = load(ho, head=True)
H["T"] = H["T"][H["C"][:, 2] < 1.68]                          # the neck, jaw and chin
# The baseline for the band's stretch: head B's own skin under it (the band's height, within 40 degrees of the throat)
_he = np.array([e.vertices[:] for e in ho.data.edges])
_hm = (H["P"][_he][:, :, 2].min(1) > 1.560) & (H["P"][_he][:, :, 2].max(1) < 1.590)
_ha = np.degrees(np.arctan2(H["P"][_he][:, :, 0].mean(1), H["P"][_he][:, :, 1].mean(1)))
HE = _he[_hm & (np.abs(_ha) < 40)]
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False
# The ball centres move with the bar (rigid), so they take its weights
if BAR:
    BW_BAR = NB["W"][0]
    assert np.allclose(NB["W"], BW_BAR), "the navel bar is not rigid"
NECK_CY = float(np.median(CH["P"][:, 1]))

POSES = {"rest": []}
if opts.get("synthetic", "1") == "1":
    POSES.update(sl.standard_poses(rig))
    POSES.update(sl.body_poses(rig))
    POSES.update(sl.upper_poses(rig))
skel = anim_poses.Skeleton("HUM_F")
for tag in opts.get("loops", DEFAULT_LOOPS).split(","):
    if not tag:
        continue
    stem = f"HUM_F_Rig_DFLT_{ANIMS[tag]}.dae"
    path = ROOT / "reference/game/anims" / stem
    an = anim_poses.Animation(path if path.is_file() else cc_.BULK / stem)
    for t in np.arange(0, an.length, max(0.1, an.length / 30)):
        POSES[f"{tag}-{t:.2f}"] = (an, float(t))
if "poses" in opts:
    POSES = {k: v for k, v in POSES.items() if k in opts["poses"].split(",") or k == "rest"}


def mats(v):
    return sl.game_mats(anim_poses.world_deltas(skel, *v), BONES) if isinstance(v, tuple) else sl.bone_mats(rig, v, BONES)


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


def out_of(points, t, reach=0.02):
    """How far points stand out of a piece (mm): along the nearest face's normal."""
    worst = 0.0
    for p in points:
        q, n, _, d = t.find_nearest(Vector(p), reach)
        if q is not None:
            s = (Vector(p) - q).dot(n)
            if s > worst and s > 0.7 * d:
                worst = s
    return round(worst * 1000, 1)


def signed(points, t, reach=0.03):
    out = []
    for p in points:
        q, n, _, d = t.find_nearest(Vector(p), reach)
        out.append(np.nan if q is None else (Vector(p) - q).dot(n))
    return np.array(out)


def angle(c):
    """Round the neck at rest: 0 the throat, 90 the wearer's left (+x), 180 the nape."""
    return round(float(np.degrees(np.arctan2(c[0], c[1] - NECK_CY))) / 30) * 30 % 360


def where(P, ids, top=2):
    cells = {}
    for i in ids:
        c = P[i]
        k = (angle(c), round(float(c[2]) * 100) / 100)
        cells[k] = cells.get(k, 0) + 1
    return [f"{a}deg z{z:.2f}: {n}" for (a, z), n in sorted(cells.items(), key=lambda e: -e[1])[:top]]


CE = np.array([e.vertices[:] for e in bpy.data.objects[CHOKER].data.edges])
used = np.unique(CH["T"])
CE = CE[np.isin(CE, used).all(1)]
_d = CH["P"][CE[:, 0]] - CH["P"][CE[:, 1]]
CE = CE[np.linalg.norm(_d, axis=1) > 0.0005]                  # edge_stretch's min_len, so the masks line up
_d = CH["P"][CE[:, 0]] - CH["P"][CE[:, 1]]
CE_UP = np.abs(_d[:, 2]) > np.linalg.norm(_d[:, :2], axis=1)
rest, results, worst = {}, {}, {}


def note(kind, value, name, low=False):
    w = worst.setdefault(kind, [None, None])
    if w[0] is None or (value < w[0] if low else value > w[0]):
        w[0], w[1] = value, name


for name, v in POSES.items():
    X = mats(v)
    Vc = sl.deform(CH["P"], CH["W"], X)
    Vn = sl.deform(NB["P"], NB["W"], X) if BAR else None
    Vb, Vh = sl.deform(B["P"], B["W"], X), sl.deform(H["P"], H["W"], X)
    Vu = {n: sl.deform(M[n]["P"], M[n]["W"], X) for n in UNDER}
    tc = tree(Vc, CH["T"])
    tn = tree(Vn, NB["T"]) if BAR else None
    th, tbn = tree(Vh, H["T"]), tree(Vb, BT_NECK)
    res = {}
    for label, ts, Vs, Ts in (("choker_body", tbn, Vb, BT_NECK), ("choker_head", th, Vh, H["T"])):
        f = set(tc.overlap(ts))
        if name == "rest":
            rest[label] = f
            if f:
                res["rest_" + label] = len(f)
        else:
            f -= rest[label]
            if f:
                ids = sorted({j for _, j in f})
                mm = out_of([Vs[q] for j in ids for q in Ts[j]] + [Vs[Ts[j]].mean(0) for j in ids], tc)
                res[label] = dict(pairs=len(f), mm=mm, at=where(CH["C"], sorted({i for i, _ in f})))
                note(label + "_mm", mm, name)
    f = set(th.overlap(tbn))                                  # the baseline: the bare body through head B's neck
    if name == "rest":
        rest["head_body"] = f
    else:
        f -= rest["head_body"]
        if f:
            ids = sorted({j for _, j in f})
            mm = out_of([Vb[q] for j in ids for q in BT_NECK[j]] + [Vb[BT_NECK[j]].mean(0) for j in ids], th)
            res["head_body"] = dict(pairs=len(f), mm=mm)
            note("head_body_mm", mm, name)
    g = signed(Vc[used], th) * 1000
    k = int(np.nanargmin(g))
    res["choker_gap"] = [round(float(np.nanmin(g)), 1), round(float(np.nanmedian(g)), 1)]
    res["gap_at"] = f"{angle(CH['P'][used[k]])}deg z{CH['P'][used[k]][2]:.3f}"
    if name != "rest":
        inside = g < -1.0
        if inside.any():
            res["gap_under_1mm_at"] = where(CH["P"][used], np.flatnonzero(inside), 3)
    note("choker_gap_min", float(g.min()), name, low=True)
    sr = sl.edge_stretch(CH["P"], Vc, CE, min_len=0.0005, over=1.3, under=0.75)
    res["stretch"] = [sr["p1"], sr["p99"], sr["max"]]
    r = sr["ratio"]                                           # round the band (horizontal edges) and up it (vertical)
    res["stretch_round_up"] = [round(float(r[~CE_UP].max()), 2), round(float(r[CE_UP].max()), 2)]
    note("stretch_round", float(r[~CE_UP].max()), name)
    note("stretch_up", float(r[CE_UP].max()), name)
    if "worst" in sr:
        res["stretch_at"] = where(sr["worst"], range(len(sr["worst"])), 3)
    note("stretch_max", sr["max"], name)
    note("squash_min", sr["min"], name, low=True)
    hs = sl.edge_stretch(H["P"], Vh, HE, min_len=0.0005)        # head B's throat skin under the band
    res["skin_stretch"] = [hs["p1"], hs["max"]]
    note("skin_stretch_max", hs["max"], name)
    front = CH["P"][used][:, 1] > CH["P"][used][:, 1].max() - 0.004
    top = used[front][np.argmax(CH["P"][used][front][:, 2])]
    bot = used[front][np.argmin(CH["P"][used][front][:, 2])]
    res["front_height"] = round(float(np.linalg.norm(Vc[top] - Vc[bot]) / np.linalg.norm(CH["P"][top] - CH["P"][bot])), 2)
    note("front_height", res["front_height"], name)
    tb = tree(Vb, BT_BELLY)
    for ball, c in (BALLS.items() if BAR else ()):                             # each ball's centre off the posed skin
        cp = sl.deform(c[None], BW_BAR[None], X)[0]
        s = float(signed([cp], tb, reach=0.02)[0] * 1000)
        if name == "rest":
            rest["ball_" + ball] = s
        res[f"ball_{ball}"] = round(s, 2)
        d = s - rest["ball_" + ball]
        note(f"ball_{ball}_sink", d, name, low=True)
        note(f"ball_{ball}_lift", d, name)
    for n in UNDER:                                           # the bar against the skirts and tees
        tu = tree(Vu[n], M[n]["T"])
        d = min(tu.find_nearest(Vector(p))[3] for p in Vn) * 1000
        res["bar_" + n] = round(d, 1)
        note("bar_" + n + "_min", d, name, low=True)
        f = set(tn.overlap(tu))
        if name == "rest":
            rest["x_" + n] = f
        else:
            f -= rest["x_" + n]
            if f:
                res["bar_x_" + n] = len(f)
                note("bar_x_" + n, len(f), name)
    ta = tree(Vb, AT)
    arms = {k: len(t.overlap(ta)) for k, t in (("choker", tc), ("bar", tn)) if t is not None}
    arms = {k: c for k, c in arms.items() if c}
    if arms:
        res["arms"] = arms
    results[name] = res
    print("OUT", name, json.dumps(res))

summary = {k: [round(v, 2), p] for k, (v, p) in worst.items()}
print("OUT poses", len(POSES))
print("OUT worst per check (value, pose):", json.dumps(summary))
print("OUT rest", json.dumps(results["rest"]))
JSON.write_text(json.dumps(dict(summary=summary, n_poses=len(POSES), rest=results["rest"], results=results), indent=1) + "\n",
                encoding="utf-8")
