"""Pose tests for the skinned Sock Hop dress (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      [--python tools/skin_sock_hop_dress.py] --python tools/check_sock_hop_dress_poses.py
      -- json=<path> [poses=rest,run-0.20,...] [loops=idle,walk,run,sprint] [step=0.1] [synthetic=0] [head=0] [cover=0]

Deformed in numpy (the game's linear blend skinning), on the exporter's triangles. The skirt is tested only where it is held
by skinning (its red 0 faces): below that the game simulates it, driven toward the skinned shape. Per pose, each against rest:
- self: a piece's new crossings with itself;
- between: new crossings between two pieces (top, collar, belt, buckle, skirt, bloomers, thigh skin);
- body: crossings of each piece with the body that stays drawn (all but the Thighs region; not the forearms and hands), the
  pairs and how far the skin stands out of that piece (mm; for the collar's closed roll an upper bound, as skin beside its
  underside counts too). The top and collar are split as the Y2K tee's check does: "torso" and "sleeve" are faults, "arm"
  (her arm into the panel it hangs against) and "side" (her side into the sleeve) the pose pressing her on herself;
- bare_thighs: the hidden Thighs region's own new crossings, with itself and with the drawn body: the thigh skin's baseline;
- arms: crossings with the forearms and hands reaching into the dress (the pose's doing, not the weights');
- neck: head B's neck through the collar or the top;
- body_self: the body's own new crossings, the baseline;
- stretch: per piece and the bare Thighs region, edge lengths against rest (p1, p99, max), and where the 20 longest are.
Then, unless cover=0, how far the bloomers and the thigh skin stay inside the game's cloth colliders over the animations that
fold a hip (tools/cloth_cover.py), by height, beside the body's own Thighs region: the rough test's aim is 7 mm.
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
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
PIECES = ["SH_Top", "SH_Collar", "SH_Belt", "SH_Buckle", "SH_Skirt", "SH_Bloomers", "SH_Thigh_Skin"]
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"


def load(o, keep_tri=None):
    me = o.data
    me.calc_loop_triangles()
    P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles])
    poly = np.array([t.polygon_index for t in me.loop_triangles])
    if keep_tri is not None:
        k = keep_tri(me)
        T, poly = T[k], poly[k]
    tag = me.attributes.get("SH_Region")
    if tag is not None:
        tags = np.zeros(len(me.polygons), int)
        tag.data.foreach_get("value", tags)
        tags = tags[poly]
    else:
        tags = np.zeros(len(T), int)
    names = {g.index: g.name for g in o.vertex_groups}
    W = np.zeros((len(P), len(BONES)))
    for v in me.vertices:
        for g in v.groups:
            if names[g.group] in IX and g.weight > 0:
                W[v.index, IX[names[g.group]]] = g.weight
    W[W.sum(1) < 0.5, IX["Head_M"]] = 1                     # head B's face bones are not in the body's rig
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    key = {}
    place = np.array([key.setdefault(tuple(np.round(p, 6)), len(key)) for p in P])
    return dict(P=P, T=T, W=W, place=place, C=P[T].mean(1) if len(T) else np.zeros((0, 3)), sets=[frozenset(s) for s in place[T].tolist()],
                tags=tags)


def held_tris(me):
    """The skirt's triangles whose corners are all held (COLOR_0 red 0)."""
    ca = me.color_attributes["Col"]
    red = np.zeros(len(me.loops) * 4, np.float32)
    ca.data.foreach_get("color", red)
    red = red.reshape(-1, 4)[:, 0]
    return np.array([all(red[li] < .5 for li in t.loops) for t in me.loop_triangles])


