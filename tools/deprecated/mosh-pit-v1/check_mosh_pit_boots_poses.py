"""Pose tests for the skinned Mosh Pit Buckle Boots (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      [--python tools/skin_mosh_pit_boots.py] --python tools/check_mosh_pit_boots_poses.py
      -- json=<path> [loops=idle,walk,...] [step=0.1] [synthetic=1]

tools/check_sock_hop_shoes_poses.py is the model. Deformed in numpy (the game's linear blend skinning) on the exporter's
triangles. Per pose, against rest:
- one_foot: new crossings within a piece or between two pieces (upper, sole, straps, buckles) on the same foot: a fault of
  the weights;
- feet: new crossings between the left boot's pieces and the right's: the pose putting one foot against the other;
- body: new crossings of each piece with the body that stays drawn (all but the masked feet: the shins stay drawn under
  the shaft, plan 5.3), at the crossing triangles' rest places; and two baselines from the same pose: the hidden vanilla
  feet's own new crossings with the drawn body, and the drawn shins' with the rest of the drawn body (a calf into a
  thigh when she kneels is the pose's, not the boot's);
- shin: the drawn shin's nearest approach to the upper, per side, over the shin's vertices under the boot's rim (the
  shaft's margin; a crossing above says where it ran out);
- floor: per side, the sole's lowest point and the vanilla foot's, z in the animation's frame (its floor at 0).
Then, per loop, the frames where the vanilla foot stands on the floor (its lowest point under FLOOR_TOUCH), and how far the
sole is under (sinks) or over (floats) the floor there, and the shin's smallest margin.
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
import cloth_cover as cc  # noqa: E402
import skinlib as sk  # noqa: E402
import meshlib as ml  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
DEFAULT_LOOPS = "idle,walk,run,sprint,sneak,sneak_walk,jump,landing,fall,pick_up,corpse,sit_ground"
PIECES = ["MP_BootUpper", "MP_BootSole", "MP_BootStraps", "MP_BootBuckles"]
HIDDEN = (150,)                 # the masked region: feet (plan 5.3; docs/windows-workflow.md, region codes)
SHINS = 36                      # the shins' region code, drawn under the shaft
RIM_Z = 0.345                   # the boot's opening is at z 0.347-0.360: the shin's vertices under this are inside it
FLOOR_TOUCH = 0.010             # m: the vanilla foot counts as standing when its lowest point is this close to the floor [mine]
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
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
        raise RuntimeError(f"{o.name}: {int((W.sum(1) < 0.5).sum())} vertices without weights (run skin_mosh_pit_boots.py first)")
    W /= W.sum(1, keepdims=True)
    key = {}
    place = np.array([key.setdefault(tuple(np.round(p, 6)), len(key)) for p in P])
    C = P[T].mean(1)
    return dict(P=P, T=T, W=W, C=C, left=C[:, 0] > 0, sets=[frozenset(s) for s in place[T].tolist()], place=place)


M = {n: load(bpy.data.objects[n]) for n in PIECES}
B = load(body)
CODE = ml.body_region_codes(body, 150)
hid_v = np.any([np.abs(CODE - c) <= 2 for c in HIDDEN], axis=0)
FEET_V = np.abs(CODE - 150) <= 2
SHIN_V = np.abs(CODE - SHINS) <= 2
BT = B["T"][~hid_v[B["T"]].all(1)]
FT = B["T"][FEET_V[B["T"]].all(1)]
ST = BT[SHIN_V[BT].all(1)]                       # the drawn shins
OT = BT[~SHIN_V[BT].all(1)]                      # the rest of the drawn body


def apart(TA, TB, pairs):
    """The body's own pairs, less those of triangles sharing a place (neighbours along a region's edge)."""
    pa, pb = B["place"][TA], B["place"][TB]
    return {(i, j) for i, j in pairs if not set(pa[i]) & set(pb[j])}


SHIN_IDS = {s: np.flatnonzero(SHIN_V & (B["P"][:, 2] < RIM_Z) & (B["P"][:, 0] * g > 0)) for s, g in (("L", 1), ("R", -1))}
print(f"OUT body: {len(BT)} drawn triangles ({len(ST)} in the shins), {len(FT)} in the hidden feet; shin vertices under"
      f" the rim L {len(SHIN_IDS['L'])} R {len(SHIN_IDS['R'])}")
print(f"OUT rest: the sole's lowest z {M['MP_BootSole']['P'][:, 2].min():+.4f}, the bare foot's {B['P'][FEET_V, 2].min():+.4f}")

POSES = {"rest": None}
if opts.get("synthetic", "1") == "1":
    POSES.update(sk.standard_poses(rig))
    POSES.update(sk.body_poses(rig))
    POSES.update(sk.foot_poses(rig))
skel = anim_poses.Skeleton("HUM_F")
for tag in opts.get("loops", DEFAULT_LOOPS).split(","):
    if not tag:
        continue
    an = anim_poses.Animation(ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{LOOPS[tag]}.dae" if tag in LOOPS else
                              cc.BULK / f"HUM_F_Rig_DFLT_{cc.ANIMS[tag]}.dae")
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


REST_BC = B["P"][BT].mean(1)
rest, results, floor, shin = {}, {}, {}, {}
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
    for n in PIECES:
        f = set(tr[n].overlap(tb))
        if name == "rest":
            rest[("body", n)] = f
        else:
            f -= rest[("body", n)]
            if f:
                res.setdefault("body", {})[n] = dict(pairs=len(f), at=where(REST_BC, sorted({j for _, j in f}), 2))
    fb = apart(FT, BT, tree(Vb, FT).overlap(tb))
    sb = apart(ST, OT, tree(Vb, ST).overlap(tree(Vb, OT)))
    if name == "rest":
        rest["feet_body"], rest["shins_body"] = fb, sb
    else:
        fb -= rest["feet_body"]
        sb -= rest["shins_body"]
        if fb:
            res["bare_feet_into_body"] = len(fb)
        if sb:
            res["shins_into_body"] = len(sb)
    tu = tr["MP_BootUpper"]
    margin = {}
    for side, ids in SHIN_IDS.items():
        d = [(tu.find_nearest(Vector(Vb[i]))[3], i) for i in ids]
        dm, im = min(d)
        margin[side] = dict(mm=round(dm * 1000, 1), rest_z=round(float(B["P"][im, 2]), 3), rest_y=round(float(B["P"][im, 1]), 3))
    res["shin_margin"] = margin
    shin[name] = margin
    sole = Vp["MP_BootSole"]
    fl = {}
    for side, sgn in (("L", 1), ("R", -1)):
        sm = M["MP_BootSole"]["P"][:, 0] * sgn > 0
        fm = FEET_V & (B["P"][:, 0] * sgn > 0)
        fl[side] = (round(float(sole[sm, 2].min()), 4), round(float(Vb[fm, 2].min()), 4))
    res["floor"] = fl
    floor[name] = fl
    results[name] = res
    if any(k in res for k in ("one_foot", "feet", "body")):
        print("OUT", name, {k: res[k] for k in ("one_foot", "feet", "body", "bare_feet_into_body", "shins_into_body", "shin_margin")
                            if k in res})

summary = dict(one_foot=sorted(n for n, r in results.items() if "one_foot" in r),
               feet=sorted(n for n, r in results.items() if "feet" in r),
               body=sorted(n for n, r in results.items() if "body" in r),
               bare_feet_into_body=sorted(n for n, r in results.items() if "bare_feet_into_body" in r),
               shins_into_body=sorted(n for n, r in results.items() if "shins_into_body" in r))
loops = {}
for name, fl in floor.items():
    if "-" not in name or name.split("-")[0] not in set(LOOPS) | set(cc.ANIMS):
        continue
    tag = name.rsplit("-", 1)[0]
    d = loops.setdefault(tag, dict(frames=0, standing=0, sole_lowest_min=9.0, sole_lowest_max=-9.0, foot_lowest_min=9.0,
                                   shin_margin_mm=999.0, one_foot=0, body=0))
    d["frames"] += 1
    d["one_foot"] += "one_foot" in results[name]
    d["body"] += "body" in results[name]
    d["shin_margin_mm"] = min(d["shin_margin_mm"], *(m["mm"] for m in shin[name].values()))
    for side, (zs, zf) in fl.items():
        d["foot_lowest_min"] = round(min(d["foot_lowest_min"], zf), 4)
        if zf < FLOOR_TOUCH:
            d["standing"] += 1
            d["sole_lowest_min"] = round(min(d["sole_lowest_min"], zs), 4)
            d["sole_lowest_max"] = round(max(d["sole_lowest_max"], zs), 4)
for tag, d in loops.items():
    print(f"OUT loop {tag}: {d['frames']} frames, one-foot crossings in {d['one_foot']}, body in {d['body']}; shin margin min"
          f" {d['shin_margin_mm']} mm; {d['standing']} foot-frames standing, there the sole's lowest z {d['sole_lowest_min']:+.4f}.."
          f"{d['sole_lowest_max']:+.4f}; the vanilla foot's lowest {d['foot_lowest_min']:+.4f}")
syn = {n: m for n, m in shin.items() if n != "rest" and n.rsplit("-", 1)[0] not in set(LOOPS) | set(cc.ANIMS)}
worst_syn = min(((min(m["L"]["mm"], m["R"]["mm"]), n) for n, m in syn.items()), default=None)
print("OUT shin margin at rest", shin["rest"], "; smallest in the synthetic poses", worst_syn)
print("OUT summary", {k: len(v) for k, v in summary.items()}, "of", len(POSES) - 1, "poses")
for k, v in summary.items():
    if v:
        print(f"OUT   {k}: {v[:24]}")
if "json" in opts:
    Path(opts["json"]).write_text(json.dumps(dict(summary=summary, by_loop=loops, poses=results), indent=1) + "\n",
                                  encoding="utf-8")
    print("OUT wrote", opts["json"])
