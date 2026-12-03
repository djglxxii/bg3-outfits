"""Pose tests for the skinned Dragon Officer knee boots (stage 4); a fork of check_harlequin_boots_poses.py. Never saves.

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      [--python tools/skin_dragon_officer_boots.py] --python tools/check_dragon_officer_boots_poses.py
      -- json=<path> [loops=idle,walk,...] [step=0.1] [synthetic=1] [body=HUM_FS]

body=<BODY> runs on a refitted workbench (dragon-officer-fs.blend): that body's own loops where it has them (idle, walk, run,
sprint), Body Type 1's otherwise, played on its own skeleton, as the game falls back to them.

Deformed in numpy (the game's linear blend skinning) on the exporter's triangles. Per pose, against rest:
- one_foot: new crossings within a piece or between two pieces (the shoe's, the sock and the leg piece under them) on the
  same foot: a fault of the weights;
- feet: new crossings between the left foot's pieces and the right's: the pose putting one foot against the other;
- body: new crossings of each piece with the body that stays drawn (all but the masked feet, shins and knees), and the hidden
  vanilla feet's own new crossings with it in the same pose (the baseline: a heel into a thigh when she kneels is the pose's);
- floor: per side, the sole's lowest point and the vanilla foot's, z in the animation's frame (its floor at 0).
Then, per loop, the frames where the vanilla foot stands on the floor (its lowest point under FLOOR_TOUCH), and how far the
sole is under (sinks) or over (floats) the floor there.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import cloth_cover as cc  # noqa: E402
import skinlib as sk  # noqa: E402
import meshlib as ml  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
DEFAULT_LOOPS = "idle,walk,run,sprint,sneak,sneak_walk,jump,landing,fall,pick_up,corpse,sit_ground"
PIECES = ["DO_BootUpper", "DO_BootSole", "DO_BootCuff", "DO_BootEyelets", "DO_BootLaces", "DO_Leg_Skin"]
HIDDEN = (150, 36, 15)          # the masked regions: feet, shins, knees (docs/windows-workflow.md, region codes)
FLOOR_TOUCH = 0.010             # m: the vanilla foot counts as standing when its lowest point is this close to the floor [mine]
rig = bpy.data.objects["Armature"]
BODY = opts.get("body", "HUM_F")
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}


def load(o):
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
    if np.any(W.sum(1) < 0.5):
        raise RuntimeError(f"{o.name}: {int((W.sum(1) < 0.5).sum())} vertices without weights (run skin_dragon_officer_boots.py first)")
    W /= W.sum(1, keepdims=True)
    key = {}
    place = np.array([key.setdefault(tuple(np.round(p, 6)), len(key)) for p in P])
    C = P[T].mean(1)
    return dict(P=P, T=T, W=W, C=C, left=C[:, 0] > 0, sets=[frozenset(s) for s in place[T].tolist()])


M = {n: load(bpy.data.objects[n]) for n in PIECES}
B = load(body)
CODE = ml.body_region_codes(body, 150)
hid_v = np.any([np.abs(CODE - c) <= 2 for c in HIDDEN], axis=0)
FEET_V = np.abs(CODE - 150) <= 2
BT, FT = B["T"][~hid_v[B["T"]].all(1)], B["T"][FEET_V[B["T"]].all(1)]
print(f"OUT body: {len(BT)} drawn triangles, {len(FT)} in the hidden feet")

POSES = {"rest": None}
if opts.get("synthetic", "1") == "1":
    POSES.update(sk.standard_poses(rig))
    POSES.update(sk.body_poses(rig))
    POSES.update(sk.foot_poses(rig))
skel = anim_poses.Skeleton(BODY)


def anim_file(tag):
    for b in dict.fromkeys((BODY, "HUM_F")):
        f = (ROOT / f"reference/game/anims/{b}_Rig_DFLT_{LOOPS[tag]}.dae" if tag in LOOPS else
             cc.BULK / f"{b}_Rig_DFLT_{cc.ANIMS[tag]}.dae")
        if f.exists():
            return f
    raise FileNotFoundError(tag)
for tag in opts.get("loops", DEFAULT_LOOPS).split(","):
    if not tag:
        continue
    an = anim_poses.Animation(anim_file(tag))
    step = float(opts.get("step", 0.1)) * (5 if tag == "idle" else 1)
    for t in np.arange(0, an.length, step):
        POSES[f"{tag}-{t:.2f}"] = (an, float(t))
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def mats(v):
    if v is None:
        return np.array([np.eye(4)] * len(BONES))
    return sk.game_mats(anim_poses.world_deltas(skel, *v), BONES) if isinstance(v, tuple) else sk.bone_mats(rig, v, BONES)


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


def where(C, ids, top=3):
    cells = {}
    for i in ids:
        c = C[i]
        k = ("L" if c[0] > 0 else "R", round(abs(float(c[0])) * 50) / 50, round(float(c[1]) * 50) / 50, round(float(c[2]) * 50) / 50)
        cells[k] = cells.get(k, 0) + 1
    return [f"{a} x{x:.2f} y{y:.2f} z{z:.2f}: {n}" for (a, x, y, z), n in sorted(cells.items(), key=lambda e: -e[1])[:top]]


rest, results, floor = {}, {}, {}
for name, v in POSES.items():
    X = mats(v)
    Vp = {n: sk.deform(M[n]["P"], M[n]["W"], X) for n in PIECES}
    Vb = sk.deform(B["P"], B["W"], X)
    tr = {n: tree(Vp[n], M[n]["T"]) for n in PIECES}
    res = {}
    for a in range(len(PIECES)):
        for b in range(a, len(PIECES)):
            na, nb = PIECES[a], PIECES[b]
            f = tr[na].overlap(tr[nb])
            if a == b:
                s = M[na]["sets"]
                f = [(i, j) for i, j in f if i < j and not (s[i] & s[j])]
            f = set(f)
            key = (na, nb)
            if name == "rest":
                rest[key] = f
                if f:
                    res.setdefault("rest", {})[f"{na}/{nb}"] = len(f)
                continue
            f -= rest[key]
            same = [(i, j) for i, j in f if M[na]["left"][i] == M[nb]["left"][j]]
            cross = [(i, j) for i, j in f if M[na]["left"][i] != M[nb]["left"][j]]
            if same:
                res.setdefault("one_foot", {})[f"{na}/{nb}"] = dict(pairs=len(same), at=where(M[na]["C"], [i for i, _ in same], 2))
            if cross:
                res.setdefault("feet", {})[f"{na}/{nb}"] = len(cross)
    tb = tree(Vb, BT)
    tf = tree(Vb, FT)
    fb = set(tf.overlap(tb))
    for n in PIECES:
        f = set(tr[n].overlap(tb))
        if name == "rest":
            rest[("body", n)] = f
        else:
            f -= rest[("body", n)]
            if f:
                res.setdefault("body", {})[n] = dict(pairs=len(f), at=where(Vb[BT].mean(1), sorted({j for _, j in f}), 2))
    if name == "rest":
        rest["feet_body"] = fb
    else:
        fb -= rest["feet_body"]
        if fb:
            res["bare_feet_into_body"] = dict(pairs=len(fb), at=where(Vb[BT].mean(1), sorted({j for _, j in fb}), 2))
    sole = Vp["DO_BootSole"]
    fl = {}
    for side, sgn in (("L", 1), ("R", -1)):
        sm = M["DO_BootSole"]["P"][:, 0] * sgn > 0
        fm = FEET_V & (B["P"][:, 0] * sgn > 0)
        fl[side] = (round(float(sole[sm, 2].min()), 4), round(float(Vb[fm, 2].min()), 4))
    res["floor"] = fl
    floor[name] = fl
    results[name] = res
    if any(k in res for k in ("one_foot", "feet", "body", "bare_feet_into_body")):
        print("OUT", name, {k: res[k] for k in ("one_foot", "feet", "body", "bare_feet_into_body") if k in res})

summary = dict(one_foot=sorted(n for n, r in results.items() if "one_foot" in r),
               feet=sorted(n for n, r in results.items() if "feet" in r),
               body=sorted(n for n, r in results.items() if "body" in r),
               bare_feet_into_body=sorted(n for n, r in results.items() if "bare_feet_into_body" in r))
loops = {}
for name, fl in floor.items():
    if "-" not in name or name.split("-")[0] not in set(LOOPS) | set(cc.ANIMS):
        continue
    tag = name.rsplit("-", 1)[0]
    for side, (zs, zf) in fl.items():
        d = loops.setdefault(tag, dict(standing=0, sole_lowest_min=9.0, sole_lowest_max=-9.0, foot_lowest_min=9.0))
        d["foot_lowest_min"] = round(min(d["foot_lowest_min"], zf), 4)
        if zf < FLOOR_TOUCH:
            d["standing"] += 1
            d["sole_lowest_min"] = round(min(d["sole_lowest_min"], zs), 4)
            d["sole_lowest_max"] = round(max(d["sole_lowest_max"], zs), 4)
for tag, d in loops.items():
    print(f"OUT floor {tag}: {d['standing']} foot-frames standing; there the sole's lowest z {d['sole_lowest_min']:+.4f}.."
          f"{d['sole_lowest_max']:+.4f}; the vanilla foot's lowest {d['foot_lowest_min']:+.4f}")
print("OUT summary", {k: len(v) for k, v in summary.items()}, "of", len(POSES) - 1, "poses")
for k, v in summary.items():
    if v:
        print(f"OUT   {k}: {v[:24]}")
if "json" in opts:
    Path(opts["json"]).write_text(json.dumps(dict(summary=summary, floor_by_loop=loops, poses=results), indent=1) + "\n",
                                  encoding="utf-8")
    print("OUT wrote", opts["json"])