M = {n: load(bpy.data.objects[n], held_tris if n == "SH_Skirt" else None) for n in PIECES}
B = load(body)
CODE = ml.body_region_codes(body, 185)
THIGH_V = np.abs(CODE - 185) <= 2
FORE = [IX[b] for b in BONES if any(k in b for k in ("Elbow", "Wrist", "Finger", "Thumb", "Cup"))]
fore = B["W"][:, FORE].sum(1)[B["T"]].mean(1) > 0.5
drawn = ~THIGH_V[B["T"]].all(1)
BT, AT = B["T"][drawn & ~fore], B["T"][fore]
BC = B["P"][BT].mean(1)
bsets = [frozenset(s) for s in B["place"][BT].tolist()]
UPARM = [IX[b] for b in BONES if b.startswith("Shoulder_")]
bt_arm = B["W"][:, UPARM].sum(1)[BT].mean(1) > 0.5              # her upper arm, not her torso
SLEEVE = {n: np.isin(M[n]["tags"], (72, 73)) for n in ("SH_Top", "SH_Collar")}   # the collar has no sleeve faces: all "torso"/"arm"
SK_OUT_T = M["SH_Skirt"]["T"][M["SH_Skirt"]["tags"] == 79]    # the skirt's outside, not the petticoat wound inward on it


def SKIRT_OUT(V):
    return tree(V, SK_OUT_T)


TH_T = B["T"][THIGH_V[B["T"]].all(1)]                         # the hidden Thighs region, the baseline for the thigh skin
th_sets = [frozenset(s) for s in B["place"][TH_T].tolist()]
H = None
if opts.get("head", "1") == "1":
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(HEAD))
    ho = next(o for o in bpy.data.objects if o not in old and o.name.startswith("HUM_F_NKD_Head_B_Mesh") and "LOD" not in o.name)
    H = load(ho)
    k = H["C"][:, 2] < 1.60
    H["T"], H["C"] = H["T"][k], H["C"][k]

POSES = {"rest": []}
if opts.get("synthetic", "1") == "1":
    POSES.update(sl.standard_poses(rig))
    POSES.update(sl.body_poses(rig))
    POSES.update(sl.upper_poses(rig))
