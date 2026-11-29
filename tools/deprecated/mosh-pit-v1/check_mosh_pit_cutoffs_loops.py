"""Mosh Pit stage 3a and 3b gates: the cutoffs' hips, seat and crotch, then the belt over them, in the game's own loops,
on provisional weights. Never saves. Every mesh in the MP_Top collection is checked, so the belt (MP_Belt, MP_Buckle)
joins once tools/create_mosh_pit_belt.py has built it in the same session.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/check_mosh_pit_cutoffs_loops.py -- [json=<path>] [loops=idle,walk,run,sprint,sneak,sit,kneel]
      [step=0.1] [synthetic=1] [poses=rest,run-0.30,...] [render=<dir> [render_poses=...]] [weights=bound|skin]
      [sigma=<m>]

The plan (projects/mosh-pit/review/stage1-plan.md §7, §8) checks the cutoffs in the game's loops before the belt and
the top are built on them. By default the pieces' own weights are read (tools/skin_mosh_pit_top.py, run first in the
same session or saved). weights=skin: the shell takes the body's weights at its nearest skin point as they are (references/skinning.md: a fitted shell keeps the body's narrow blend at the front hip crease), and
the details take the shell's at their nearest shell point. sigma=<m> instead smooths everything over the item
(skinlib.spatial_smooth), the first try, which blurred the crease. The baselines are the skin under the shorts and
under the fringe, pushed out by their offsets with its own weights: what any cloth that follows the skin does there. Everything is deformed in numpy as
the game does (skinlib.deform). Per pose:
- skin: crossings of each piece with the body (all of it is drawn under the cutoffs: plan §5.3), how far the skin comes
  out past the cloth (mm, along the cloth's outward normal) and where (side, front/back, 5 cm band of rest height);
- fold: the shell's crossings with itself within one leg or the hips, rest's taken off; legs: the left leg's cloth
  against the right's as they pass, and how far they overlap;
- pieces: crossings between pieces, and where, and how far the inner one comes out past the outer (mm along the
  outer triangle's outward normal; inner and outer by their rest distance from the skin). That plane depth overstates
  a grazing contact with a narrow face: the band's top edge on a loop's end cap read 11 mm where it went 0.4-0.8 mm
  into the 1.8 mm loop. near_mm is the corners' signed distance to the outer's nearest surface, more than at rest; it
  spikes near rounded edges instead. Confirm a large number in the posed views or with an inside-the-solid test before
  calling it a fault. fold the same within the shell;
- stretch: the shell's edge lengths against rest (p1, p99, max), where the edges over twice their length are, and the
  baseline's for comparison;
- body_self: the body's own crossings above z 0.80 (the hip crease, the inner thighs), rest's taken off: the residue
  the cloth's numbers are compared with; base_fold: each baseline's own crossings, rest's taken off (the shell's fold
  is compared with it).
Stage 3c (the crop top): shell=MP_CropTop pieces=MP_CropTop,MP_Pins base_mm=4 body_z=1.10 upper=1, and
render_frame=chest. check_garment always joins every piece of the item; the poses check the pieces listed. Skin
crossings are split into the torso's (a fault) and the arm's ("<piece> (arm)": the arm against the cloth, the pose).
Poses: rest, check_garment's eight, skinlib's crouch, kneel, leg and spine poses (upper=1: skinlib's arm and neck
poses too), then the HUM_F loops every `step`
seconds (tools/anim_poses.py), named <loop>-<t>. render=<dir> also draws the listed poses (render_poses=, else poses=)
as front, back,
side and below views, the item over the body, for the review sheet (render_mosh_pit_review.py --compose);
render_close=1 frames the waist at the belt's posed height instead (front, back, both hips, from above).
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
import skinlib as sl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
REVIEW = ROOT / "projects/mosh-pit-top/review"
SHELL = opts.get("shell", "MP_Cutoffs")
ITEM = sorted(o.name for o in bpy.data.collections["MP_Top"].objects if o.type == "MESH" and o.name.startswith("MP_"))
PIECES = [n for n in opts["pieces"].split(",") if n] if "pieces" in opts else list(ITEM)
PIECES.remove(SHELL)
PIECES.insert(0, SHELL)
BODY_Z = float(opts.get("body_z", 0.80))   # the body's own crossings are counted above this (its residue)
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01",
             sprint="LOCO_Sprint_F_Combat_01", sneak="LOCO_Sneak_F_Combat_01", sit="CUST_SittingGround_01",
             kneel="CUST_KneelingBesideCorpse_01_Loop")
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}


def matrix(ws):
    W = np.zeros((len(ws), len(BONES)))
    for i, w in enumerate(ws):
        for b, x in w.items():
            if b in IX:
                W[i, IX[b]] = x
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)


def load(o, W=None):
    me = o.data
    me.calc_loop_triangles()
    P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles])
    key = {}
    place = np.array([key.setdefault(tuple(np.round(p, 6)), len(key)) for p in P])
    return dict(P=P, T=T, W=W if W is not None else matrix(sl.vertex_weights(o)), place=place, C=P[T].mean(1))


# ------------------------------------------------------------------ check_garment on the joined item (stage 3 gate)
# Loose vertices, zero-area faces and faces turned to the body show only on the pieces joined as the exporter joins
# them (references/modelling.md). Weights come at stage 4, so its weight lines don't apply yet.
body_tree_cg = BVHTree.FromPolygons([tuple(bpy.data.objects["HUM_F_NKD_Body_A_Mesh"].matrix_world @ v.co)
                                     for v in bpy.data.objects["HUM_F_NKD_Body_A_Mesh"].data.vertices],
                                    [tuple(f.vertices) for f in bpy.data.objects["HUM_F_NKD_Body_A_Mesh"].data.polygons])
ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)
copies = []
for n in ITEM:
    c = bpy.data.objects[n].copy()
    c.data = bpy.data.objects[n].data.copy()
    c.name = n + "_chk"
    bpy.context.scene.collection.objects.link(c)
    copies.append(c)
for o in bpy.context.view_layer.objects:
    o.select_set(o in copies)
bpy.context.view_layer.objects.active = copies[0]
bpy.ops.object.join()
joined = bpy.context.view_layer.objects.active
joined.name = "MP_Top_Check"
report_cg = ns["check"](joined.name, poses=False)
print(ns["format_report"](report_cg))
bpy.data.objects.remove(joined)
# check_garment's faces turned to the body, by piece and region: the turned edges and the fringe's back faces are
# meant to; anything else is a winding to fix.
inward = {}
for n in ITEM:
    o = bpy.data.objects[n]
    nm = o.matrix_world.to_3x3().inverted().transposed()
    tag = o.data.attributes.get("MP_Region")
    for poly in o.data.polygons:
        q, bn, _, d = body_tree_cg.find_nearest(o.matrix_world @ poly.center)
        if q is not None and d <= 0.03 and (nm @ poly.normal).normalized().dot(bn) < -0.2:
            k = f"{n[3:]}:{tag.data[poly.index].value if tag else '-'}"
            inward[k] = inward.get(k, 0) + 1
print("OUT inward faces near the body, by piece:region", json.dumps(inward))
inward_cg = inward

# ------------------------------------------------------------------ provisional weights: nearest skin, smoothed
B = load(body)
src = sl.SkinSource(body)
SIGMA = float(opts.get("sigma", 0))
BOUND = opts.get("weights", "bound") == "bound" and all(bpy.data.objects[n].vertex_groups for n in PIECES)
M = {}
if BOUND:                                                  # tools/skin_mosh_pit_top.py, run before or saved
    for n in PIECES:
        M[n] = load(bpy.data.objects[n])
elif SIGMA:
    pts = [o.matrix_world @ v.co for n in PIECES for o in [bpy.data.objects[n]] for v in o.data.vertices]
    smoothed = sl.spatial_smooth(pts, [sl.finish(src.weights_at(p)) for p in pts], SIGMA)
    k = 0
    for n in PIECES:
        cnt = len(bpy.data.objects[n].data.vertices)
        M[n] = load(bpy.data.objects[n], matrix(smoothed[k:k + cnt]))
        k += cnt
else:
    so = bpy.data.objects[SHELL]
    shell_w = [sl.finish(src.weights_at(so.matrix_world @ v.co)) for v in so.data.vertices]
    M[SHELL] = load(so, matrix(shell_w))
    on_shell = sl.SkinSource(so, weights=shell_w)
    for n in PIECES[1:]:
        o = bpy.data.objects[n]
        M[n] = load(o, matrix([sl.finish(on_shell.weights_at(o.matrix_world @ v.co)) for v in o.data.vertices]))
print("OUT weights", "bound" if BOUND else "smoothed" if SIGMA else "skin under the shell, details on the shell",
      {n: len(m["P"]) for n, m in M.items()})

# Baselines: the body's triangles under a piece (a ray out along the skin's normal meets it within 25 mm), pushed
# out by the piece's offset with the body's own weights: what any cloth that follows the skin there would do.
# "baseline": under the shell, 5 mm [mine]; "baseline_fringe": under the fringe, 2 mm (its FR_MIN).
BN = np.array([tuple((body.matrix_world.to_3x3() @ v.normal).normalized()) for v in body.data.vertices])


def make_base(piece, out, every=True):
    """every: a triangle counts when all its corners are under the piece; else any (the fringe is narrower than the
    body's triangles)."""
    st = BVHTree.FromPolygons([tuple(p) for p in M[piece]["P"]], [tuple(t) for t in M[piece]["T"]], all_triangles=True)
    under = np.array([st.ray_cast(Vector(p), Vector(n), 0.025)[0] is not None for p, n in zip(B["P"], BN)])
    keep_t = B["T"][under[B["T"]].all(1) if every else under[B["T"]].any(1)]
    used = np.unique(keep_t)
    remap = -np.ones(len(B["P"]), int)
    remap[used] = np.arange(len(used))
    b = dict(P=B["P"][used] + BN[used] * out, T=remap[keep_t], W=B["W"][used])
    b["C"] = b["P"][b["T"]].mean(1)
    b["sets"] = [frozenset(x) for x in b["T"].tolist()]
    print(f"OUT baseline under {piece}: {len(b['T'])} triangles of skin, {out * 1000:.0f} mm out")
    return b


BASES = {"baseline": make_base(SHELL, float(opts.get("base_mm", 5)) / 1000)}
if "MP_Fringe" in PIECES:
    BASES["baseline_fringe"] = make_base("MP_Fringe", 0.002, every=False)
BASE = BASES["baseline"]
base_rest_self = {}

# Rest: each piece triangle's distance from the skin and whether its winding faces away from the body, so a posed
# crossing can say which layer came out through which, and by how much.
bt_rest = BVHTree.FromPolygons([tuple(p) for p in B["P"]], [tuple(t) for t in B["T"]], all_triangles=True)
for n, m in M.items():
    tp = m["P"][m["T"]]
    nr = np.cross(tp[:, 1] - tp[:, 0], tp[:, 2] - tp[:, 0])
    off, sign = np.empty(len(tp)), np.empty(len(tp))
    for k, c in enumerate(m["C"]):
        q, bn, _, d = bt_rest.find_nearest(Vector(c))
        off[k] = d
        sign[k] = 1.0 if np.dot(nr[k], np.array(c) - np.array(q)) >= 0 else -1.0
    m["off"], m["sign"] = off, sign
BE = np.unique(np.sort(np.concatenate([BASE["T"][:, [0, 1]], BASE["T"][:, [1, 2]], BASE["T"][:, [2, 0]]]), 1), axis=0)


def through_mm(Va, ma, Vb, mb, pairs):
    """For crossing triangle pairs (a of piece ma, b of mb): how far the inner triangle's corners come out past the
    outer's plane, along its outward normal (mm). The worst pair."""
    if not pairs:
        return 0.0
    i, j = np.array(pairs).T
    a_in = ma["off"][i] <= mb["off"][j]
    tin = np.where(a_in[:, None, None], Va[ma["T"][i]], Vb[mb["T"][j]])
    tout = np.where(a_in[:, None, None], Vb[mb["T"][j]], Va[ma["T"][i]])
    sg = np.where(a_in, mb["sign"][j], ma["sign"][i])
    nr = np.cross(tout[:, 1] - tout[:, 0], tout[:, 2] - tout[:, 0])
    nr = nr / np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-12) * sg[:, None]
    d = ((tin - tout.mean(1)[:, None, :]) * nr[:, None, :]).sum(2)
    # Only corners over the outer triangle count: past the plane of a loop's 2 mm end wall, a shell triangle's far
    # corner reads as centimetres through.
    a, b, c = tout[:, 0][:, None], tout[:, 1][:, None], tout[:, 2][:, None]
    q = tin - d[:, :, None] * nr[:, None, :]
    v0, v1, v2 = b - a, c - a, q - a
    d00, d01, d11 = (v0 * v0).sum(2), (v0 * v1).sum(2), (v1 * v1).sum(2)
    d20, d21 = (v2 * v0).sum(2), (v2 * v1).sum(2)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
    w1, w2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    over = (w1 >= -0.05) & (w2 >= -0.05) & (w1 + w2 <= 1.05)
    d = np.where(over, d, 0.0)
    return round(float(max(0.0, d.max())) * 1000, 1)


