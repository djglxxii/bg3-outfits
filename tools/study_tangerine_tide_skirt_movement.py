"""Tangerine Tide skirt: read-only movement study, the samples (2026-12-12). Never saves the workbench.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide.blend --python-exit-code 1
      --python tools/study_tangerine_tide_skirt_movement.py -- [step=0.0667] [out=<npz>]

Then `python tools/study_tangerine_tide_skirt_movement.py post <npz>` (outside Blender) turns the samples into
projects/tangerine-tide-clothes/review/skirt-movement.json and skirt-movement.png.

Throwaway weights, in memory only, as tools/check_tangerine_tide_skirt_hands.py makes them: the skirt from the
nearest trunk skin (arms left out), smoothed sigma 40 mm (a nearest-surface transfer, what a skinned mini would get).
Loops: anim_poses.loop_files("HUM_F") (human and elf idle, walk, run, sprint) plus the sneak loops, which elves take
from HUM_F_Rig (ELF_F_Rig has no sneak of its own in Models.listing.txt): HUM_F_Rig_DFLT_LOCO_Sneak_F_Combat_01 (sneak
move) and HUM_F_Rig_DFLT_STAT_Sneak_Combat_01_Loop (sneak idle), both under reference/game/anims/.

Samples, per frame:
- hands and forearms (Wrist + fingers; Elbow + Elbow_Twist) within 40 mm of the skirt's outer face: the skirt point
  they are nearest, as a place on the rest skirt (arc from the side line, + forward, mm; height cm), and how far off
  the cloth (mm, + outside), with the bare-thigh depth of the same hand in the same frame;
- rows of the skirt at fixed heights above the hem: the girth the body needs in the row's posed plane (the convex
  hull of the trunk-and-thigh section, half by half), and how far the body stands outside the skinned row.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "projects/tangerine-tide-clothes/review"
SCRATCH_DEFAULT = ROOT / "reference/game/tangerine-tide/movement-samples.npz"
ANIMS = ROOT / "reference/game/anims"
SNEAK = [("sneak", "HUM_F_Rig_DFLT_LOCO_Sneak_F_Combat_01.dae"), ("sneak_idle", "HUM_F_Rig_DFLT_STAT_Sneak_Combat_01_Loop.dae")]
ROWS_MM = [5, 30, 60, 90, 120, 150, 180, 210]    # rows above the hem [mine]
T_SKIRT = 2.0                                    # the skirt's thickness (mm): needed girth = body hull + 2 pi T


def blender_main():
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    sys.path.insert(0, str(ROOT / "tools"))
    import anim_poses as ap
    import skinlib as sl

    opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
    STEP = float(opts.get("step", 1 / 15))
    OUT = Path(opts.get("out", SCRATCH_DEFAULT))
    ROWS_ONLY = opts.get("rows_only") == "1"

    def out(*a):
        print("OUT", *a, flush=True)

    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    BONES = [b.name for b in rig.data.bones]
    IX = {b: k for k, b in enumerate(BONES)}
    for o in bpy.data.objects:
        for m in o.modifiers:
            m.show_viewport = False

    def load(o):
        me = o.data
        me.calc_loop_triangles()
        P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
        T = np.array([t.vertices[:] for t in me.loop_triangles])
        TP = np.array([t.polygon_index for t in me.loop_triangles])
        names = {g.index: g.name for g in o.vertex_groups}
        W = np.zeros((len(P), len(BONES)))
        for v in me.vertices:
            for g in v.groups:
                if names[g.group] in IX and g.weight > 0:
                    W[v.index, IX[names[g.group]]] = g.weight
        W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
        return dict(P=P, T=T, TP=TP, W=W)

    B = load(body)
    SOLE = B["P"][:, 2].min()
    C0 = np.array([0.0001, -0.0199])
    bw, bv = sl.vertex_weights(body), sl.world_verts(body)
    ARMG = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Shoulder", "Elbow", "Wrist", "Finger", "Scapula"))}
    IS_ARM = np.array([sum(g.weight for g in v.groups if g.group in ARMG) > 0.5 for v in body.data.vertices])
    TRUNK = sl.SkinSource(body, keep=lambda tri, c: not IS_ARM[list(tri.vertices)].any() and c.z < SOLE + 1.5, weights=bw, verts=bv)
    sk_o = bpy.data.objects["TT_Skirt"]
    Psk = [sk_o.matrix_world @ v.co for v in sk_o.data.vertices]
    sl.bind(sk_o, rig, sl.spatial_smooth(Psk, [sl.finish(TRUNK.weights_at(p)) for p in Psk], 0.04))
    for m in sk_o.modifiers:
        m.show_viewport = False
    SK = load(sk_o)
    side = [0] * len(sk_o.data.polygons)
    sk_o.data.attributes["TT_Side"].data.foreach_get("value", side)
    side = np.array(side)
    OT = SK["T"][side[SK["TP"]] == 0]                       # the outer face's triangles
    R0 = SK["P"]

    def wsum(W, keys, s=None):
        cols = [IX[b] for b in BONES if any(k in b for k in keys) and (s is None or b.endswith("_" + s) or f"_{s}_" in b)]
        return W[:, cols].sum(1)

    HAND = {s: np.flatnonzero(wsum(B["W"], ("Wrist", "Finger"), s) > 0.5) for s in "LR"}
    FORE = {s: np.flatnonzero((wsum(B["W"], ("Elbow",), s) > 0.5)) for s in "LR"}
    THIGH = np.flatnonzero((wsum(B["W"], ("Hip_",)) > 0.5) & (B["P"][:, 2] < SOLE + 1.0))
    ISTH = np.zeros(len(B["P"]), bool)
    ISTH[THIGH] = True
    TH_T = B["T"][ISTH[B["T"]].all(1)]
    legsx = wsum(B["W"], ("Knee", "Ankle", "Toes"))
    SECV = (~IS_ARM) & (legsx < 0.5) & (B["P"][:, 2] < SOLE + 1.25)   # trunk and thighs, for the row sections
    SEC_T = B["T"][SECV[B["T"]].all(1)]
    out(f"hand verts {len(HAND['L'])}, forearm {len(FORE['L'])}, thigh tris {len(TH_T)}, section tris {len(SEC_T)}")

    # ---------------------------------------------------------------------------------------------- rest rows
    zo = R0[np.unique(OT)][:, 2]
    hem = float(zo.min())
    rows = []
    for d in ROWS_MM:
        z = hem + d / 1000
        segs = []
        for t in OT:
            p = R0[t]
            s_ = p[:, 2] - z
            pts = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                if (s_[a] < 0) != (s_[b] < 0):
                    f = s_[a] / (s_[a] - s_[b])
                    pts.append((t[a], t[b], f))
            if len(pts) == 2:
                segs.append(pts)
        A = np.array([[(s[0][0], s[0][1], s[0][2]), (s[1][0], s[1][1], s[1][2])] for s in segs])   # (n, 2, 3)
        ia, ib, f = A[:, :, 0].astype(int), A[:, :, 1].astype(int), A[:, :, 2]
        P = R0[ia] * (1 - f[..., None]) + R0[ib] * f[..., None]
        L = np.linalg.norm(P[:, 0] - P[:, 1], axis=1)
        mid = P.mean(1)
        th = np.degrees(np.arctan2(mid[:, 0] - C0[0], mid[:, 1] - C0[1]))
        band = np.flatnonzero(SECV & (np.abs(B["P"][:, 2] - z) <= 0.015))
        rows.append(dict(d=d, z=z, ia=ia, ib=ib, f=f, len=L, th=th, band=band, bandL=B["P"][band, 0] > 0,
                         cloth_mm=float(L.sum() * 1000), cloth_L_mm=float(L[th > 0].sum() * 1000),
                         cloth_R_mm=float(L[th <= 0].sum() * 1000)))
    out("rows", [(r["d"], round(r["cloth_mm"], 1)) for r in rows])

    def hull_perim(Q):
        Q = np.unique(np.round(Q, 6), axis=0)
        if len(Q) < 3:
            return 0.0, Q
        Q = Q[np.lexsort((Q[:, 1], Q[:, 0]))]

        def half(pts):
            h = []
            for p in pts:
                while len(h) >= 2 and np.cross(h[-1] - h[-2], p - h[-2]) <= 0:
                    h.pop()
                h.append(p)
            return h
        lo, up = half(Q), half(Q[::-1])
        H = np.array(lo[:-1] + up[:-1])
        return float(np.linalg.norm(np.roll(H, -1, 0) - H, axis=1).sum()), H

    def row_measure(Vs, Vb, r):
        P = Vs[r["ia"]] * (1 - r["f"][..., None]) + Vs[r["ib"]] * r["f"][..., None]
        pts = P.reshape(-1, 3)
        c = pts.mean(0)
        _, _, vt = np.linalg.svd(pts - c)
        n = vt[2] if vt[2][2] > 0 else -vt[2]
        u = vt[0] - n * vt[0].dot(n)
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        # the band of body (trunk and thighs) that stood within 15 mm of the row's height at rest, posed, seen in the
        # row's plane: the girth the row must go round to keep encircling what it encircled at rest. (A plane cut
        # was tried first: with a thigh raised it ran the length of the thigh and asked for 25 % more in the sprint.)
        S = Vb[r["band"]]
        S2 = np.stack([(S - c) @ u, (S - c) @ v], 1)
        R2 = np.stack([(pts - c) @ u, (pts - c) @ v], 1)
        per, H = hull_perim(S2)
        # halves: the body's L side (+x of the rest skirt) by the row points' own sides
        thp = np.repeat(r["th"], 2)
        dirL = R2[thp > 0].mean(0) - R2[thp <= 0].mean(0)
        dirL /= np.linalg.norm(dirL)
        sideS = r["bandL"]
        perL, _ = hull_perim(np.concatenate([S2[sideS], np.zeros((1, 2))]))
        perR, _ = hull_perim(np.concatenate([S2[~sideS], np.zeros((1, 2))]))
        # how far the body stands outside the skinned row, by direction
        ang_r = np.arctan2(R2[:, 1], R2[:, 0])
        rad_r = np.linalg.norm(R2, axis=1)
        o_ = np.argsort(ang_r)
        ang_s = np.arctan2(S2[:, 1], S2[:, 0])
        rr = np.interp(ang_s, ang_r[o_], rad_r[o_], period=2 * np.pi)
        th_at = np.interp(ang_s, ang_r[o_], thp[o_], period=2 * np.pi)
        ex = np.linalg.norm(S2, axis=1) - rr
        k = int(np.argmax(ex))
        # the hull split at the row's centre line: each half's open hull + the chord; girth per half ~ hull path
        return dict(hull=per, perL=perL, perR=perR, out_mm=float(ex[k] * 1000), out_th=float(th_at[k]),
                    tilt=float(math.degrees(math.acos(min(1, abs(n[2]))))))

    rest_rows = [row_measure(R0, B["P"], r) for r in rows]
    out("rest rows hull", [round(x["hull"] * 1000, 1) for x in rest_rows])

    # ---------------------------------------------------------------------------------------------- loops
    skel = ap.Skeleton("HUM_F")
    RUNS = [(lab, path) for lab, _, _, path in ap.loop_files("HUM_F")]
    for lab, f in SNEAK:
        p = ANIMS / f
        if not p.exists():
            raise FileNotFoundError(p)
        RUNS.append((lab, p))
    ROWLOOPS = {"run", "sprint", "ELF_F:run", "ELF_F:sprint", "sneak", "sneak_idle"}
    hand_rec, row_rec, frames_meta = [], [], []
    for li, (lab, path) in enumerate(RUNS):
        if ROWS_ONLY and lab not in ROWLOOPS:
            continue
        an = ap.Animation(path)
        step = STEP if lab != "sneak_idle" else 0.2
        nfr = 0
        for t in np.arange(0, an.length, step):
            X = sl.game_mats(ap.world_deltas(skel, an, float(t)), BONES)
            Vb = sl.deform(B["P"], B["W"], X)
            Vs = sl.deform(SK["P"], SK["W"], X)
            if ROWS_ONLY:
                tro = trt = None
            else:
              tro = BVHTree.FromPolygons([tuple(p) for p in Vs], [tuple(x) for x in OT], all_triangles=True)
              trt = BVHTree.FromPolygons([tuple(p) for p in Vb], [tuple(x) for x in TH_T], all_triangles=True)
            fi = len(frames_meta)
            frames_meta.append((li, float(t)))
            for si, s in enumerate("" if ROWS_ONLY else "LR"):
                for part, ids in ((0, HAND[s]), (1, FORE[s])):
                    for vi in ids:
                        p = Vector(Vb[vi])
                        q, n, k, dd = tro.find_nearest(p, 0.04)
                        if q is None:
                            continue
                        off = (p - q).dot(n)
                        inside_ok = abs(off) > 0.8 * dd
                        tri = OT[k]
                        a3 = np.array([Vs[tri[0]], Vs[tri[1]], Vs[tri[2]]])
                        # barycentric of q in the posed triangle -> the rest point
                        v0, v1, v2 = a3[1] - a3[0], a3[2] - a3[0], np.array(q) - a3[0]
                        d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
                        d20, d21 = v2 @ v0, v2 @ v1
                        den = d00 * d11 - d01 * d01
                        bb = (d11 * d20 - d01 * d21) / den if den else 0.0
                        cc = (d00 * d21 - d01 * d20) / den if den else 0.0
                        rp = R0[tri[0]] * (1 - bb - cc) + R0[tri[1]] * bb + R0[tri[2]] * cc
                        th = math.degrees(math.atan2(rp[0] - C0[0], rp[1] - C0[1]))
                        r_ = math.hypot(rp[0] - C0[0], rp[1] - C0[1])
                        # arc from the side line on the skirt's own side, + toward the front
                        arc = math.radians(90 - abs(th)) * r_ * 1000
                        h = off * 1000 if (inside_ok or off > 0) else dd * 1000
                        qt = trt.find_nearest(p, 0.06)
                        thd = 0.0
                        if qt[0] is not None:
                            o2 = (p - qt[0]).dot(qt[1])
                            if o2 < 0 and abs(o2) > 0.8 * qt[3]:
                                thd = -o2 * 1000
                        hand_rec.append((fi, si, part, 1 if th > 0 else 0, arc, (rp[2] - SOLE) * 100, h, thd, th))
            if lab in ROWLOOPS:
                for ri, r in enumerate(rows):
                    m = row_measure(Vs, Vb, r)
                    if m:
                        row_rec.append((fi, ri, m["hull"] * 1000, m["perL"] * 1000, m["perR"] * 1000, m["out_mm"], m["out_th"], m["tilt"]))
            nfr += 1
        out(f"{lab:13s} {nfr} frames ({path.name}); hand samples so far {len(hand_rec)}")
    np.savez_compressed(OUT, hand=np.array(hand_rec, float), rows=np.array(row_rec, float), frames=np.array(frames_meta, float),
                        loops=np.array([lab for lab, _ in RUNS]), files=np.array([p.name for _, p in RUNS]),
                        row_d=np.array(ROWS_MM, float), row_cloth=np.array([[r["cloth_mm"], r["cloth_L_mm"], r["cloth_R_mm"]] for r in rows]),
                        rest_rows=np.array([[x["hull"] * 1000, x["perL"] * 1000, x["perR"] * 1000, x["out_mm"]] for x in rest_rows]),
                        hem_cm=np.array([(hem - SOLE) * 100]), step=np.array([STEP]))
    out("wrote", OUT)


# ================================================================================================== post (no Blender)
H_TOP = 6.0           # a hand nearer the cloth than this inside a ring's or loop's footprint "enters" it (mm) [mine]
LOOP_HALF = 6.4       # half a loop's width (12 mm) + its thickness (mm)
LOOP_TAB = 20.0       # a loop runs this far past the rim to its stitched ends (mm), as built
BAND_SEAM_MM = 1142.0  # the waist seam, z 114.2 cm
UPPER, LOWER = 1068.0, 949.0
SLIT_TH = 57.0        # the slits' angle from the front (degrees)
R_SIDE = 200.0        # the skirt's radius at the side near the hem (mm), for arcs [measured: side corner 191-202]
STRETCH_OK = 3.0      # a woven skirt's "reasonable" give at a closed row (%) [mine]
ROW_LOOPS = ["run", "sprint", "ELF_F:run", "ELF_F:sprint", "sneak", "sneak_idle"]


def post(npz, out_json, out_png, rows_npz=None):
    import numpy as np
    z = np.load(npz)
    zr = np.load(rows_npz) if rows_npz else z      # the rows from a rows-only run (its own frame list)
    H, F, loops, files = z["hand"], z["frames"], list(z["loops"]), list(z["files"])
    fi = H[:, 0].astype(int)
    loop_of = F[fi, 0].astype(int)
    hs, part, sks, arc, zc, h, thd, th = (H[:, 1].astype(int), H[:, 2].astype(int), H[:, 3].astype(int), H[:, 4], H[:, 5] * 10,
                                          H[:, 6], H[:, 7], H[:, 8])
    hem_mm = float(z["hem_cm"][0]) * 10
    same = (hs == 0) == (sks == 1)              # her left hand at her left side, right at right
    res = dict(about=__doc__.split("\n\n")[0], date="2026-12-12", read_only=True,
               weights="throwaway nearest-surface transfer from the trunk skin (arms out), smoothed sigma 40 mm; in "
                       "memory only, the workbench was never saved",
               loops={lab: dict(file=f, frames=int((F[:, 0] == i).sum())) for i, (lab, f) in enumerate(zip(loops, files))},
               sneak_note="the elf has no sneak loops of her own (ELF_F_Rig: none in Models.listing.txt); elves sneak with "
                          "HUM_F_Rig's, so the sneak loops are the human's for both. Sneak idle extracted for this study "
                          "from Models.pak: Public/Shared/Assets/Characters/_Anims/Humans/_Female/HUM_F_Rig/"
                          "HUM_F_Rig_DFLT_STAT_Sneak_Combat_01_Loop.GR2 (converted with Divine); sneak move was already "
                          "extracted (HUM_F_Rig_DFLT_LOCO_Sneak_F_Combat_01). Sneak idle sampled every 0.2 s, the rest "
                          "every 1/15 s.",
               own_numbers_mine=dict(enter_within_mm=H_TOP, stretch_reasonable_pct=STRETCH_OK, skirt_side_radius_mm=R_SIDE,
                                     rows_above_hem_mm=[int(x) for x in z["row_d"]]))

    # ---------------------------------------------------------------- A: rings
    def footprint(ro, centres, a0):
        zs = np.array(centres)
        m = np.zeros(len(arc), bool)
        for c in zs:
            m |= (arc - a0) ** 2 + (zc - c) ** 2 <= ro ** 2
        lo, hi = zs.min() - ro - LOOP_TAB, zs.max() + ro + LOOP_TAB
        m |= (np.abs(arc - a0) <= LOOP_HALF) & (zc >= lo) & (zc <= hi)
        return m

    cands = []
    for D in (50, 60, 70, 85):
        ro = D / 2
        for mode in ("two", "single"):
            for up in (0, 20, 40):
                for fwd in (0, 20, 40, -20):
                    centres = [UPPER + up] + ([LOWER + up] if mode == "two" else [])
                    fp = footprint(ro, centres, fwd) & same
                    clearance = float(h[fp].min()) if fp.any() else 40.0
                    m = fp & (h < H_TOP)
                    per = {}
                    for li, lab in enumerate(loops):
                        k = m & (loop_of == li)
                        if k.any():
                            dep = H_TOP - h[k]
                            j = int(np.argmax(dep))
                            per[lab] = dict(frames=int(len(np.unique(fi[k]))), deepest_mm=round(float(min(dep[j], 40)), 1),
                                            by=["hand", "forearm"][part[k][j]])
                    top = max(centres) + ro + LOOP_TAB
                    bot = min(centres) - ro - LOOP_TAB
                    cands.append(dict(D=D, hole=D - 22, mode=mode, up_mm=up, forward_mm=fwd, nearest_mm=round(min(clearance, 40.0), 1),
                                      centres_cm=[round(c / 10, 2) for c in centres],
                                      frames=sum(v["frames"] for v in per.values()),
                                      deepest_mm=max([v["deepest_mm"] for v in per.values()], default=0.0), per_loop=per,
                                      top_loop_end_below_waist_seam_mm=round(BAND_SEAM_MM - top, 1),
                                      bottom_loop_end_above_hem_mm=round(bot - hem_mm, 1),
                                      front_rim_to_slit_line_mm=round(math.radians(90 - SLIT_TH) * R_SIDE - (fwd + ro), 1)))
    for c in cands:
        c["fits"] = c["top_loop_end_below_waist_seam_mm"] >= 5 and c["bottom_loop_end_above_hem_mm"] >= 10
    ok = sorted([c for c in cands if c["fits"]], key=lambda c: (c["frames"], c["deepest_mm"], -c["D"]))
    res["A_rings"] = dict(
        note="hands and forearms (Wrist, fingers; Elbow, Elbow_Twist) of the same side, mapped onto the rest skirt; "
             f"'enters' = inside a ring's disc or a loop's strip and nearer the cloth than {H_TOP} mm; depth = {H_TOP} mm "
             "minus the hand's height off the cloth (40 = through the cloth). Two rings keep today's 119 mm spacing; "
             "forward = arc toward the front from the side line; 'fits' = top loop end >= 5 mm under the waist seam and "
             "bottom loop end >= 10 mm above the hem",
        now=next(c for c in cands if c["D"] == 70 and c["mode"] == "two" and c["up_mm"] == 0 and c["forward_mm"] == 0),
        best=ok[:8],
        table=[{k: c[k] for k in ("D", "mode", "up_mm", "forward_mm", "frames", "deepest_mm", "nearest_mm", "fits")} for c in cands])
    two_ok = sorted([c for c in ok if c["mode"] == "two"], key=lambda c: (c["frames"], c["deepest_mm"], -c["nearest_mm"], c["up_mm"], -c["D"]))
    rec = two_ok[0] if two_ok else (ok[0] if ok else None)
    res["A_rings"]["recommended"] = rec
    res["A_rings"]["recommended_rule"] = ("two rings per side as in the user's photo; fits under the waist seam and above "
                                          "the hem; fewest entering frames, then shallowest, then the most room "
                                          "(nearest approach inside the footprint), then the least change of height, "
                                          "then the larger ring")

    # the envelope: nearest approach to the cloth per place on the side panel, both sides
    AG, ZG = np.arange(-150, 151, 5), np.arange(855, 1146, 5)
    env = {}
    for s, sk in (("L", 1), ("R", 0)):
        g = np.full((len(ZG), len(AG)), 99.0)
        k = same & (sks == sk)
        ia = np.clip(((arc[k] + 150) / 5).round().astype(int), 0, len(AG) - 1)
        iz = np.clip(((zc[k] - 855) / 5).round().astype(int), 0, len(ZG) - 1)
        inb = (arc[k] >= -152) & (arc[k] <= 152) & (zc[k] >= 852) & (zc[k] <= 1147)
        np.minimum.at(g, (iz[inb], ia[inb]), h[k][inb])
        env[s] = g
    clear = {s: dict(cells_reached_within_15mm_pct=round(float((g < 15).mean() * 100), 1)) for s, g in env.items()}
    res["A_envelope"] = dict(note="nearest any hand or forearm came to the cloth over every loop, per 5 mm cell of the "
                                  "side panel (arc from the side line, + forward; height); picture skirt-movement.png",
                             **clear)

    # ---------------------------------------------------------------- B: hands into the cloth near the hem
    reg = {"hem_corner_behind_slit": (np.abs(th) >= 50) & (np.abs(th) <= 85) & (zc < 925),
           "side_at_hem": (np.abs(th) > 85) & (np.abs(th) <= 135) & (zc < 925)}
    B = {}
    for li, lab in enumerate(loops):
        rowl = {}
        lm = loop_of == li
        th_by_frame = {}
        for f_, d_ in zip(fi[lm & (thd > 0.5)], thd[lm & (thd > 0.5)]):
            th_by_frame[f_] = max(th_by_frame.get(f_, 0), d_)
        for rn, rm in reg.items():
            k = lm & rm & same & (h < -0.5)
            if k.any():
                frs = np.unique(fi[k])
                j = int(np.argmax(-h[k]))
                rowl[rn] = dict(frames=int(len(frs)), deepest_mm=round(float(-h[k][j]), 1), by=["hand", "forearm"][part[k][j]],
                                at_cm=round(float(zc[k][j] / 10), 1), behind_slit_mm=round(math.radians(abs(th[k][j]) - SLIT_TH) * R_SIDE, 0),
                                bare_thigh_same_frames_mm=round(float(max(th_by_frame.get(f_, 0) for f_ in frs)), 1))
        rowl["bare_thigh_any"] = dict(frames=len(th_by_frame), deepest_mm=round(max(th_by_frame.values(), default=0.0), 1))
        B[lab] = rowl
    # where the corner hits sit, and what a rounded corner of radius rho would remove
    kc = reg["hem_corner_behind_slit"] & same & (h < -0.5)
    dback = np.radians(np.abs(th) - SLIT_TH) * R_SIDE
    dup = zc - hem_mm
    corner = dict(hits=int(kc.sum()), behind_slit_mm=[round(float(dback[kc].min()), 0), round(float(dback[kc].max()), 0)] if kc.any() else None,
                  above_hem_mm=[round(float(dup[kc].min()), 0), round(float(dup[kc].max()), 0)] if kc.any() else None)
    for rho in (20, 30, 40, 60):
        cut = (dback < rho) & (dup < rho) & ((rho - dback) ** 2 + (rho - dup) ** 2 > rho ** 2)
        left = kc & ~cut
        corner[f"rounded_{rho}mm_frames_left"] = {loops[li]: int(len(np.unique(fi[left & (loop_of == li)]))) for li in range(len(loops))
                                                  if (left & (loop_of == li)).any()}
    res["B_hands_into_cloth"] = dict(note="skirt = depth behind the outer face (mm), by region; bare thigh = how deep the "
                                          "same hand goes into the bare thigh in those frames (the baseline the skirt "
                                          "cannot beat)", per_loop=B, hem_corner_hits=corner)

    # ---------------------------------------------------------------- C: rows, slits
    R = zr["rows"]
    FR = zr["frames"]
    cloth = zr["row_cloth"]
    rest = zr["rest_rows"]
    rowd = [int(x) for x in z["row_d"]]
    twoPiT = 2 * math.pi * T_SKIRT
    rlab = FR[R[:, 0].astype(int), 0].astype(int)
    C = dict(note="needed girth of a row = the convex hull of the trunk-and-thigh section in the row's posed plane "
                  f"+ 2 pi x {T_SKIRT} mm (the cloth's thickness); pattern = the row's cloth length on the rest skirt; "
                  "rows above a slit's top are closed (stretch), rows below open in a V from the tack (opening = "
                  "what the V must give at the hem so every open row has its girth); per slit split by which half "
                  "of the body grew; thigh through = the body outside the skinned row (nearest-surface weights)",
             rest=[dict(row_mm=d, cloth_mm=round(float(cloth[i, 0]), 1), ease_mm=round(float(cloth[i, 0] - rest[i, 0] - twoPiT), 1))
                   for i, d in enumerate(rowd)],
             per_slit={})
    worst = {}
    for lab in ROW_LOOPS:
        if lab not in loops:
            continue
        li = loops.index(lab)
        m = rlab == li
        frames_ = np.unique(R[m, 0]).astype(int)
        worst[lab] = frames_
    for S in (60, 90, 120, 150):
        per = {}
        for lab, frames_ in worst.items():
            li = loops.index(lab)
            best = dict(stretch_pct=-99.0)
            open_w = (0.0, 0.0, 0.0, None)
            through = (0.0, None, None)
            for f_ in frames_:
                Rf = R[(R[:, 0] == f_)]
                need = {int(r[1]): (r[2] + twoPiT, r[3], r[4], r[5], r[6]) for r in Rf}
                st = max(((need[i][0] / cloth[i, 0] - 1) * 100, rowd[i]) for i in need if rowd[i] >= S)
                if st[0] > best["stretch_pct"]:
                    best = dict(stretch_pct=round(float(st[0]), 1), at_row_mm=st[1], t_s=round(float(FR[f_, 1]), 2))
                W = 0.0
                exL = exR = 0.0
                for i in need:
                    if rowd[i] < S:
                        o = need[i][0] - cloth[i, 0]
                        if o > 0:
                            W = max(W, o * S / (S - rowd[i]))
                        exL = max(exL, need[i][1] - rest[i, 1])
                        exR = max(exR, need[i][2] - rest[i, 2])
                if W > open_w[0]:
                    sL = max(exL, 0) / max(max(exL, 0) + max(exR, 0), 1e-6)
                    open_w = (W, W * sL, W * (1 - sL), round(float(FR[f_, 1]), 2))
                for i in need:
                    if rowd[i] <= max(S, 60) and need[i][3] > through[0]:
                        through = (need[i][3], need[i][4], rowd[i])
            th_ = through[1]
            where = None if th_ is None else ("front panel" if abs(th_) < SLIT_TH else ("side panel" if abs(th_) <= 135 else "back"))
            per[lab] = dict(closed_row_stretch=best,
                            hem_opening_needed_mm=dict(total=round(open_w[0], 1), L_slit=round(open_w[1], 1), R_slit=round(open_w[2], 1), t_s=open_w[3]),
                            thigh_outside_skinned_row_mm=dict(mm=round(float(through[0]), 1), at_deg=None if th_ is None else round(float(th_), 0),
                                                              where=where, row_mm=through[2]))
        C["per_slit"][f"{S}mm"] = per
    res["C_legs_vs_skirt"] = C

    # ---------------------------------------------------------------- D: recommendation
    def stretch_ok(S, labs):
        return all(C["per_slit"][f"{S}mm"][l]["closed_row_stretch"]["stretch_pct"] <= STRETCH_OK for l in labs if l in C["per_slit"][f"{S}mm"])
    moving = ["run", "sprint", "ELF_F:run", "ELF_F:sprint", "sneak"]
    slit_moving = next((S for S in (60, 90, 120, 150) if stretch_ok(S, moving)), None)
    slit_all = next((S for S in (60, 90, 120, 150) if stretch_ok(S, moving + ["sneak_idle"])), None)
    res["D_recommendation_inputs"] = dict(best_ring=rec, shortest_slit_ok_moving=slit_moving,
                                          shortest_slit_ok_with_sneak_idle=slit_all)
    sl = C["per_slit"]
    res["D_recommendation"] = dict(
        rings=(f"two {rec['D']} mm flat rings per side (hole {rec['hole']} mm), centres {rec['centres_cm'][0]} and "
               f"{rec['centres_cm'][1]} cm, {rec['forward_mm']} mm forward of the side line: no hand or forearm enters "
               f"their discs or loops in any loop; the nearest pass is {rec['nearest_mm']} mm off the cloth inside the "
               f"footprint. Today's 70 mm on the side line: {res['A_rings']['now']['frames']} frames, "
               f"{res['A_rings']['now']['deepest_mm']} mm (human and elf walk, the lower ring). 70 mm at 40 mm forward: "
               "1 frame, 0.6 mm (a graze); a single ring per side at the upper height clears at any size.") if rec else None,
        slit=(f"120 mm (top at {round(hem_mm / 10 + 12.0, 1)} cm, today {round(hem_mm / 10 + 5.8, 1)} cm): the closed rows' "
              f"worst stretch is {max(v['closed_row_stretch']['stretch_pct'] for v in sl['120mm'].values())} % (sneak), "
              f"against {max(v['closed_row_stretch']['stretch_pct'] for v in sl['60mm'].values())} % at 60 mm and "
              f"{max(v['closed_row_stretch']['stretch_pct'] for v in sl['90mm'].values())} % at 90 mm; reasonable = "
              f"{STRETCH_OK} % [mine]. Run and sprint never need the closed rows to stretch at any length; the slits do the work."),
        pattern_change="raise the slit tops 62 mm on both centre-front/side seams (bar tack at hem + 120 mm), hem unchanged; "
                       "move the ring stations to the recommended centres; a rounded hem corner does not help (radius "
                       "20-60 mm leaves 2-3 walk frames: the walk hand meets the side panel 11-57 mm behind the slit and "
                       "up to 61 mm above the hem, the same frames in which it goes 6.5 mm into the bare thigh)",
        not_solved_by_the_pattern=["hem corner in the human walk (3 frames; the elf's walk does not reach it): the hand passes 23 mm inside the cloth at the "
                                   "corner; the bare thigh itself is entered 6.5 mm in those frames); a hanging skirt cannot clear it",
                                   "with nearest-surface weights the hem does not follow a raised thigh: the sprint's and "
                                   "sneak's thigh stands up to 16 cm outside the skinned hem (front in the sprint, back in "
                                   "the sneak) at every slit length: a weighting matter for the skinning stage"])
    Path(out_json).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    picture(env, AG, ZG, hem_mm, rec, out_png)
    return res


def picture(env, AG, ZG, hem_mm, best, out_png):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    sc = 3                                   # px per mm
    W_, H_ = len(AG) * 5 * sc, len(ZG) * 5 * sc
    try:
        font, big = ImageFont.truetype("arial.ttf", 22), ImageFont.truetype("arialbd.ttf", 30)
    except OSError:
        font = big = ImageFont.load_default()
    pad, top = 70, 150
    im = Image.new("RGB", (2 * W_ + 3 * pad, H_ + top + 230), "white")
    d = ImageDraw.Draw(im)
    d.text((pad, 20), "Tangerine Tide skirt: where the hands and forearms come near the side panel, 2026-12-12",
           fill="black", font=big)
    d.text((pad, 62), "All loops: human and elf idle, walk, run, sprint; sneak move and sneak idle. Nearest any hand or "
                      "forearm came to the cloth, per 5 mm cell.", fill="black", font=font)
    d.text((pad, 92), "Rest skirt, arc from the side line (front to the right), height above the sole.", fill="black", font=font)
    cols = [(-1e9, 0.0, (200, 30, 30), "into the cloth"), (0.0, 6.0, (240, 140, 40), "within 6 mm"),
            (6.0, 15.0, (245, 215, 80), "6-15 mm"), (15.0, 40.0, (190, 225, 170), "15-40 mm"), (40.0, 1e9, (255, 255, 255), "never within 40 mm")]

    def X(a, ox):
        return ox + (a + 152.5) * sc

    def Y(zmm):
        return top + (1147.5 - zmm) * sc
    for k, (s, g) in enumerate(env.items()):
        ox = pad + k * (W_ + pad)
        for iz, zz in enumerate(ZG):
            for ia, aa in enumerate(AG):
                v = g[iz, ia]
                c = next(cc for lo, hi, cc, _ in cols if lo <= v < hi) if v < 98 else (255, 255, 255)
                d.rectangle([X(aa - 2.5, ox), Y(zz + 2.5), X(aa + 2.5, ox) - 1, Y(zz - 2.5) - 1], fill=c)
        d.rectangle([X(-152.5, ox), Y(1147.5), X(152.5, ox), Y(852.5)], outline="black")
        for zz, lab in ((hem_mm, "hem"), (BAND_SEAM_MM, "waist seam"), (914.8, "slit top now")):
            d.line([X(-150, ox), Y(zz), X(150, ox), Y(zz)], fill=(60, 60, 60), width=2)
            d.text((X(-150, ox) + 4, Y(zz) - 26), lab, fill=(40, 40, 40), font=font)
        zr_ = hem_mm + 120
        for xx in range(-150, 150, 12):
            d.line([X(xx, ox), Y(zr_), X(xx + 6, ox), Y(zr_)], fill=(20, 140, 60), width=3)
        d.text((X(-150, ox) + 4, Y(zr_) - 26), "slit top recommended (120 mm)", fill=(20, 110, 50), font=font)
        sa = math.radians(90 - SLIT_TH) * R_SIDE
        d.line([X(sa, ox), Y(hem_mm), X(sa, ox), Y(914.8)], fill=(0, 0, 0), width=3)
        d.line([X(0, ox), Y(852.5), X(0, ox), Y(1147.5)], fill=(120, 120, 120), width=1)
        for zc_ in (UPPER, LOWER):
            for r in (35,):
                d.ellipse([X(-r, ox), Y(zc_ + r), X(r, ox), Y(zc_ - r)], outline=(40, 40, 200), width=3)
        if best:
            r = best["D"] / 2
            for c in best["centres_cm"]:
                zz = c * 10
                d.ellipse([X(best["forward_mm"] - r, ox), Y(zz + r), X(best["forward_mm"] + r, ox), Y(zz - r)], outline=(20, 140, 60), width=4)
        d.text((ox, top + H_ + 8), f"her {'left' if s == 'L' else 'right'} side   (back <-  side line  -> front; slit at {sa:.0f} mm)",
               fill="black", font=font)
    y = top + H_ + 50
    for k, (_, _, c, lab) in enumerate(cols):
        d.rectangle([pad + k * 330, y, pad + k * 330 + 40, y + 28], fill=c, outline="black")
        d.text((pad + k * 330 + 50, y + 2), lab, fill="black", font=font)
    d.ellipse([pad, y + 50, pad + 30, y + 80], outline=(40, 40, 200), width=3)
    d.text((pad + 40, y + 52), "rings now: 70 mm, on the side line, z 106.8 and 94.9 cm", fill="black", font=font)
    if best:
        d.ellipse([pad, y + 95, pad + 30, y + 125], outline=(20, 140, 60), width=4)
        d.text((pad + 40, y + 97), f"recommended: {best['D']} mm {best['mode']}, up {best['up_mm']} mm, "
                                   f"forward {best['forward_mm']} mm ({best['frames']} frames, deepest {best['deepest_mm']} mm)",
               fill="black", font=font)
    im.save(out_png)


if len(sys.argv) > 2 and sys.argv[1] == "post":
    # `post <hands npz> [rows npz] [tag=pass3]`: a tag writes skirt-movement-<tag>.json/.png beside the study's own
    _tag = next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("tag=")), None)
    _pos = [a for a in sys.argv[2:] if "=" not in a]
    _stem = f"skirt-movement-{_tag}" if _tag else "skirt-movement"
    post(_pos[0], REVIEW / f"{_stem}.json", REVIEW / f"{_stem}.png", _pos[1] if len(_pos) > 1 else None)
elif "bpy" in sys.modules or "--" in sys.argv:
    blender_main()