skel = anim_poses.Skeleton("HUM_F")
for tag in opts.get("loops", "idle,walk,run,sprint").split(","):
    if tag in LOOPS:
        an = anim_poses.Animation(ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{LOOPS[tag]}.dae")
    elif tag:                                                   # the animations cloth_cover reads (sneak, jump, sit_ground...)
        import cloth_cover as cc_
        an = anim_poses.Animation(cc_.BULK / f"HUM_F_Rig_DFLT_{cc_.ANIMS[tag]}.dae")
    if tag:
        step = float(opts.get("step", 0.1)) * (5 if tag == "idle" else 1)
        for t in np.arange(0, an.length, step):
            POSES[f"{tag}-{t:.2f}"] = (an, float(t))
if "poses" in opts:
    POSES = {k: v for k, v in POSES.items() if k in opts["poses"].split(",") or k == "rest"}
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False


def mats(v):
    return sl.game_mats(anim_poses.world_deltas(skel, *v), BONES) if isinstance(v, tuple) else sl.bone_mats(rig, v, BONES)


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


def where(C, ids, top=3):
    cells = {}
    for i in ids:
        c = C[i]
        k = ("L" if c[0] > 0.02 else "R" if c[0] < -0.02 else "mid", round(abs(float(c[0])) * 50) / 50, round(float(c[1]) * 50) / 50,
             round(float(c[2]) * 50) / 50)
        cells[k] = cells.get(k, 0) + 1
    return [f"{a} x{x:.2f} y{y:.2f} z{z:.2f}: {n}" for (a, x, y, z), n in sorted(cells.items(), key=lambda e: -e[1])[:top]]


def out_of(points, t, reach=0.02):
    """How far points stand out of the cloth (mm): along the nearest cloth face's normal."""
    worst = 0.0
    for p in points:
        q, n, _, d = t.find_nearest(Vector(p), reach)
        if q is not None:
            s = (Vector(p) - q).dot(n)
            if s > worst and s > 0.7 * d:
                worst = s
    return round(worst * 1000, 1)


def edges(n):
    o = bpy.data.objects[n]
    E = np.array([e.vertices[:] for e in o.data.edges])
    L = np.linalg.norm(M[n]["P"][E[:, 0]] - M[n]["P"][E[:, 1]], axis=1)
    return E[L > 0.0015], L[L > 0.0015]


EDGES = {n: edges(n) for n in PIECES}
_E = np.array([e.vertices[:] for e in body.data.edges])
_E = _E[THIGH_V[_E[:, 0]] & THIGH_V[_E[:, 1]]]
_L = np.linalg.norm(B["P"][_E[:, 0]] - B["P"][_E[:, 1]], axis=1)
EDGES["bare_thighs"] = (_E[_L > 0.0015], _L[_L > 0.0015])
rest = {}
results = {}
for name, v in POSES.items():
    X = mats(v)
    Vp = {n: sl.deform(M[n]["P"], M[n]["W"], X) for n in PIECES}
    Vb = sl.deform(B["P"], B["W"], X)
    tr = {n: tree(Vp[n], M[n]["T"]) for n in PIECES}
    res = {}
    for n in PIECES:                                          # self
        s = M[n]["sets"]
        f = {(i, j) for i, j in tr[n].overlap(tr[n]) if i < j and not (s[i] & s[j])}
        key = ("self", n)
        if name == "rest":
            rest[key] = f
            if f:
                res.setdefault("rest_self", {})[n] = len(f)
        else:
            f -= rest[key]
            if f:
                res.setdefault("self", {})[n] = dict(pairs=len(f), at=where(M[n]["C"], [i for i, _ in f], 2))
    for a in range(len(PIECES)):                              # between
        for b in range(a + 1, len(PIECES)):
            na, nb = PIECES[a], PIECES[b]
            f = set(tr[na].overlap(tr[nb]))
            key = ("between", na, nb)
            if name == "rest":
                rest[key] = f
                if f:
                    res.setdefault("rest_between", {})[f"{na}/{nb}"] = len(f)
            else:
                f -= rest[key]
                if f:
                    out = dict(pairs=len(f), at=where(M[na]["C"], [i for i, _ in f], 2))
                    if na == "SH_Skirt":                      # how far the other piece comes out through the skirt's outside
                        ids = sorted({j for _, j in f})
                        out["mm_out"] = out_of([Vp[nb][k] for j in ids for k in M[nb]["T"][j]], SKIRT_OUT(Vp[na]))
                        out["at_" + nb[3:]] = where(M[nb]["C"], ids, 3)
                    res.setdefault("between", {})[f"{na}/{nb}"] = out
    tb = tree(Vb, BT)
    for n in PIECES:                                          # the drawn body
        f = set(tr[n].overlap(tb))
        key = ("body", n)
        if name == "rest":
            rest[key] = f
            if f:
                res.setdefault("rest_body", {})[n] = len(f)
        else:
            f -= rest[key]
            if f and n in SLEEVE:
                # as the Y2K tee's check: "torso" (her torso through the panels) and "sleeve" (her arm through the sleeve) are
                # faults; "arm" (her arm into the panel it hangs against) and "side" (her side into the sleeve) are the pose
                # pressing one part of her on another, like body_self
                out = {}
                for kind, arm_, slv in (("torso", False, False), ("sleeve", True, True), ("arm", True, False), ("side", False, True)):
                    q = [(i, j) for i, j in f if bt_arm[j] == arm_ and SLEEVE[n][i] == slv]
                    if not q:
                        continue
                    ids = sorted({j for _, j in q})
                    ts = tree(Vp[n], M[n]["T"][SLEEVE[n] == slv])
                    pts = [Vb[k] for j in ids for k in BT[j]] + [Vb[BT[j]].mean(0) for j in ids]
                    out[kind] = dict(pairs=len(q), mm=out_of(pts, ts), at=where(BC, ids, 2))
                res.setdefault("body", {})[n] = out
            elif f:
                ids = sorted({j for _, j in f})
                pts = [Vb[k] for j in ids for k in BT[j]] + [Vb[BT[j]].mean(0) for j in ids]
                res.setdefault("body", {})[n] = dict(pairs=len(f), mm=out_of(pts, tr[n]), at=where(BC, ids, 2))
    tth = tree(Vb, TH_T)                                      # the bare thighs in the same pose: the thigh skin's baseline
    fs = {(i, j) for i, j in tth.overlap(tth) if i < j and not (th_sets[i] & th_sets[j])}
    fb = set(tth.overlap(tb))
    if name == "rest":
        rest["th_self"], rest["th_body"] = fs, fb
    else:
        fs -= rest["th_self"]
        fb -= rest["th_body"]
        if fs or fb:
            ids = sorted({j for _, j in fb})
            pts = [Vb[k] for j in ids for k in BT[j]] + [Vb[BT[j]].mean(0) for j in ids]
            res["bare_thighs"] = dict(self=len(fs), body=len(fb), mm=out_of(pts, tth) if fb else 0.0, at=where(BC, ids, 4))
            up = [j for j in ids if BC[j][2] > 1.0]                # at the belly and the seat, beside the bloomers' top
            if up:
                pts = [Vb[k] for j in up for k in BT[j]] + [Vb[BT[j]].mean(0) for j in up]
                res["bare_thighs"]["above_1m"] = dict(pairs=len([1 for _, j in fb if BC[j][2] > 1.0]), mm=out_of(pts, tth))
    ta = tree(Vb, AT)
    arms = {n: len(tr[n].overlap(ta)) for n in PIECES}
    arms = {n: c for n, c in arms.items() if c}
    if arms:
        res["arms"] = arms
    if H is not None:
        th = tree(sl.deform(H["P"], H["W"], X), H["T"])
        nk = {n: len(tr[n].overlap(th)) for n in ("SH_Top", "SH_Collar")}
        nk = {n: c for n, c in nk.items() if c}
        if nk:
            res["neck"] = nk
    bs = {(i, j) for i, j in tb.overlap(tb) if i < j and not (bsets[i] & bsets[j])}
    if name == "rest":
        rest["body_self"] = bs
    else:
        bs -= rest["body_self"]
        if bs:
            res["body_self"] = dict(pairs=len(bs), at=where(BC, [i for i, _ in bs], 2))
    st, sat = {}, {}
    for n in PIECES + ["bare_thighs"]:
        E, L0 = EDGES[n]
        V_ = Vb if n == "bare_thighs" else Vp[n]
        P0 = B["P"] if n == "bare_thighs" else M[n]["P"]
        r = np.linalg.norm(V_[E[:, 0]] - V_[E[:, 1]], axis=1) / L0
        st[n] = [round(float(np.percentile(r, 1)), 2), round(float(np.percentile(r, 99)), 2), round(float(r.max()), 2)]
        if r.max() > 1.5:
            k = np.argsort(-r)[:20]
            sat[n] = where((P0[E[k, 0]] + P0[E[k, 1]]) / 2, range(len(k)), 2)
    res["stretch_p1_p99_max"] = st
    if sat:
        res["stretch_at"] = sat
    results[name] = res
    print("OUT", name, json.dumps({k: v for k, v in res.items() if k != "stretch_p1_p99_max"}))

# ================================================================================================ inside the game's colliders
if opts.get("cover", "1") == "1":
    import cloth_cover as cc_
    cover = {}
    for n in ("SH_Bloomers", "SH_Thigh_Skin", "body"):
        D = M[n] if n != "body" else dict(P=B["P"][THIGH_V], W=B["W"][THIGH_V])
        P = D["P"]
        J = np.argsort(-D["W"], axis=1)[:, :4]
        Wj = np.take_along_axis(D["W"], J, axis=1)
        Pg = np.c_[P[:, 0], P[:, 2], -P[:, 1]]                 # glTF frame, as cloth_cover reads it
        by = cc_.cover(Pg, J, Wj, BONES)
        z = P[:, 2]
        bands = ((.79, .86), (.86, .91), (.91, .96), (.96, 1.01), (1.01, 1.06), (1.06, 1.14))
        cover[n] = {a: {f"{lo:.2f}-{hi:.2f}": round(1000 * float(m[(z >= lo) & (z < hi)].min()), 1) for lo, hi in bands
                        if ((z >= lo) & (z < hi)).any()} for a, m in by.items()}
        worst = np.min(list(by.values()), axis=0)
        print("OUT inside the colliders,", n, "least mm by height over", len(by), "animations:",
              {f"{lo:.2f}-{hi:.2f}": round(1000 * float(worst[(z >= lo) & (z < hi)].min()), 1) for lo, hi in bands if ((z >= lo) & (z < hi)).any()})
    results["_cover"] = cover
if "json" in opts:
    Path(opts["json"]).write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