REST_TREES = {n: BVHTree.FromPolygons([tuple(p) for p in m["P"]], [tuple(t) for t in m["T"]], all_triangles=True)
              for n, m in M.items()}


def _signed(P, mi_v, Vo, mo, To):
    q, _, f, _ = To.find_nearest(Vector(P))
    if q is None:
        return None
    t = Vo[mo["T"][f]]
    nr = np.cross(t[1] - t[0], t[2] - t[0])
    nr = nr / max(np.linalg.norm(nr), 1e-12) * mo["sign"][f]
    return float(np.dot(P - np.array(q), nr))


def past_mm(Va, ma, na, Vb, mb, nb, Ta, Tb, pairs):
    """For crossing triangle pairs between two pieces: how far the inner piece's corners come out past the outer
    piece's surface (mm), more than at rest: the signed distance to the outer's nearest point, along that face's
    normal turned away from the body. The worst corner. Measured along one crossing triangle's plane instead
    (through_mm, the main number), the band's top edge against a loop's 2 mm end cap read 11 mm where the band went
    0.7 mm into the loop (stage 3b, 2026-11-28)."""
    if not pairs:
        return 0.0
    worst = 0.0
    seen = set()
    for i, j in pairs:
        a_in = ma["off"][i] <= mb["off"][j]
        Vi, mi, ni, k = (Va, ma, na, i) if a_in else (Vb, mb, nb, j)
        Vo, mo, no, To = (Vb, mb, nb, Tb) if a_in else (Va, ma, na, Ta)
        for v in mi["T"][k]:
            if (ni, int(v)) in seen:
                continue
            seen.add((ni, int(v)))
            s1 = _signed(Vi[v], mi, Vo, mo, To)
            s0 = _signed(mi["P"][v], mi, mo["P"], mo, REST_TREES[no])
            if s1 is not None and s0 is not None:
                worst = max(worst, s1 - max(s0, 0.0))
    return round(worst * 1000, 1)


