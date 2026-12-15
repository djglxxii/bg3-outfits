"""Santa's Enchantress Outfit, stage 4: skin weights for the skirt and what is on it (HUM_F). Run after the create
scripts (import_santa_enchantress_md_skirt, create_santa_enchantress_skirt_fur, _fur_cards, _pompom, _bow,
create_santa_enchantress_belt_loops), which rebuild their pieces without weights:

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/skin_santa_enchantress_skirt.py -- [--save]

Method: references/skinning.md of the outfit skill.
- SE_Skirt, a short skirt that moves with the body (the user, 2026-12-14): Larian's own weights, from the bandit
  skirt (HUM_F_ARM_Bandit_A_Body#15, pulled to reference/game/catalog/_pulled/vanilla/; skinned, not cloth, made for
  these loops: the reason it was the planned base). Each vertex takes the bandit skirt's weights where a ray from
  outside, at its own angle round the hips and its own height, first meets it (its nearest point where the ray finds
  it far from ours: through its front split). Measured 2026-12-14: z .778-1.211, Hip_L/R_Twist_01 .29 each, Root_M .22,
  Spine1_M .16, Spine2_M .04; each thigh's twist bone alone below .88, Root_M rising to .6 at 1.08, Spine1_M above.
  Smoothed over SMOOTH (its own noise), so the inner and outer faces of one place share a set (a thin shell wants
  one set per place).
- SE_SkirtFur: the skirt's weights at its nearest point, smoothed (one set across the fur's 12 mm).
- SE_SkirtFurCards: the fur's weights at each vertex's root (attribute fur_root).
- SE_SkirtPom: rigid, the fur's set where it is stitched (the fur's point nearest the ball's top).
- SE_SkirtBow: the loops and wrap rigid, the skirt's set under the knot; the tails handed over from it to the set of
  what they lie on from TAIL_FROM below the wrap, fully by TAIL_FULL (skinning.md, "Layered cloth from a drape": the
  nape bow's tails, 5 and 25 mm [example]).
- SE_SkirtBell: rigid on the knot's set (it hangs from the knot).
- SE_BeltLoops: the skirt's weights at each point's nearest skirt point, averaged per loop: a loop and the belt move
  as one field later, when the belt is built (skinning.md, "Stacked layers at one place").
Every vertex capped at 4 influences, weights under 0.01 dropped, renormalised (sl.finish).
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PULLED = ROOT / "reference/game/catalog/_pulled/vanilla/HUM_F_ARM_Bandit_A_Body-15-skirt.blend"
BANDIT = "PULL_HUM_F_ARM_Bandit_A_Body_15"
SOLE, CY, CX = -0.00676, -0.0199, 0.0001
MM = .001
SMOOTH = 8.0          # mm, the skirt's weights smoothed over [mine]
FUR_SMOOTH = 6.0      # mm [mine]
TAIL_FROM, TAIL_FULL = 5.0, 25.0
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage4-skirt-skin.json"


def out(*a):
    print("OUT", *a, flush=True)


def as_rows(ws, bones):
    ix = {b: k for k, b in enumerate(bones)}
    W = np.zeros((len(ws), len(bones)))
    for i, w in enumerate(ws):
        for b, x in w.items():
            W[i, ix[b]] = x
    return W


def smooth(P, W, sigma_mm):
    kd = KDTree(len(P))
    for i, p in enumerate(P):
        kd.insert(p, i)
    kd.balance()
    out_ = np.zeros_like(W)
    for i, p in enumerate(P):
        near = kd.find_range(p, 2.5 * sigma_mm * MM)
        idx = np.array([j for _, j, _ in near])
        d = np.array([dd for _, _, dd in near]) / MM
        g = np.exp(-(d / sigma_mm) ** 2 / 2)
        out_[i] = g @ W[idx] / g.sum()
    return out_


def to_dicts(W, bones):
    res = []
    for row in W:
        res.append(sl.finish({bones[k]: float(row[k]) for k in np.flatnonzero(row > 1e-6)}))
    return res


def world(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]


SIG_TOP, SIG_HEM = 8.0, 30.0        # mm: the skin's weights smoothed over, at the held top and at the hem
Z_HELD, Z_HANG = 1.02, .92          # m above the axis' zero: sigma and the shared middle grade between them
MID_TOP, MID_HEM = .03, .05         # m: the middle shared between both legs (Pop Princess top 3 cm, Dragon Officer 5 cm)
FIELD_A, FIELD_Z = 180, .004        # the field's bins: 2 deg round, 4 mm high
FZ0, FZ1 = .84, 1.12
HEM_SKIN_TOP = .96
HEM_SKIN = float(next((a.split("=")[1] for a in sys.argv if a.startswith("--hem-skin=")), 0))   # share at the hem [mine]
NEAR_FULL, NEAR_FAR = 6.0, 20.0     # mm off the skin: the skin's own weights in full, none [mine]
HEM_SMOOTH_TOP, HEM_PASSES = .96, int(next((a.split("=")[1] for a in sys.argv if a.startswith("--hem-passes=")), 0))  # the hem's extra smoothing round, full at .87, none above .96 [mine]


def main():
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    BVv = np.array([tuple(p) for p in world(body)])
    bw_ = sl.vertex_weights(body)
    bones = sorted({b for w in bw_ for b in w})
    BWv = as_rows(bw_, bones)
    armb = np.array([any(k in b for k in ("Shoulder", "Elbow", "Wrist", "Finger", "Scapula")) for b in bones])
    sel = (BWv[:, armb].sum(1) < .5) & (BVv[:, 2] > .6) & (BVv[:, 2] < 1.45)
    Q, QW = BVv[sel], BWv[sel]
    swap = np.array([bones.index(b.replace("_L_", "_X_").replace("_R_", "_L_").replace("_X_", "_R_"))
                     if b.replace("_L_", "_X_").replace("_R_", "_L_").replace("_X_", "_R_") in bones else k
                     for k, b in enumerate(bones)])
    report = {}
    SOURCE = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--source=")), "bandit")
    if SOURCE == "bandit":
        # Larian's own weights: the bandit skirt where a ray at the same angle and height meets it
        with bpy.data.libraries.load(str(PULLED)) as (src, dst):
            dst.objects = [BANDIT]
        band = dst.objects[0]
        bv = [band.matrix_world @ v.co for v in band.data.vertices]
        bw = sl.vertex_weights(band)
        band.data.calc_loop_triangles()
        btris = [tuple(t.vertices) for t in band.data.loop_triangles]
        bt = BVHTree.FromPolygons(bv, btris, all_triangles=True)
        bpy.data.objects.remove(band)
        for me in [m for m in bpy.data.meshes if m.users == 0]:
            bpy.data.meshes.remove(me)

        def bandit_at(p):
            p = Vector(tuple(p))
            a = math.atan2(p.y - CY, p.x - CX)
            d = Vector((math.cos(a), math.sin(a), 0))
            o = Vector((CX, CY, p.z)) + d * .4
            loc, _, k, _ = bt.ray_cast(o, -d, .4)
            if loc is None or abs((loc - Vector((CX, CY, loc.z))).length - (p - Vector((CX, CY, p.z))).length) > .025:
                loc, _, k, _ = bt.find_nearest(p)
            w = sl.interp(loc, btris[k], bv, bw)
            row = np.zeros(len(bones))
            for b, x in w.items():
                if b in bones:
                    row[bones.index(b)] = x
            return row / max(row.sum(), 1e-9)
    report["source"] = SOURCE

    def skin_at(p):
        """The skin's weights near p: a Gaussian over the nearest skin, sigma by height, the middle shared."""
        z = p[2] - SOLE
        g = min(1.0, max(0.0, (Z_HELD - z) / (Z_HELD - Z_HANG)))
        sig = (SIG_TOP + (SIG_HEM - SIG_TOP) * g) * MM
        mid = MID_TOP + (MID_HEM - MID_TOP) * g
        d = np.linalg.norm(Q - p, axis=1)
        w = np.exp(-((d - d.min()) / sig) ** 2 / 2)
        N = w @ QW / w.sum()
        m = min(1.0, max(0.0, (mid - abs(p[0] - CX)) / (mid - .015)))
        m = .5 * m * m * (3 - 2 * m)
        N = (1 - m) * N + m * N[swap]
        return N / N.sum()

    # --- one field by angle and height, read by every layer (skinning.md, "Stacked layers at one place") -----------
    # v1 took the bandit skirt's weights for the skirt and the skirt's at each piece's nearest point: in the loops the
    # skin came through the skirt's front at the hip crease (idle 4-110 triangles, the run 29 mm) and the layers
    # crossed one another in every frame, idle included (skirt x fur 52, fur x bell 64)
    sk = bpy.data.objects["SE_Skirt"]
    sv_, st_ = [], []
    sk.data.calc_loop_triangles()
    SP = world(sk)
    T_sk = BVHTree.FromPolygons(SP, [tuple(t.vertices) for t in sk.data.loop_triangles], all_triangles=True)
    nz = int(round((FZ1 - FZ0) / FIELD_Z)) + 1
    F = np.full((FIELD_A, nz, len(bones)), np.nan)
    for ia in range(FIELD_A):
        a = math.tau * ia / FIELD_A
        d = Vector((math.cos(a), math.sin(a), 0))
        for iz in range(nz):
            z = SOLE + FZ0 + iz * FIELD_Z
            zc = min(max(z, SOLE + .862), SOLE + 1.11)      # below the hem and above the top: the edge's own
            o = Vector((CX, CY, zc)) + d * .4
            loc = T_sk.ray_cast(o, -d, .4)[0]
            if loc is not None:
                q = np.array(tuple(loc))
                if SOURCE != "bandit":
                    F[ia, iz] = skin_at(q)
                    continue
                F[ia, iz] = bandit_at(q)
                # where the skirt lies close on the skin (the seat, the front hip), it takes the skin's own weights:
                # the bandit's held top left the seat 2 patches through the back in the sprint (2026-12-14)
                dbody = np.sqrt(((Q - q) ** 2).sum(1).min()) / MM
                t = min(1.0, max(0.0, (NEAR_FAR - dbody) / (NEAR_FAR - NEAR_FULL)))
                # toward the hem, the skin's own weights too: the back of the thigh came through the hem in the sprint
                th = min(1.0, max(0.0, (HEM_SKIN_TOP - (q[2] - SOLE)) / (HEM_SKIN_TOP - .87))) * HEM_SKIN
                t = max(t, th)
                if t > 0:
                    t = t * t * (3 - 2 * t)
                    F[ia, iz] = (1 - t) * F[ia, iz] + t * skin_at(q)
    # the V's gap: filled round from its two sides
    for iz in range(nz):
        col = F[:, iz, 0]
        good = np.flatnonzero(~np.isnan(col))
        if len(good) == 0:
            continue
        for ia in np.flatnonzero(np.isnan(col)):
            dist = (good - ia) % FIELD_A
            nxt = good[np.argmin(dist)]
            prv = good[np.argmin((ia - good) % FIELD_A)]
            dn, dp = (nxt - ia) % FIELD_A, (ia - prv) % FIELD_A
            F[ia, iz] = (F[nxt, iz] * dp + F[prv, iz] * dn) / max(dn + dp, 1)
    for _ in range(2):                                      # smoothed: each bin the mean of itself twice and its neighbours
        F = (np.roll(F, 1, 0) + 2 * F + np.roll(F, -1, 0)) / 4
        F[:, 1:-1] = (F[:, :-2] + 2 * F[:, 1:-1] + F[:, 2:]) / 4
    # the hem smoothed further round: one thigh's share fading over a wide arc, so the stiff fur band bends instead
    # of folding where the back of the thigh lifts it (the sprint, 2026-12-14)
    zs = FZ0 + np.arange(nz) * FIELD_Z
    reach = np.clip((HEM_SMOOTH_TOP - zs) / (HEM_SMOOTH_TOP - .87), 0, 1)[None, :, None]
    for _ in range(HEM_PASSES):
        G = (np.roll(F, 1, 0) + 2 * F + np.roll(F, -1, 0)) / 4
        F = F + reach * (G - F)
    report["field"] = dict(bins=[FIELD_A, nz], z=[FZ0, FZ1])

    def field(p):
        a = math.atan2(p.y - CY, p.x - CX) % math.tau
        fa = a / math.tau * FIELD_A
        z = min(max(p.z - SOLE, FZ0), FZ1)
        fz = (z - FZ0) / FIELD_Z
        a0, z0 = int(math.floor(fa)) % FIELD_A, min(int(math.floor(fz)), nz - 2)
        ta, tz = fa - math.floor(fa), fz - z0
        a1 = (a0 + 1) % FIELD_A
        row = (F[a0, z0] * (1 - ta) + F[a1, z0] * ta) * (1 - tz) + (F[a0, z0 + 1] * (1 - ta) + F[a1, z0 + 1] * ta) * tz
        return sl.finish({bones[k]: float(row[k]) for k in np.flatnonzero(row > 1e-6)})

    for name in ("SE_Skirt", "SE_SkirtFur", "SE_SkirtFurCards", "SE_SkirtPom", "SE_SkirtBow", "SE_SkirtBell",
                 "SE_BeltLoops", "SE_Belt", "SE_Buckle"):
        if name not in bpy.data.objects:
            continue
        o = bpy.data.objects[name]
        if name == "SE_SkirtFurCards":
            pts = [Vector(r.vector) for r in o.data.attributes["fur_root"].data]
        else:
            pts = world(o)
        ws = [field(p) for p in pts]
        if name == "SE_SkirtPom":
            # rigid: one set, the field where it is stitched (its point nearest the fur band). Read point by point,
            # its 45 mm spanned several angles of the field and sheared through itself in the run (763 pairs)
            fur_t = BVHTree.FromPolygons(world(bpy.data.objects["SE_SkirtFur"]),
                                         [tuple(f.vertices) for f in bpy.data.objects["SE_SkirtFur"].data.polygons])
            stitch = min(pts, key=lambda q: (fur_t.find_nearest(q)[0] - q).length)
            ws = [field(stitch)] * len(pts)
        # SE_Buckle reads the field point by point like the belt under it: held rigid at its middle, the belt and
        # tongue bent away under it and crossed it in every idle frame (77-122 pairs)
        sl.bind(o, rig, ws)
        report[name] = sl.summary(o, ws)
        out(report[name])

    REPORT.write_text(json.dumps(report, indent=1, default=str))
    out("report", REPORT)
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        out("saved", bpy.data.filepath)


main()