POSES = {"rest": []}
if opts.get("synthetic", "1") == "1":
    POSES.update(sl.standard_poses(rig))
    POSES.update({k: v for k, v in sl.body_poses(rig).items() if k.startswith(("crouch", "kneel", "leg-", "spine-"))})
    if opts.get("upper") == "1":                          # arms raised, a T pose, the neck turned and bowed
        POSES.update(sl.upper_poses(rig))
skel = anim_poses.Skeleton("HUM_F")
for tag in opts.get("loops", "idle,walk,run,sprint,sneak,sit,kneel").split(","):
    if tag:
        an = anim_poses.Animation(ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{LOOPS[tag]}.dae")
        step = float(opts.get("step", 0.1)) * (5 if tag in ("idle", "sit", "kneel") else 1)
        for t in np.arange(0, an.length, step):
            POSES[f"{tag}-{t:.2f}"] = (an, float(t))
if "poses" in opts:
    POSES = {k: v for k, v in POSES.items() if k in opts["poses"].split(",") or k == "rest"}
for o in bpy.data.objects:                              # bone_mats updates the scene once per move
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
        key = ("L" if c[0] > 0.02 else "R" if c[0] < -0.02 else "mid", "front" if c[1] > -0.02 else "back",
               round(float(c[2]) * 20) / 20)
        cells[key] = cells.get(key, 0) + 1
    return [f"{a} {b} {z:.2f}: {n}" for (a, b, z), n in sorted(cells.items(), key=lambda e: -e[1])[:top]]


def skin_out(BVp, Bn_tree, body_ids, cloth_tree):
    """How far body vertices come out past the cloth (mm): along the cloth's normal, turned to face away from the
    body's nearest normal."""
    worst = 0.0
    for i in body_ids:
        p = Vector(BVp[i])
        q, n, _, _ = cloth_tree.find_nearest(p, 0.03)
        if q is None:
            continue
        _, bn, _, _ = Bn_tree.find_nearest(p)
        if n.dot(bn) < 0:
            n = -n
        worst = max(worst, (p - q).dot(n))
    return round(worst * 1000, 1)


s0 = M[SHELL]
E = np.array([e.vertices[:] for e in bpy.data.objects[SHELL].data.edges])
HIP = np.flatnonzero(B["C"][:, 2] > BODY_Z)
# Skin crossings are split by what comes through: the arm (body triangles the arm bones move by more than half) against
# the cloth is the pose, the arm hanging against the side; the torso through the cloth is a fault
# (references/skinning.md, "Sort the pose crossings by which part meets which cloth").
ARMB = [k for k, b in enumerate(BONES) if b.startswith(("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Cup"))]
ARM_TRI = (B["W"][:, ARMB].sum(1)[B["T"]].max(1) > 0.5)
bsets = [frozenset(x) for x in B["place"][B["T"][HIP]].tolist()]
rest_self, rest_body = set(), set()
results = {}
for name, v in POSES.items():
    X = mats(v)
    V = {n: sl.deform(m["P"], m["W"], X) for n, m in M.items()}
    BVp = sl.deform(B["P"], B["W"], X)
    T = {n: tree(V[n], M[n]["T"]) for n in PIECES}
    tb = tree(BVp, B["T"])
    res = {"skin": {}, "fold": {}, "legs": {}, "pieces": {}}
    for n in PIECES:
        pr_all = T[n].overlap(tb)
        for part, pr in (("", [q for q in pr_all if not ARM_TRI[q[1]]]), (" (arm)", [q for q in pr_all if ARM_TRI[q[1]]])):
            if pr:
                ids = {int(i) for _, j in pr for i in B["T"][j]}
                res["skin"][n[3:] + part] = dict(pairs=len(pr), out_mm=skin_out(BVp, tb, ids, T[n]),
                                                 at=where(M[n]["C"], [i for i, _ in pr]))
    res["base_fold"] = {}
    for bname, base in BASES.items():
        VBk = sl.deform(base["P"], base["W"], X)
        tbase = tree(VBk, base["T"])
        pr = tbase.overlap(tb)
        if pr:
            ids = {int(i) for _, j in pr for i in B["T"][j]}
            res["skin"][bname] = dict(pairs=len(pr), out_mm=skin_out(BVp, tb, ids, tbase),
                                      at=where(base["C"], [i for i, _ in pr]))
        own_b = {(i, j) for i, j in tbase.overlap(tbase) if i < j and not (base["sets"][i] & base["sets"][j])}
        if name == "rest":
            base_rest_self[bname] = own_b
        elif own_b - base_rest_self[bname]:
            res["base_fold"][bname] = len(own_b - base_rest_self[bname])
        if bname == "baseline":
            VB = VBk
    pl, C = s0["place"][s0["T"]], s0["C"]
    sets = [frozenset(x) for x in pl.tolist()]
    fold, legs = [], []
    for i, j in T[SHELL].overlap(T[SHELL]):
        if i < j and not (sets[i] & sets[j]):
            if C[i][0] * C[j][0] < 0 and min(abs(C[i][0]), abs(C[j][0])) > 0.004 and max(C[i][2], C[j][2]) < 0.97:
                legs.append((i, j))
            elif (i, j) not in rest_self:
                fold.append((i, j))
    if name == "rest":
        rest_self = set(fold)
        res["rest_self"] = len(fold)
    elif fold:
        res["fold"] = dict(pairs=len(fold), mm=through_mm(V[SHELL], s0, V[SHELL], s0, fold),
                           at=where(C, [i for i, _ in fold]))
    if legs:
        res["legs"] = dict(pairs=len(legs), at=where(C, [i for i, _ in legs]))
    for a, n in enumerate(PIECES):
        if n != SHELL:
            st = [frozenset(x) for x in M[n]["place"][M[n]["T"]].tolist()]
            sp = [(i, j) for i, j in T[n].overlap(T[n]) if i < j and not (st[i] & st[j])]
            if sp:
                res["pieces"][n[3:]] = dict(pairs=len(sp), mm=through_mm(V[n], M[n], V[n], M[n], sp),
                                            at=where(M[n]["C"], [i for i, _ in sp]))
        for m in PIECES[a + 1:]:
            pr = T[n].overlap(T[m])
            if pr:
                res["pieces"][f"{n[3:]} x {m[3:]}"] = dict(
                    pairs=len(pr), mm=through_mm(V[n], M[n], V[m], M[m], pr),
                    near_mm=past_mm(V[n], M[n], n, V[m], M[m], m, T[n], T[m], pr),
                    at=where(M[n]["C"], [i for i, _ in pr]))
    sr = sl.edge_stretch(s0["P"], V[SHELL], E)
    ratio = np.linalg.norm(V[SHELL][E[:, 0]] - V[SHELL][E[:, 1]], axis=1) / np.maximum(
        np.linalg.norm(s0["P"][E[:, 0]] - s0["P"][E[:, 1]], axis=1), 1e-9)
    over = np.flatnonzero(ratio > 2.0)
    rb = np.linalg.norm(VB[BE[:, 0]] - VB[BE[:, 1]], axis=1) / np.maximum(
        np.linalg.norm(BASE["P"][BE[:, 0]] - BASE["P"][BE[:, 1]], axis=1), 1e-9)
    res["stretch"] = dict(p01=sr["p1"], p99=sr["p99"], max=sr["max"], over2=len(over),
                          over2_at=where((s0["P"][E[:, 0]] + s0["P"][E[:, 1]]) / 2, over) if len(over) else [],
                          baseline_p99=round(float(np.percentile(rb, 99)), 2), baseline_max=round(float(rb.max()), 2))
    th = tree(BVp, B["T"][HIP])
    own = {(i, j) for i, j in th.overlap(th) if i < j and not (bsets[i] & bsets[j])}
    if name == "rest":
        rest_body = own
    res["body_self"] = len(own - rest_body)
    results[name] = res
    show = {k: x for k, x in res.items() if x and k not in ("stretch", "base_fold")}
    if show.get("skin") or show.get("fold") or show.get("legs") or show.get("pieces") or name == "rest":
        print("OUT", name, json.dumps(dict(show, stretch=res["stretch"])))

# ------------------------------------------------------------------ summary per loop
summary = {}
for name, res in results.items():
    tag = name.split("-")[0] if "-" in name and name.split("-")[0] in LOOPS else "synthetic"
    s = summary.setdefault(tag, dict(frames=0, skin_frames=0, worst_skin_mm=0.0, worst_skin_at=None, fold_frames=0,
                                     legs_frames=0, piece_frames=0, stretch_p99_max=0.0, stretch_max=0.0,
                                     body_self_max=0))
    s["frames"] += 1
    own_all = {k: d for k, d in res["skin"].items() if not k.startswith("baseline")}
    own = {k: d for k, d in own_all.items() if not k.endswith("(arm)")}
    for k, d in own_all.items():
        by = s.setdefault("skin_by_piece", {})
        if d["out_mm"] >= by.get(k, [0.0])[0]:
            by[k] = [d["out_mm"], f'{name} {d["at"][0]}']
    for k, d in list(res["pieces"].items()) + ([(f"{SHELL[3:]} fold", res["fold"])] if res["fold"] else []):
        by = s.setdefault("through_by_pair", {})
        if d["mm"] >= by.get(k, [0.0])[0]:
            by[k] = [d["mm"], f'{name} {d["at"][0]}']
        if "near_mm" in d:
            bp = s.setdefault("through_near_by_pair", {})
            if d["near_mm"] >= bp.get(k, [0.0])[0]:
                bp[k] = [d["near_mm"], f'{name} {d["at"][0]}']
    s["stretch_over2_max"] = max(s.get("stretch_over2_max", 0), res["stretch"]["over2"])
    s["baseline_stretch_max"] = max(s.get("baseline_stretch_max", 0.0), res["stretch"]["baseline_max"])
    if own:
        s["skin_frames"] += 1
        mm = max(d["out_mm"] for d in own.values())
        if mm >= s["worst_skin_mm"]:
            s["worst_skin_mm"], s["worst_skin_at"] = mm, name
    for bname in BASES:
        if bname in res["skin"]:
            s[f"{bname}_frames"] = s.get(f"{bname}_frames", 0) + 1
            s[f"{bname}_worst_mm"] = max(s.get(f"{bname}_worst_mm", 0.0), res["skin"][bname]["out_mm"])
        if bname in res["base_fold"]:
            s[f"{bname}_fold_max"] = max(s.get(f"{bname}_fold_max", 0), res["base_fold"][bname])
    s["fold_frames"] += bool(res["fold"])
    s["legs_frames"] += bool(res["legs"])
    s["piece_frames"] += bool(res["pieces"])
    s["stretch_p99_max"] = max(s["stretch_p99_max"], res["stretch"]["p99"])
    s["stretch_max"] = max(s["stretch_max"], res["stretch"]["max"])
    s["body_self_max"] = max(s["body_self_max"], res["body_self"])
for tag, s in summary.items():
    print("OUT summary", tag, json.dumps(s))
out = Path(opts.get("json", REVIEW / "stage3a-cutoffs-loops.json"))
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(dict(check_garment=ns["format_report"](report_cg).splitlines(), inward_faces=inward_cg,
                               summary=summary,
                               poses=results), indent=1) + "\n", encoding="utf-8")
print("OUT json", out)

# ------------------------------------------------------------------ posed views for the review sheet
if "render" in opts:
    DIR = Path(opts["render"]).resolve()
    DIR.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    for o in scene.objects:
        o.hide_render = True
    sh = scene.display.shading
    scene.render.engine = "BLENDER_WORKBENCH"
    sh.light, sh.color_type, sh.show_cavity, sh.show_shadows = "STUDIO", "MATERIAL", False, False
    if scene.world is None:
        scene.world = bpy.data.worlds.new("MP_LoopWorld")
    scene.world.color = (0.045, 0.045, 0.05)
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    colours = {"MP_Cutoffs": (0.30, 0.42, 0.62, 1.0), "MP_PocketBags": (0.86, 0.82, 0.72, 1.0),
               "MP_Fringe": (0.74, 0.80, 0.90, 1.0), "MP_Loops": (0.22, 0.31, 0.50, 1.0),
               "MP_Belt": (0.15, 0.13, 0.12, 1.0), "MP_Buckle": (0.74, 0.74, 0.77, 1.0),
               "MP_CropTop": (0.27, 0.27, 0.38, 1.0), "MP_Pins": (0.85, 0.73, 0.31, 1.0)}

    def posed_object(name, P, T, colour):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in P], [], [tuple(int(i) for i in t) for t in T])
        for poly in me.polygons:
            poly.use_smooth = True
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = colour
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        scene.collection.objects.link(ob)
        return ob

    cam_data = bpy.data.cameras.new("MP_LoopCam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("MP_LoopCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    manifest = dict(panels=[], notes=[])
    row = 0
    CLOSE = opts.get("render_close") == "1"
    for name in [p for p in opts.get("render_poses", opts.get("poses", "")).split(",") if p and p in POSES and p != "rest"]:
        X = mats(POSES[name])
        made = [posed_object(f"pose_{n}", sl.deform(M[n]["P"], M[n]["W"], X), M[n]["T"],
                             colours.get(n, (0.38, 0.52, 0.74, 1.0))) for n in PIECES]
        BVp = sl.deform(B["P"], B["W"], X)
        made.append(posed_object("pose_body", BVp, B["T"], (0.72, 0.55, 0.47, 1.0)))
        pelvis = Vector(BVp[np.argmin(np.abs(B["P"][:, 2] - 0.98) + np.abs(B["P"][:, 0]) + np.abs(B["P"][:, 1]))])
        centre = Vector((float(np.mean([BVp[:, 0].min(), BVp[:, 0].max()])), pelvis.y, pelvis.z))
        views = (("front", (0, 1, 0)), ("back", (0, -1, 0)), ("her left side", (1, 0, 0)),
                 ("her right side", (-1, 0, 0)), ("from below", (0, 0.15, -1)))
        res, scale = (400, 440), 0.62
        if opts.get("render_frame") == "chest":     # the top: the chest at its posed place, wide enough for the arms
            q = int(np.argmin(np.linalg.norm(B["P"] - np.array([0.0, 0.12, 1.36]), axis=1)))
            centre = Vector((float(BVp[q, 0]), float(BVp[q, 1]) - 0.1, float(BVp[q, 2]) + 0.03))
            views = (("front", (0, 1, 0)), ("back", (0, -1, 0)), ("her left side", (1, 0, 0)),
                     ("her right side", (-1, 0, 0)), ("from above, front", (0, 0.6, 0.8)))
            res, scale = (460, 440), 0.62
        if CLOSE and "MP_Belt" in M:                # the waist at the belt's posed height
            Pb = sl.deform(M["MP_Belt"]["P"], M["MP_Belt"]["W"], X)
            centre = Vector((float(np.mean([Pb[:, 0].min(), Pb[:, 0].max()])), float(Pb[:, 1].mean()),
                             float(Pb[:, 2].mean())))
            views = (("front", (0, 1, 0)), ("back", (0, -1, 0)), ("her left hip", (0.7, 0.7, 0.1)),
                     ("her right hip", (-0.7, 0.7, 0.1)), ("from above, front", (0, 0.6, 0.8)))
            res, scale = (620, 500), 0.40
        for label, d in views:
            dv = Vector(d).normalized()
            scene.render.resolution_x, scene.render.resolution_y = res
            cam_data.ortho_scale = scale
            cam.location = centre + dv * 4
            cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
            fn = f"pose_{row:02d}_{label.replace(' ', '_')}.png"
            scene.render.filepath = str(DIR / ("_tmp_" + fn))
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(str(DIR / ("_tmp_" + fn)))
            w, h = im.size
            px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[:, ::-1]      # as a photo reads (workbench note)
            bpy.data.images.remove(im)
            (DIR / ("_tmp_" + fn)).unlink()
            out_im = bpy.data.images.new(fn, w, h, alpha=True)
            out_im.pixels.foreach_set(px.ravel())
            out_im.filepath_raw = str(DIR / fn)
            out_im.file_format = "PNG"
            out_im.save()
            bpy.data.images.remove(out_im)
            manifest["panels"].append(dict(file=fn, label=f"{name}: {label}", row=row))
        for ob in made:
            bpy.data.objects.remove(ob)
        row += 1
    (DIR / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print("OUT rendered", row, "poses in", DIR)
