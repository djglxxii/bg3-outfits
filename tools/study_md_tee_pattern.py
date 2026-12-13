"""STUDY COPY (2026-12-12, the MD tee study; not production): tools/tangerine_tide_tee_pattern.py's draft with its
outputs sent to reference/game/tangerine-tide/md/tee-study/<tag>/ and its design numbers overridable:

  python tools/study_md_tee_pattern.py draft tag=E2 set="SLEEVE_MODE='pose';SIDE_TAKE=-6"

New switches (study only): SLEEVE_MODE "block" (the original: width from the bicep + BICEP_GAP, cap height solved to the
armhole) or "pose" (the underarm seam = the body's path from the underarm point to the arm's underside at the sleeve
end, the cap height = the top line's length minus it, the width solved so the cap is the armhole's length).
The original docstring follows.

Tangerine Tide tee: measure the body, draft the flat pattern of a close-fitting V-neck T-shirt and draw the pattern
sheet (stage 2b, references/pattern-drafting.md). No Marvelous Designer, no modelling: the avatar and the flat pieces.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide.blend --python-exit-code 1
      --python tools/tangerine_tide_tee_pattern.py -- measure
          read-only (the workbench is never saved). The HUM_F body in the rest pose with its bust points smoothed into
          a soft bra-cup form (the tee is worn over a bra); the avatar for Marvelous Designer from it
          (reference/game/tangerine-tide/md/tee-avatar.obj: the whole body with its arms, a neck and a closed head,
          and tee-avatar-body.obj: the body alone), and the smoothed body's sections, the TT_Tee clay's seams and the arm's
          sections -> projects/tangerine-tide/pattern/tee-body-sections.json
  python tools/tangerine_tide_tee_pattern.py draft
          tee-measurements.json, tee.json (patternlib), tee-pattern-sheet.png, tee-self-check.json; the self-check on
          stdout. tee-construction.md is written by hand from these numbers.

Why this route (the user, 2026-12-11): the tee cut from our Y2K tee (TT_Tee, tools/create_tangerine_tide_tee.py) kept
two faults that route could not remove (the bust points as nubs with a shelf under the bust; a stepped V edge). The tee
is drafted, sewn and draped in Marvelous Designer instead. TT_Tee is used here only as a measured reference for what
worked: its shoulder seam, armhole seam, side seam, back neck height and sleeve end.

Method. The dress form is the bra-smoothed body's tape-measure line: each horizontal section's convex hull, clipped at
the armhole and the shoulder seam above the underarm, with the hollow under the bust bridged on the tape line (the
front profile's upper convex hull from the waist to the bust, as a tape laid down the body would lie). The front and
back panels are taken off this form by moulage (pattern-drafting.md section 4, "By moulage"): each panel is a grid on
the form between its seam lines, flattened as rigidly as it will go (ARAP, numpy; the fold line held straight), with no
dart (a knit takes the bust's excess in its stretch: measured below). The knit's negative ease is then taken out across
each row. The sleeve is drafted from a set-in sleeve block: its cap is the armhole's length (no cap ease in a knit), its
height follows from the bicep width, its hem from the arm at the sleeve end plus the stand-off.

Axes (Blender, metres): +y front, +x the rig's _L side (the workbench is mirror-handed), z up. Heights are cm above
the sole. Pattern pieces in mm, seen from outside (patternlib's convention, as the skirt).

Numbers: [measured] on the workbench body (bra-smoothed); [TT] measured on the TT_Tee clay, which passed review for
these lines; [brief] the orchestrator's brief / pieces.json v8; [block] how such garments are cut (source named);
[mine] this draft's own choice, unconfirmed.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "projects/tangerine-tide/pattern"
MD_DIR = ROOT / "reference/game/tangerine-tide/md"
SECTIONS = OUT / "tee-body-sections.json"
import os
STUDY = ROOT / "reference/game/tangerine-tide/md/tee-study" / os.environ.get("TEE_STUDY_ROUND", "")   # [round 2]
OUT_W = STUDY / "scratch"          # set per tag in __main__ [study]
SLEEVE_MODE = "block"
UNDER_EXTRA = 0.0                 # mm added to the pose-mode underarm seam [study]
CAP_H = 117.0                     # SLEEVE_MODE "cap": the cap height asked for, width solved to the armhole [study]
SHOULDER_FWD = 0.0                # [study round 2] mm the shoulder seam is moved forward on the flat: the front's neck and
#                                   shoulder points lowered, the back's raised by as much (front armhole shorter, back longer)
ACROSS_F_ADD = 0.0                # [study round 2] mm added to the front armhole's half width half way up (less scoop: a
#                                   shorter front armhole when the front is widened over the bust)
BAND_RATIO = 0.0                  # [study round 3] a real neckband: 0 = none (the plain edge, the band painted); else the
#                                   body's neck cut back to the painted band's inner line and a straight band, its seam edge
#                                   BAND_RATIO x the neck seam line, V_BAND_W wide (outer layer; its free edge is the fold),
#                                   mitred at the V (its two ends sewn together on the centre front)
BAND_GAP = 6.0                    # [study round 3] mm the band is placed short of the body's cut edge (touching edges weld)
FB_EXTRA = 0.0                    # [study round 3] mm moved from each back half to each front half above the split blend
V_PRECURVE = 0.0                  # [study round 2] mm the V edge is bowed toward the opening at its middle on the flat
SPLIT_BLEND = None                # [study round 2] (z0, z1) cm: with FB_SPLIT "form", the constant FB_DIFF below z0, the
#                                   form's own split above z1, blended between; None = the form's split at every height
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))

BODY = "HUM_F_NKD_Body_A_Mesh"
NIPPLE_GUESS = (0.0885, 0.158, 1.3895)      # close-fitting.md section 2 [measured there]
CUP_CORE, CUP_EDGE = 0.008, 0.018           # m: fully smoothed within 8 mm of the apex, nothing moved past 18 mm [mine;
#                                             the points stand about 5 mm proud and about 8 mm wide, brief]
CUP_FIT = (0.011, 0.026)                    # m: the ring the cup's quadratic is fitted on [mine]
Z0, Z1, DZ = 112.0, 158.0, 0.5              # section heights, cm above the sole
ARM_S = [s / 1000 for s in range(0, 181, 5)]  # m along the arm axis from the shoulder joint
TAGS = dict(front=60, back=61, sleeve=62, lip=71)     # TT_Tee's TT_Region [tools/create_tangerine_tide_tee.py]


def write_obj(path, V, F, name):
    """V in Blender metres -> MD's frame (x, z, y); the swap mirrors, so faces are reversed (as
    tools/tangerine_tide_md_skirt.py and tools/kunoichi_md_top.py)."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in F]
    path.write_text("\n".join(lines) + "\n")


# ===================================================================================================== measure (Blender)
def bra_cups(V, N):
    """The bust points smoothed into a soft bra-cup form: about each apex, a quadratic h(u, v) along the apex's normal
    is fitted to the skin on a ring CUP_FIT round it, and the skin within CUP_EDGE is moved onto it, fully within
    CUP_CORE, eased out (smoothstep) to nothing at CUP_EDGE. Only front-facing points of the breast move. Returns the new
    vertices and a report."""
    import numpy as np
    V2 = V.copy()
    rep = {}
    for side, sx in (("L", 1.0), ("R", -1.0)):
        g = np.array(NIPPLE_GUESS) * np.array([sx, 1, 1])
        near = np.linalg.norm(V - g, axis=1) < 0.012
        # the apex: the vertex standing farthest out of the ring 8-14 mm round it, along the local normal
        cand = np.flatnonzero(near)
        n0 = N[np.linalg.norm(V - g, axis=1) < 0.015].mean(0)
        n0 /= np.linalg.norm(n0)
        best, apex = -1e9, None
        for i in cand:
            d = np.linalg.norm(V - V[i], axis=1)
            ring = (d > 0.008) & (d < 0.014) & (N @ n0 > 0.3)
            if ring.sum() < 4:
                continue
            h = (V[i] - V[ring]) @ n0
            if h.mean() > best:
                best, apex = h.mean(), i
        A = V[apex]
        n = N[np.linalg.norm(V - A, axis=1) < 0.015].mean(0)
        n /= np.linalg.norm(n)
        e1 = np.cross([0, 0, 1.0], n)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(n, e1)
        D = V - A
        u, v, h = D @ e1, D @ e2, D @ n
        r = np.hypot(u, v)
        front = (N @ n > 0.3) & (h > -0.04)
        fit = front & (r >= CUP_FIT[0]) & (r <= CUP_FIT[1])
        M = np.c_[np.ones(fit.sum()), u[fit], v[fit], u[fit] ** 2, u[fit] * v[fit], v[fit] ** 2]
        c = np.linalg.lstsq(M, h[fit], rcond=None)[0]
        f = c[0] + c[1] * u + c[2] * v + c[3] * u * u + c[4] * u * v + c[5] * v * v
        r3 = np.linalg.norm(D, axis=1)                           # the patch is a ball round the apex: nothing past it moves
        t = np.clip((CUP_EDGE - r3) / (CUP_EDGE - CUP_CORE), 0, 1)
        w = t * t * (3 - 2 * t) * front
        dh = w * (f - h)
        V2 += dh[:, None] * n[None, :]
        moved = np.abs(dh) > 1e-7
        rep[side] = dict(apex=np.round(A, 4).tolist(), apex_index=int(apex), normal=np.round(n, 3).tolist(),
                         apex_moved_mm=round(float(dh[apex]) * 1000, 2),
                         largest_change_mm=round(float(np.abs(dh).max()) * 1000, 2),
                         inward_most_mm=round(float(dh.min()) * 1000, 2), outward_most_mm=round(float(dh.max()) * 1000, 2),
                         vertices_moved=int(moved.sum()), farthest_moved_from_apex_mm=round(float(np.linalg.norm(V[moved] - A, axis=1).max()) * 1000, 1),
                         fit_ring_points=int(fit.sum()), fit_rms_mm=round(float(np.sqrt(np.mean((M @ c - h[fit]) ** 2))) * 1000, 2))
    return V2, rep


def measure():
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import meshlib as ml

    rig = bpy.data.objects["Armature"]
    body = bpy.data.objects[BODY]
    me = body.data
    assert all(abs(body.matrix_world[i][j] - (i == j)) < 1e-9 for i in range(4) for j in range(4))
    V = np.array([v.co[:] for v in me.vertices])                  # base mesh: the rest pose
    N = np.array([v.normal[:] for v in me.vertices])
    F = [tuple(p.vertices) for p in me.polygons]
    sole = float(V[:, 2].min())
    VS, cups = bra_cups(V, N)
    outside = ~np.zeros(len(V), bool)
    for side in ("L", "R"):
        A = np.array(cups[side]["apex"])
        outside &= np.linalg.norm(V - A, axis=1) > CUP_EDGE
    still = float(np.abs(VS - V)[outside].max())
    cups["outside_the_patches_moved_mm"] = round(still * 1000, 6)
    cups["patch_radius_mm"] = CUP_EDGE * 1000
    print("OUT bra cups", json.dumps(cups), flush=True)

    # ---------------------------------------------------------------- the avatar for MD: body + neck + closed head
    MD_DIR.mkdir(parents=True, exist_ok=True)
    write_obj(MD_DIR / "tee-avatar-body.obj", VS, F, "avatar")
    AV, AF = [tuple(p) for p in VS], [list(f) for f in F]
    NF = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
    zs = [z for z in NF.Z if 1.50 <= z <= 1.68]
    n_, base = 72, len(AV)
    for z in zs:
        for k in range(n_):
            AV.append(tuple(NF.point(z, 360 * k / n_, NF.rad_at(z, 360 * k / n_))))
    for i in range(len(zs) - 1):
        for k in range(n_):
            a, b = base + i * n_ + k, base + i * n_ + (k + 1) % n_
            AF.append([a, a + n_, b + n_, b])
    z_top, cyt = zs[-1], NF.cy_at(zs[-1])
    c = (0.0, cyt + .012, z_top + .085)
    rx, ry, rz, nu, nv = .075, .095, .11, 36, 18            # HUM_F's head about 15 cm wide [tools/kunoichi_md_top.py]
    hb = len(AV)
    for j in range(1, nv):
        t = math.pi * j / nv
        for k in range(nu):
            a = 2 * math.pi * k / nu
            AV.append((c[0] + rx * math.sin(t) * math.sin(a), c[1] + ry * math.sin(t) * math.cos(a), c[2] + rz * math.cos(t)))
    top, bot = len(AV), len(AV) + 1
    AV += [(c[0], c[1], c[2] + rz), (c[0], c[1], c[2] - rz)]
    for j in range(nv - 2):
        for k in range(nu):
            a, b = hb + j * nu + k, hb + j * nu + (k + 1) % nu
            AF.append([a, b, b + nu, a + nu])
    for k in range(nu):
        AF.append([top, hb + (k + 1) % nu, hb + k])
        AF.append([bot, hb + (nv - 2) * nu + k, hb + (nv - 2) * nu + (k + 1) % nu])
    write_obj(MD_DIR / "tee-avatar.obj", AV, AF, "avatar")
    print(f"OUT avatar {len(AV)} vertices, {len(AF)} faces (body {len(VS)}), neck field z {zs[0]:.3f}..{zs[-1]:.3f}",
          flush=True)

    # ---------------------------------------------------------------- the smoothed body's horizontal sections
    ARM_KEYS = ("Shoulder", "Elbow", "Wrist", "Finger")
    armg = {g.index for g in body.vertex_groups if any(k in g.name for k in ARM_KEYS)}
    armw = np.array([sum(e.weight for e in v.groups if e.group in armg) for v in me.vertices])
    E = np.array(sorted({tuple(sorted(e)) for e in me.edge_keys}))
    a3, b3 = VS[E[:, 0]], VS[E[:, 1]]
    sections = []
    for zc in np.round(np.arange(Z0, Z1 + DZ / 2, DZ), 2):
        h = sole + zc / 100
        m = (a3[:, 2] - h) * (b3[:, 2] - h) < 0
        t = (h - a3[m, 2]) / (b3[m, 2] - a3[m, 2])
        p = a3[m] + (b3[m] - a3[m]) * t[:, None]
        w = armw[E[m, 0]] + (armw[E[m, 1]] - armw[E[m, 0]]) * t
        sections.append(dict(z=float(zc), pts=np.round(np.c_[p[:, :2] * 1000, w], 2).tolist()))

    # ---------------------------------------------------------------- the TT_Tee clay's seams and open edges (outer layer)
    tt = bpy.data.objects["TT_Tee"]
    tme = tt.data
    att = tme.attributes["TT_Region"]
    TV = np.array([v.co[:] for v in tme.vertices]) @ np.array(tt.matrix_world)[:3, :3].T + np.array(tt.matrix_world)[:3, 3]
    assert att.domain == "FACE", att.domain
    tag = np.array([d.value for d in att.data])
    ef = {}
    for p in tme.polygons:
        for ek in p.edge_keys:
            ef.setdefault(ek, []).append(p.index)
    bvh = BVHTree.FromPolygons([Vector(q) for q in VS], F)
    keep = {TAGS["front"], TAGS["back"], TAGS["sleeve"]}
    segs = {}
    for ek, fs in ef.items():
        if len(fs) != 2:
            continue
        t1, t2 = sorted(int(tag[f]) for f in fs)
        if t1 == t2 or t1 not in keep or (t2 not in keep and t2 != TAGS["lip"]):
            continue
        a, b = TV[ek[0]], TV[ek[1]]
        skin = [bvh.find_nearest(Vector(q))[0][:] for q in (a, b)]
        segs.setdefault(f"{t1}|{t2}", []).append(np.round(np.r_[a, b, skin[0], skin[1]] * 1000, 2).tolist())
    print("OUT TT seams", {k: len(v) for k, v in segs.items()}, flush=True)

    # ---------------------------------------------------------------- the arm's sections, perpendicular to its axis (_L)
    bones = rig.data.bones
    J = np.array((rig.matrix_world @ bones["Shoulder_L"].head_local)[:])
    EL = np.array((rig.matrix_world @ bones["Elbow_L"].head_local)[:])
    ax = (EL - J) / np.linalg.norm(EL - J)
    up = np.array([0, 0, 1.0]) - ax[2] * ax
    up /= np.linalg.norm(up)
    side = np.cross(ax, up)
    VA = VS
    da, db = (VA[E[:, 0]] - J) @ ax, (VA[E[:, 1]] - J) @ ax
    arm_sections = []
    for s in ARM_S:
        m = (da - s) * (db - s) < 0
        t = (s - da[m]) / (db[m] - da[m])
        p = VA[E[m, 0]] + (VA[E[m, 1]] - VA[E[m, 0]]) * t[:, None]
        w = armw[E[m, 0]] + (armw[E[m, 1]] - armw[E[m, 0]]) * t
        q = p - (J + s * ax)
        arm_sections.append(dict(s_mm=round(s * 1000, 1), pts=np.round(np.c_[q @ side * 1000, q @ up * 1000, w,
                                                                                p * 1000], 2).tolist()))

    # ---------------------------------------------------------------- the body's open top edge: the neck's base
    cnt = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
    open_e = [k for k, c_ in cnt.items() if c_ == 1]
    neck_e = [k for k in open_e if V[k[0], 2] > 1.4 and V[k[1], 2] > 1.4]

    data = {"about": "Tangerine Tide tee: the HUM_F body in the rest pose (base mesh) with its bust points smoothed to a "
                     "bra-cup form, read from reference/game/workbench/tangerine-tide.blend by "
                     "tools/tangerine_tide_tee_pattern.py measure (read-only). sections: horizontal slices, points "
                     "[x mm, y mm, arm weight]. tt_seams: TT_Tee's seams and open edges between outer faces of two "
                     "regions (60 front, 61 back, 62 sleeve, 71 lip), each segment [cloth a xyz, cloth b xyz, skin a, skin "
                     "b] in mm. arm: slices perpendicular to the _L arm's axis (shoulder joint to elbow), points [across "
                     "mm, up mm, arm weight, x, y, z mm]. All measured.",
            "sole_world_z_m": round(sole, 5), "armature_pose_position_in_file": rig.data.pose_position,
            "bra_cups": cups, "sections": sections, "tt_seams": segs,
            "arm": dict(joint_mm=np.round(J * 1000, 2).tolist(), elbow_mm=np.round(EL * 1000, 2).tolist(),
                        axis=np.round(ax, 5).tolist(), up=np.round(up, 5).tolist(), side=np.round(side, 5).tolist(),
                        sections=arm_sections),
            "neck_base_edges_mm": [np.round(np.r_[VS[a], VS[b]] * 1000, 2).tolist() for a, b in neck_e]}
    OUT.mkdir(parents=True, exist_ok=True)
    SECTIONS.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    print("OUT sections", SECTIONS, len(sections), "heights; sole", round(sole, 5), flush=True)


if "bpy" in sys.modules and "--" in sys.argv and "measure" in sys.argv[sys.argv.index("--") + 1:]:
    measure()
    sys.exit(0)


# ===================================================================================================== draft (plain Python)
# Stations [brief, pieces.json v8 and the orchestrator's brief, 2026-12-12]
HEM_Z = 115.9                 # the tee's turned hem (its fold), 20 mm inside the skirt's waistband [brief]
TUCK_Z = 117.9                # the skirt's waistband top: the visible tee ends here [brief]
BAND_TOP_Z = 120.0            # the painted hem band's top [brief]
STRIPES_Z = (133.3, 130.1, 126.8, 123.5)    # painted stripe centres [brief]
STRIPE_W = 8.0                # mm [pieces.json tee_body targets]
V_BAND_W = 20.0               # mm, the painted neck band inside the V edge [brief]
V_BAND_Z = 143.5              # its lower point [brief]
# Design numbers [mine unless marked]
YC = -10.0                    # mm: the polar axis (x = 0, y = YC) the form's radii are taken about [mine; inside every section]
DTH = 0.5                     # deg between rays
BRIDGE = dict(theta=(80.0, 100.0), z=(123.0, 153.0))  # the tape bridges the hollows of the front, vertically: under the
#                               bust and between the bust and the shoulder; full within 80 deg of the centre front, none
#                               past 100 (the side); from the waist to the shoulder [mine]
EASE_KEYS = [(HEM_Z, -0.02), (TUCK_Z, -0.02), (124.0, -0.03), (133.0, -0.03), (139.6, -0.04), (143.0, -0.02),
             (147.0, 0.0), (160.0, 0.0)]
#                             width ease off the dress form by height: a fitted women's tee in cotton jersey, a little
#                             negative ease, most at the bust, none at the shoulders and the armhole's top (their seams
#                             are stabilised, so they keep their length) [mine; a compression top would be -10 to -15%]
EASE_V = 0.0                  # length ease: none [mine]
M_COLS = 24                   # grid columns across a half panel
ROW_DZ, ROW_DZ_TOP = 0.5, 0.25  # cm between grid rows; finer over the shoulder [mine]
SLEEVE_S = (100.0, 112.0)     # mm along the arm's axis from the shoulder joint to the sleeve's hem, top and under: TT's
#                               89 and 105 made a little longer, as the source's [mine]
SLEEVE_GAP = 7.5              # mm the hem stands off the arm (TT 5.0-6.4; the source's a little looser) [mine]
BICEP_GAP = 6.5               # mm the sleeve stands off the arm at the underarm line [mine]. Drape v5c (2026-12-12) tried 3.0,
#                               which raises the cap from 66.7 to 86.9 mm at the same cap length: the folds under the arm
#                               stayed (6.6 mm against 7.5), the sleeve came out tighter (+9.9% across) and 8 mm shorter;
#                               reverted. The cap height follows the bicep width closely here (0.0 gives 100.7 mm).
BICEP_S = (40.0, 60.0)        # mm: the arm's girth at the underarm line taken as its largest over this span [mine]
CAP_EASE = 0.0                # mm eased into the cap: none, a knit's cap is sewn flat [block: FreeSewing Teagan,
#                               "Sleevecap ease" default 0%]
CAP_SHAPE = dict(front=(0.36, 0.48), back=(0.28, 0.52))   # the cap's S-curve: its tangent handles at the underarm and at
#                               the top, as fractions of the half's width (front scooped deeper) [mine]
ALLOW = dict(body_hem=20.0, sleeve_hem=15.0, neck=10.0)   # mm turned under at each free edge: not in the outlines (the
#                               outer layer ends at the fold) [sleeve 15: pieces.json tee_sleeves; others mine]
# The block (2026-12-12): drafted from the measurements, the knit's stretch taking the bust [all mine unless marked]
FABRIC = ("cotton jersey with a little elastane (about 5 %): comfortable stretch about 40-50 % across the grain, "
          "20-30 % along it [assumed; the MD fabric is chosen to match]")
STRETCH_KEYS = [(115.9, 0.065), (117.9, 0.065), (120.0, 0.06), (123.0, 0.06), (126.8, 0.05), (130.1, 0.03),
                (132.0, 0.01), (133.3, 0.02), (136.0, 0.08), (138.0, 0.13), (139.63, 0.15), (140.7, 0.15)]
#                             how much the cloth stretches round the dress form (the tape, bridged under the bust) at each
#                             height: 5-8 % at the waist and high hip so it stays on under the waistband, about 0 at the
#                             underbust where it bridges, 12-18 % round the bust [coordinator's targets; the keys mine]
FB_DIFF = 16.0                # mm the front's half width exceeds the back's at every height (front 52 % of the bust);
#                               used when FB_SPLIT is "constant". Drapes v1, v2, v4: 16 (the front took 21.5-23 % across
#                               the bust and 8-9 % in the stripe zone, the back 2 % and 4 %). Drape v3: 32 (the drape's
#                               equal-stretch split in the stripe zone, 23, and at the bust, 51, between them): the front
#                               still took 20.6 % at the bust, the side seam moved back 2 deg, the rows did not change
#                               [measure-v3.json]; so back to 16
FB_SPLIT = "constant"         # "constant" (drapes v1-v4). "form" (tried in the draft 2026-12-12, not draped): the front's half width exceeds the back's by the form's own
#                               front-minus-back half arc (split at the side seam) / (1 + the stretch there), so front and
#                               back stretch alike at every height and the side seam stays where it is put. Drape v1 (16 mm
#                               everywhere): the front took 21.5 % across the bust and the back 2 %, the back 12.8 % at the
#                               waist and the front 7.4 %; rows rose 12-16 mm at the side seams, folds under the bust at the
#                               side, the hem 8 mm high at the seams [measured, reference/game/tangerine-tide/md/tee/measure-v1.json].
#                               "form" made the front's side seam 11 mm longer than the back's below 134 (it slants out more
#                               from the waist to the bust), so the rows would step at the seam: not used
FBA_LEN = 0.0                 # mm extra front length over the bust, eased into the back's side seam [0-15 allowed].
#                               Drape v1 (10): the back's 73 mm above the notch was stretched to the front's 83 (14 %), which
#                               lifted the seam: rows 12-16 mm high at the side seams, horizontal folds under the arm. Drape
#                               v2: 0, to measure the lift without it: the rows at the seams stayed as high (+13-17 mm), the
#                               front's rows rose 3 mm; v3, v4: back to 10 [measure-v1.json, measure-v2.json, tee-drape-v1.json].
#                               Drape v6b (hem held at 115.9): 0, the coordinator's step (a) for the folds under the arm
FBA_Z = (134.0, None)         # the extra length goes in between 134 (above the stripes, so they stay smooth) and the underarm
ACROSS_IN = 18.0              # mm the back armhole curves in from the shoulder point half way down (a block's 15-20 mm;
#                               the armhole seam now sits on the shoulder's edge, so the old across-back arc no longer applies)
FRONT_SCOOP = 6.0             # mm the front armhole scoops in further than the back's at half its height
V_LEN_ALLOW = -0.034          # the V's lengthwise stretch allowance (the front pulled up over the bust and shortened by
#                               its widthwise stretch roughly cancel; tune on the drape) [0 in v1: the band's point at 143.9,
#                               4 mm above 143.5; v3 and v4: -0.015, about 4.5 mm lower on the flat; v3's point 143.69; v5i on the bra
#                               form: 143.18 at -0.015, so -0.026 for drape v6 (2026-12-12); v6a, hem held at 115.9 (3 mm
#                               lower than v5i's): 142.95 (v5i re-measured 142.96); kept for v6b, as FBA_LEN 0 also shortens the front above 134;
#                               v6b: 143.30, so -0.034 for v6c]
SIDE_TAKE = 8.0               # mm both side seams are shortened between SIDE_TAKE_Z and the underarm (the underarm point
#                               lowered on the flat, the armhole deepened to match, the sleeve's cap solved to it), so the side
#                               is under light lengthwise tension when the hem is held [coordinator 2026-12-12, step (b): 5-10
#                               mm; 8 mine]. Drapes v6a (FBA 10) and v6b (FBA 0), hem held at 115.9: folds under the arm 5.5-6.5
#                               mm deep at z 133-135 [measure-v6a.json, measure-v6b.json]
SIDE_TAKE_Z = 123.0           # cm: the shortening starts at the waist and grows to SIDE_TAKE at the underarm [mine]
SWAY_CB = 7.0                 # mm taken out of the centre back between the hem and SWAY_Z, tapering to nothing at the side
#                               seams (a swayback wedge; drape v5i: a 3.6 mm horizontal fold across the small of the back
#                               at z 126.7, the back compressed 6 % lengthwise there) [coordinator 2026-12-12: 6-8 mm]
SWAY_Z = 128.0                # cm: the wedge's top (just above the fold) [mine]
CAP_SHAPE_BLOCK = (0.32, 0.50)  # one S-curve for both cap halves (a symmetric-ish knit cap)
SNP_X = 55.0                  # mm: the side neck point's x, where the body's neck edge (its open top ring) is widest and the
#                               shoulder's top line starts [measured: the ring's lateral points x 50-56, z 157.0-157.3]
SP_X = 162.0                  # mm: the shoulder point (the acromion's end), where the shoulder's top turns down to the arm
#                               (slope under 10 deg to x 160, 35-40 deg past 165) [measured]
NECK_OUT = 20.0               # mm the neck point sits out from the side neck point along the shoulder line [mine; 15 asked,
#                               20 because this body's neck base is narrow, 11 cm]
Z_CB_NECK = 155.5             # cm: the back neck edge at the centre back, at the neck's base [measured: the body's neck
#                               ring, z 155.8-155.9 at x 22-46]
BACK_NECK_DEPTH = 20.0        # mm the back neck curves down at the centre back [coordinator]. Drape v1 (20): the edge
#                               rode up level with the neck points (CB 156.1, planned 153.5) and the back's rows were 7-12 mm
#                               low at the CB; v2 (30): the edge at 155.2, 10.6 mm off the nape, the rows no higher; v3, v4: 20
SEAM_COL = [(214, 39, 40), (31, 119, 180), (44, 160, 44), (148, 103, 189), (255, 127, 14), (23, 190, 207),
            (227, 119, 194), (140, 86, 75), (188, 189, 34), (90, 90, 90)]


def arap(V3, F, fixx, fixy, U0, iters=400, w=None):
    """Take a grid on the form off flat, as rigidly as it will go (ARAP: each triangle's best rotation, then a
    cot-weighted Laplacian solve), with the points in fixx / fixy ({index: value}) held at those flat x / y; U0 the
    start."""
    import numpy as np
    n = len(V3)
    P = V3[F]
    e1 = P[:, 1] - P[:, 0]
    l1 = np.linalg.norm(e1, axis=1)
    e1 = e1 / l1[:, None]
    nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    e2 = np.cross(nn, e1)
    e2 /= np.linalg.norm(e2, axis=1)[:, None]
    X = np.zeros((len(F), 3, 2))
    X[:, 1, 0] = l1
    X[:, 2, 0] = ((P[:, 2] - P[:, 0]) * e1).sum(1)
    X[:, 2, 1] = ((P[:, 2] - P[:, 0]) * e2).sum(1)
    cot = np.zeros((len(F), 3))                       # half the cot of the angle opposite edge (i, i+1)
    for i in range(3):
        a, b, c_ = i, (i + 1) % 3, (i + 2) % 3
        u, v = X[:, a] - X[:, c_], X[:, b] - X[:, c_]
        cr = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0])
        cot[:, i] = np.clip((u * v).sum(1) / np.maximum(cr, 1e-12), 1e-3, 1e3) / 2
    if w is not None:                                 # per-triangle stiffness: soft where the knit is to stretch
        cot *= np.asarray(w, float)[:, None]
    L = np.zeros((n, n))
    for i in range(3):
        a, b = F[:, i], F[:, (i + 1) % 3]
        np.add.at(L, (a, a), cot[:, i])
        np.add.at(L, (b, b), cot[:, i])
        np.add.at(L, (a, b), -cot[:, i])
        np.add.at(L, (b, a), -cot[:, i])
    sol = []
    for d, fx in ((0, fixx), (1, fixy)):
        fi = np.array(sorted(fx), int)
        fr = np.setdiff1d(np.arange(n), fi)
        sol.append((fr, fi, np.array([fx[i] for i in fi]), np.linalg.inv(L[np.ix_(fr, fr)]), L[np.ix_(fr, fi)]))
    U = np.array(U0, float).copy()
    for d, (fr, fi, val, Li, Lc) in enumerate(sol):
        U[fi, d] = val
    move = 0.0
    for it in range(iters):
        Y = U[F]
        Cv = np.zeros((len(F), 2, 2))
        for i in range(3):
            a, b = i, (i + 1) % 3
            Cv += cot[:, i, None, None] * np.einsum("ti,tj->tij", Y[:, a] - Y[:, b], X[:, a] - X[:, b])
        Uu, _, Vt = np.linalg.svd(Cv)
        det = np.linalg.det(Uu @ Vt)
        Uu[det < 0, :, 1] *= -1
        Rt = Uu @ Vt
        B = np.zeros((n, 2))
        for i in range(3):
            a, b = i, (i + 1) % 3
            rd = np.einsum("tij,tj->ti", Rt, X[:, a] - X[:, b]) * cot[:, i, None]
            np.add.at(B, F[:, a], rd)
            np.add.at(B, F[:, b], -rd)
        Un = U.copy()
        for d, (fr, fi, val, Li, Lc) in enumerate(sol):
            Un[fr, d] = Li @ (B[fr, d] - Lc @ val)
        move = float(np.abs(Un - U).max())
        U = Un
        if move < 1e-4:
            break
    E = {(min(a, b), max(a, b)) for f in F for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}
    E = np.array(sorted(E))
    strain = np.linalg.norm(U[E[:, 0]] - U[E[:, 1]], axis=1) / np.linalg.norm(V3[E[:, 0]] - V3[E[:, 1]], axis=1) - 1
    Y = U[F]
    area = 0.5 * ((Y[:, 1, 0] - Y[:, 0, 0]) * (Y[:, 2, 1] - Y[:, 0, 1]) - (Y[:, 1, 1] - Y[:, 0, 1]) * (Y[:, 2, 0] - Y[:, 0, 0]))
    return U, dict(iterations=it + 1, last_move_mm=round(move, 5), flipped=int((area <= 0).sum()), E=E, strain=strain)


def draft():
    import numpy as np
    import patternlib as pl

    S = json.loads(SECTIONS.read_text(encoding="utf-8"))
    sole = S["sole_world_z_m"] * 1000.0
    TH = np.arange(0, 360, DTH)
    DIR = np.c_[np.sin(np.radians(TH)), np.cos(np.radians(TH))]
    C = np.array([0.0, YC])
    NA = int(round(180 / DTH)) + 1                                 # theta 0..180 inclusive

    def theta_of(xy):
        xy = np.asarray(xy, float)
        return np.degrees(np.arctan2(xy[..., 0] - C[0], xy[..., 1] - C[1])) % 360

    # ------------------------------------------------------------------ TT_Tee's seams, on the skin, +x side (mirrored in)
    def seam_pts(key):
        A = np.array(S["tt_seams"][key])
        Pc, Ps = np.r_[A[:, 0:3], A[:, 3:6]], np.r_[A[:, 6:9], A[:, 9:12]]
        for P in (Pc, Ps):
            P[:, 0] = np.abs(P[:, 0])
            P[:, 2] = (P[:, 2] - sole) / 10                        # cm above the sole
        return Pc, Ps

    def by_z(P):
        P = P[np.argsort(P[:, 2])]
        _, idx = np.unique(np.round(P[:, 2], 3), return_index=True)
        return P[idx]

    sh_c, sh_s = seam_pts("60|61")
    sh_c, sh_s = sh_c[sh_c[:, 2] > 145], sh_s[sh_s[:, 2] > 145]
    af_c, af_s = seam_pts("60|62")
    ab_c, ab_s = seam_pts("61|62")
    bn_c, bn_s = seam_pts("61|71")
    bn_c, bn_s = bn_c[bn_c[:, 2] > 150], bn_s[bn_s[:, 2] > 150]
    se_c, _ = seam_pts("62|71")
    SH, AF, AB, BN = by_z(sh_s), by_z(af_s), by_z(ab_s), by_z(bn_s)
    z_ua = float(min(AF[0, 2], AB[0, 2]))                          # the armhole's lowest point [TT, on the skin]
    UA = (AF[0] if AF[0, 2] <= AB[0, 2] else AB[0]).copy()
    z_sp, SP = float(SH[0, 2]), SH[0].copy()                       # the shoulder seam's outer end, the armhole's top [TT]
    z_np, NP = float(SH[-1, 2]), SH[-1].copy()                     # its neck end [TT]
    z_bn = float(BN[0, 2])                                         # the back neck edge at the centre back [TT]

    def interp_seam(P, z):
        return np.array([np.interp(z, P[:, 2], P[:, 0]), np.interp(z, P[:, 2], P[:, 1])])

    def seam_theta(P, z):
        return float(theta_of(interp_seam(P, z)))

    # ------------------------------------------------------------------ the dress form: radii R[z][theta]
    secs = [s for s in S["sections"] if s["z"] <= z_np + 0.6]
    ZS = np.array([s["z"] for s in secs])

    def ray_hull(H):
        P0 = np.asarray(H, float)
        Ev = np.roll(P0, -1, 0) - P0
        q = P0 - C
        out = np.zeros(len(DIR))
        for k, d in enumerate(DIR):
            den = -d[0] * Ev[:, 1] + d[1] * Ev[:, 0]
            with np.errstate(divide="ignore", invalid="ignore"):
                r = (-q[:, 0] * Ev[:, 1] + q[:, 1] * Ev[:, 0]) / den
                u = (d[0] * q[:, 1] - d[1] * q[:, 0]) / den
            ok = (np.abs(den) > 1e-12) & (r > 0) & (u >= -1e-9) & (u <= 1 + 1e-9)
            out[k] = r[ok].max() if ok.any() else np.nan
        bad = np.isnan(out)
        if bad.any():                                  # the axis outside a section (above the neck point): fill round
            out[bad] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), out[~bad], period=len(out))
        return out

    def torso_points(s):
        P = np.array(s["pts"])
        z = s["z"]
        xy, w = P[:, :2], P[:, 2]
        if z <= z_ua:
            return xy[(w < 0.5) & (np.abs(xy[:, 0]) < 200)]
        keep = np.abs(xy[:, 0]) < 260
        extra = []
        for sx in (1.0, -1.0):
            side = xy[:, 0] * sx > 0
            if z <= z_sp:
                f, b = interp_seam(AF, z) * [sx, 1], interp_seam(AB, z) * [sx, 1]
                e = b - f
                cr = lambda p: e[0] * (p[..., 1] - f[1]) - e[1] * (p[..., 0] - f[0])   # noqa: E731
                keep &= ~side | (np.sign(cr(xy)) == np.sign(cr(C)))
                extra += [f, b]
            else:
                qq = interp_seam(SH, min(z, z_np)) * [sx, 1]
                keep &= ~side | (np.abs(xy[:, 0]) <= abs(qq[0]))
                extra += [qq]
        return np.r_[xy[keep], np.array(extra)]

    R0, girth_hull = [], []
    for s in secs:
        H = pl.hull(torso_points(s))
        girth_hull.append(pl.perimeter(H))
        R0.append(ray_hull(H))
    R0 = np.array(R0)
    R0 = (R0 + R0[:, (-np.arange(len(TH))) % len(TH)]) / 2          # left and right averaged
    girth_hull = np.array(girth_hull)

    # the tape down the front bridges the hollow under the bust: each angle's profile's upper convex hull in (z, r)
    R = R0.copy()
    iz = np.flatnonzero((ZS >= BRIDGE["z"][0]) & (ZS <= BRIDGE["z"][1]))
    bridge_depth = np.zeros_like(R)
    for k, t in enumerate(TH):
        tt = min(t, 360 - t)
        if tt > BRIDGE["theta"][1]:
            continue
        wgt = 1.0 if tt <= BRIDGE["theta"][0] else 1 - (tt - BRIDGE["theta"][0]) / (BRIDGE["theta"][1] - BRIDGE["theta"][0])
        pts = np.c_[ZS[iz] * 10, R0[iz, k]]
        up = []
        for p in pts:
            while len(up) >= 2 and ((up[-1][0] - up[-2][0]) * (p[1] - up[-2][1]) - (up[-1][1] - up[-2][1]) * (p[0] - up[-2][0])) >= 0:
                up.pop()
            up.append(p)
        up = np.array(up)
        line = np.interp(pts[:, 0], up[:, 0], up[:, 1])
        bridge_depth[iz, k] = line - R0[iz, k]
        R[iz, k] = R0[iz, k] + wgt * (line - R0[iz, k])
    # smoothed a little (3 deg round, 1 cm up and down), never inside the tape line
    Rs = np.apply_along_axis(lambda r: np.convolve(np.r_[r[-3:], r, r[:3]], np.ones(7) / 7, "valid"), 1, R)
    Rs = np.apply_along_axis(lambda c_: np.convolve(np.pad(c_, 1, mode="edge"), np.ones(3) / 3, "valid"), 0, Rs)
    R = np.maximum(Rs, R)

    def row_R(z, Rm=None):
        Rm = R if Rm is None else Rm
        i = int(np.clip(np.searchsorted(ZS, z) - 1, 0, len(ZS) - 2))
        f = (z - ZS[i]) / (ZS[i + 1] - ZS[i])
        return Rm[i] * (1 - f) + Rm[i + 1] * f

    def row_arc(z, Rm=None):
        """the form's row at z, theta 0..180: points and the arc from the centre front"""
        q = C + row_R(z, Rm)[:NA, None] * DIR[:NA]
        return q, np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]

    def P3(z, theta):
        r = np.interp(theta, TH, row_R(z), period=360)
        t = math.radians(theta)
        return np.array([C[0] + r * math.sin(t), C[1] + r * math.cos(t), z * 10])

    def path_len(P):
        return float(np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum())

    # ------------------------------------------------------------------ landmarks [measured]
    cups = S["bra_cups"]
    apex = np.array(cups["L"]["apex"]) * 1000
    z_apex = round(float((apex[2] - sole) / 10), 2)
    th_apex = float(theta_of(apex[:2]))
    k_apex = int(round(th_apex / DTH))
    sel = (ZS < z_apex) & (ZS > 124)
    z_ub = float(ZS[sel][np.argmax(bridge_depth[sel, k_apex])])     # the underbust fold: where the tape bridges deepest
    zz = ZS[(ZS >= 118) & (ZS <= 130)]
    z_waist = float(zz[np.argmin(np.interp(zz, ZS, girth_hull))])

    # the side seam: a share of the half girth from the centre front, from the underarm point [TT] down to the hip's
    # widest point at the hem, varied linearly with height [mine]
    q_hem, a_hem = row_arc(HEM_Z, R0)
    f_hem = float(a_hem[np.argmax(q_hem[:, 0])] / a_hem[-1])
    q_ua, a_ua = row_arc(z_ua)
    f_ua = float(a_ua[np.argmin(np.linalg.norm(q_ua - UA[:2], axis=1))] / a_ua[-1])

    def side_theta(z):
        f = f_hem + (f_ua - f_hem) * (z - HEM_Z) / (z_ua - HEM_Z)
        q, a = row_arc(z)
        return float(np.interp(f * a[-1], a, TH[:NA]))

    # ------------------------------------------------------------------ the V: straight on the body from the neck point to
    # its point on the centre front, the point placed so the band painted 20 mm inside the edge ends at 143.5
    def cf_down(z_from, dist):
        zs_ = np.arange(z_from, z_from - 10, -0.05)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array([P3(z, 0.0) for z in zs_]), axis=0), axis=1))]
        return float(np.interp(dist, s, zs_))

    def v_line(z_v, z):
        Pv = P3(z_v, 0.0)
        u = (z - z_v) / (z_np - z_v)
        return float(theta_of(Pv[:2] + u * (NP[:2] - Pv[:2])))

    def v_alpha(z_v):
        Pv = P3(z_v, 0.0)
        a_, b_ = P3(z_v + 2.0, v_line(z_v, z_v + 2.0)) - Pv, P3(z_v + 2.0, 0.0) - Pv
        return math.degrees(math.acos(a_ @ b_ / np.linalg.norm(a_) / np.linalg.norm(b_)))

    def band_z(z_v):
        al = v_alpha(z_v)
        return cf_down(z_v, V_BAND_W / math.sin(math.radians(al))), al
    lo, hi = 144.0, 150.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if band_z(mid)[0] > V_BAND_Z else (mid, hi)
    z_v = round((lo + hi) / 2, 3)
    bz, alpha = band_z(z_v)

    # ------------------------------------------------------------------ the half panels on the form, taken off flat
    rows = set(np.round(np.arange(HEM_Z, z_sp - 0.49, ROW_DZ), 3))
    rows |= set(np.round(np.arange(z_sp - 0.5, z_np, ROW_DZ_TOP), 3))
    stations = dict(hem=HEM_Z, tuck=TUCK_Z, band_top=BAND_TOP_Z, waist=z_waist, underbust=z_ub, bust=z_apex,
                    underarm=z_ua, armhole_top=z_sp, v_point=z_v, back_neck=z_bn)
    for k_, z in enumerate(STRIPES_Z):
        stations[f"stripe{k_ + 1}"] = z
        stations[f"stripe{k_ + 1}_top"] = round(z + STRIPE_W / 20, 3)
        stations[f"stripe{k_ + 1}_bottom"] = round(z - STRIPE_W / 20, 3)
    rows |= {round(v, 3) for v in stations.values()}
    rows = np.array(sorted(r for r in rows if HEM_Z <= r < z_np - 0.05))
    # drop rows closer than 1 mm to a station row (they make slivers)
    keep = [r for r in rows if r in {round(v, 3) for v in stations.values()} or
            min(abs(r - v) for v in stations.values()) > 0.1]
    rows = np.array(keep)

    def right_theta(z, front):
        if z <= z_ua + 1e-9:
            return side_theta(z)
        if z <= z_sp + 1e-9:
            return seam_theta(AF if front else AB, z)
        return seam_theta(SH, z)

    def panel(front):
        V3, rowk, fold = [], [], []
        for z in rows:
            q, a = row_arc(z)
            ths = TH[:NA]
            aR = float(np.interp(right_theta(z, front), ths, a))
            if front:
                aL = 0.0 if z <= z_v + 1e-9 else float(np.interp(v_line(z_v, z), ths, a))
                arcs = np.linspace(aL, aR, M_COLS + 1)
            else:
                bL = 0.0 if z <= z_bn + 1e-9 else a[-1] - float(np.interp(seam_theta(BN, z), ths, a))
                arcs = a[-1] - np.linspace(bL, a[-1] - aR, M_COLS + 1)
            th = np.interp(arcs, a, ths)
            r = np.interp(th, TH, row_R(z), period=360)
            pts = np.c_[C[0] + r * np.sin(np.radians(th)), C[1] + r * np.cos(np.radians(th)), np.full(len(th), z * 10)]
            rowk.append(len(V3))
            if z <= (z_v if front else z_bn) + 1e-9:
                fold.append(len(V3))
            V3 += pts.tolist()
        apex_i = len(V3)
        V3.append([NP[0], NP[1], z_np * 10])
        F = []
        for k in range(len(rows) - 1):
            a0, b0 = rowk[k], rowk[k + 1]
            for j in range(M_COLS):
                F += [(a0 + j, a0 + j + 1, b0 + j + 1), (a0 + j, b0 + j + 1, b0 + j)]
        for j in range(M_COLS):
            F.append((rowk[-1] + j, rowk[-1] + j + 1, apex_i))
        return np.array(V3), np.array(F), rowk, fold, apex_i

    def ease(z):
        return float(np.interp(z, [k for k, _ in EASE_KEYS], [e for _, e in EASE_KEYS]))

    # Taking each half panel off flat. Below the underarm line (the torso, with the bust and the stripes) by the
    # skirt's line method: every row keeps its width on the form exactly (times the ease) and every column its length,
    # so the girth at each stripe is set and the hem stays level; the bust's excess shows as the columns over it running
    # longer than the side and the centre, which the knit takes as shear (measured). Above it (the armhole, the
    # shoulder, the neck) by ARAP, its lowest row held where the line method put it.
    P_ = {}
    k_ua = int(np.flatnonzero(np.isclose(rows, z_ua))[0])
    for nm, front in (("front", True), ("back", False)):
        V3, F, rowk, fold, apex_i = panel(front)
        n = len(V3)
        Ue = np.zeros((n, 2))
        bad = 0
        for j in range(M_COLS + 1):
            idx = [rowk[k] + j for k in range(k_ua + 1)]
            P = V3[idx]
            Xs = np.array([float(np.linalg.norm(np.diff(V3[rowk[k]:rowk[k] + j + 1, :2], axis=0), axis=1).sum())
                           * (1 + ease(rows[k])) for k in range(k_ua + 1)])
            L3 = np.linalg.norm(np.diff(P, axis=0), axis=1) * (1 + EASE_V)
            dX = np.diff(Xs)
            bad += int((np.abs(dX) > L3).sum())
            dy = np.sqrt(np.maximum(L3 ** 2 - dX ** 2, 0))
            Ue[idx, 0] = Xs
            Ue[idx, 1] = np.r_[0, np.cumsum(dy)]
        # the upper part: rows k_ua.. and the neck point, un-eased while it is flattened
        sub = np.array(sorted(set(range(rowk[k_ua], n))))
        re = {o: i for i, o in enumerate(sub)}
        Fs = np.array([[re[i] for i in f] for f in F if min(f) >= rowk[k_ua]])
        V3s = V3[sub]
        fixx, fixy = {}, {}
        for j in range(M_COLS + 1):
            i = rowk[k_ua] + j
            fixx[re[i]] = Ue[i, 0] / (1 + ease(rows[k_ua]))
            fixy[re[i]] = Ue[i, 1]
        for i in fold:
            if i >= rowk[k_ua]:
                fixx[re[i]] = 0.0
        U0 = np.zeros((len(sub), 2))
        for k in range(k_ua, len(rows)):
            seg = V3[rowk[k]:rowk[k] + M_COLS + 1]
            U0[re[rowk[k]]:re[rowk[k]] + M_COLS + 1, 0] = np.r_[0, np.cumsum(np.linalg.norm(np.diff(seg[:, :2], axis=0), axis=1))]
            U0[re[rowk[k]]:re[rowk[k]] + M_COLS + 1, 1] = Ue[rowk[k_ua], 1] + (rows[k] - rows[k_ua]) * 10
        U0[re[apex_i]] = U0[re[rowk[-1]]]
        if not front:
            pass
        Us, info = arap(V3s, Fs, fixx, fixy, U0)
        for i_, o in enumerate(sub):
            if o >= rowk[k_ua] + M_COLS + 1:
                Ue[o] = Us[i_] * [1 + ease(V3[o, 2] / 10), 1.0]
        U = Ue / np.c_[[1 + ease(z / 10) for z in V3[:, 2]], np.ones(n)]       # un-eased, for the strain off the form
        E = {(min(a, b), max(a, b)) for f in F for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}
        E = np.array(sorted(E))
        st = np.linalg.norm(U[E[:, 0]] - U[E[:, 1]], axis=1) / np.linalg.norm(V3[E[:, 0]] - V3[E[:, 1]], axis=1) - 1
        Y = Ue[F]
        area = 0.5 * ((Y[:, 1, 0] - Y[:, 0, 0]) * (Y[:, 2, 1] - Y[:, 0, 1]) - (Y[:, 1, 1] - Y[:, 0, 1]) * (Y[:, 2, 0] - Y[:, 0, 0]))
        # shear: the flat angle between each column and its row against the same angle on the form
        sh = []
        for k in range(1, k_ua):
            for j in range(1, M_COLS):
                i, ic, ir = rowk[k] + j, rowk[k + 1] + j, rowk[k] + j + 1
                a3 = math.degrees(math.acos(np.clip(np.dot(V3[ic] - V3[i], V3[ir] - V3[i]) / np.linalg.norm(V3[ic] - V3[i]) / np.linalg.norm(V3[ir] - V3[i]), -1, 1)))
                a2 = math.degrees(math.acos(np.clip(np.dot(Ue[ic] - Ue[i], Ue[ir] - Ue[i]) / np.linalg.norm(Ue[ic] - Ue[i]) / np.linalg.norm(Ue[ir] - Ue[i]), -1, 1)))
                sh.append((a2 - a3, rows[k], j))
        sh = np.array(sh)
        info.update(E=E, strain=st, flipped=int((area <= 0).sum()), too_wide_segments=bad,
                    shear_deg=dict(p5=round(float(np.percentile(sh[:, 0], 5)), 1), p95=round(float(np.percentile(sh[:, 0], 95)), 1),
                                   worst=round(float(sh[np.argmax(np.abs(sh[:, 0])), 0]), 1),
                                   worst_at=dict(z=float(sh[np.argmax(np.abs(sh[:, 0])), 1]), col=int(sh[np.argmax(np.abs(sh[:, 0])), 2]))))
        P_[nm] = dict(V3=V3, F=F, rowk=rowk, fold=fold, apex=apex_i, U=U, Ue=Ue, info=info)
        print(f"OUT {nm}: {n} points; upper part ARAP {info['iterations']} rounds (last move {info['last_move_mm']} mm); "
              f"flipped {info['flipped']}; segments wider than long {bad}; strain off the form p5 {100 * np.percentile(st, 5):+.1f}% "
              f"p95 {100 * np.percentile(st, 95):+.1f}%; shear {info['shear_deg']}", flush=True)

    # ------------------------------------------------------------------ outlines
    def resample(P, step=3.0):
        P = np.asarray(P, float)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        t = np.linspace(0, s[-1], max(2, int(math.ceil(s[-1] / step)) + 1))
        return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]

    def taubin(P, rounds):
        P = P.copy()
        for _ in range(rounds):
            for lam in (0.5, -0.53):
                Q = P.copy()
                Q[1:-1] = P[1:-1] + lam * ((P[:-2] + P[2:]) / 2 - P[1:-1])
                P = Q
        return P

    def bezier(p0, t0, p3, t3, k=0.4, n=60):
        L = np.linalg.norm(p3 - p0)
        p1, p2 = p0 + t0 * k * L, p3 - t3 * k * L
        s = np.linspace(0, 1, n)[:, None]
        return (1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * p1 + 3 * (1 - s) * s ** 2 * p2 + s ** 3 * p3

    def ki(z):
        return int(np.flatnonzero(np.isclose(rows, z))[0])

    def half_runs(nm):
        p = P_[nm]
        U, rowk, apex = p["Ue"], p["rowk"], p["apex"]
        col = lambda j, k0, k1: [U[rowk[k] + j] for k in range(k0, k1 + 1)]   # noqa: E731
        k_ua, k_sp = ki(z_ua), ki(z_sp)
        runs = dict(hem=resample([U[rowk[0] + j] for j in range(M_COLS + 1)]),
                    side=taubin(resample(col(M_COLS, 0, k_ua)), 20),
                    armhole=taubin(resample(col(M_COLS, k_ua, k_sp)), 30),
                    shoulder=taubin(resample(col(M_COLS, k_sp, len(rows) - 1) + [U[apex]]), 10))
        neck_raw = resample([U[apex]] + col(0, ki(z_v if nm == "front" else z_bn), len(rows) - 1)[::-1])
        a_, b_ = neck_raw[0].copy(), neck_raw[-1].copy()
        b_[0] = 0.0
        if nm == "front":
            runs["neck"] = resample([a_, b_])                   # the V: straight
            dd = b_ - a_
            dev = np.abs(dd[0] * (neck_raw[:, 1] - a_[1]) - dd[1] * (neck_raw[:, 0] - a_[0])) / np.linalg.norm(dd)
            info = dict(v_edge_bow_on_the_grid_mm=round(float(dev.max()), 2))
        else:
            # one cubic, square to the fold at the centre back, leaving the neck point as the grid's edge does
            t0 = neck_raw[min(4, len(neck_raw) - 1)] - neck_raw[0]
            cur = bezier(a_, t0 / np.linalg.norm(t0), b_, np.array([-1.0, 0.0]))
            runs["neck"] = resample(cur)
            info = dict(back_neck_redrawn_off_the_grid_mm=round(max(float(np.min(np.linalg.norm(cur - q, axis=1)))
                                                                       for q in neck_raw), 2))
        return runs, info

    def build(name, runs, grain=(0.0, 1.0), notes=None):
        pts, edges = [], {}
        for k, (nm_, run) in enumerate(runs):
            nxt = np.asarray(runs[(k + 1) % len(runs)][1], float)[0]
            assert np.linalg.norm(np.asarray(run, float)[-1] - nxt) < 0.05, (name, nm_)
            i0 = len(pts)
            pts += [tuple(map(float, q)) for q in run][:-1]
            edges[nm_] = (i0, len(pts))
        n = len(pts)
        edges = {k: (a % n, b % n) for k, (a, b) in edges.items()}
        return pl.Piece(name, [tuple(np.round(q, 2)) for q in pts], edges, grain, notes or {})

    def mir(P):
        P = np.asarray(P, float)
        return (P * [-1, 1])[::-1]

    fr, fr_info = half_runs("front")
    bk, bk_info = half_runs("back")
    # seen from outside: the front's right half (her right) at +X, the back's left half at +X; counter-clockwise from
    # the hem's left end
    front = build("front", [("hem", resample(np.r_[mir(fr["hem"])[:-1], fr["hem"]])),
                            ("side_R", fr["side"]), ("armhole_R", fr["armhole"]), ("shoulder_R", fr["shoulder"]),
                            ("v_R", fr["neck"]), ("v_L", mir(fr["neck"])), ("shoulder_L", mir(fr["shoulder"])),
                            ("armhole_L", mir(fr["armhole"])), ("side_L", mir(fr["side"]))],
                  notes={"cut": "1 on the fold (centre front)", "seen": "from outside; her right at +X"})
    back = build("back", [("hem", resample(np.r_[mir(bk["hem"])[:-1], bk["hem"]])),
                          ("side_L", bk["side"]), ("armhole_L", bk["armhole"]), ("shoulder_L", bk["shoulder"]),
                          ("neck", np.r_[bk["neck"][:-1], mir(bk["neck"])]),
                          ("shoulder_R", mir(bk["shoulder"])), ("armhole_R", mir(bk["armhole"])), ("side_R", mir(bk["side"]))],
                 notes={"cut": "1 on the fold (centre back)", "seen": "from outside; her left at +X"})

    # ------------------------------------------------------------------ the sleeve: a set-in sleeve block
    AHf, AHb = front.edge_length("armhole_R"), back.edge_length("armhole_L")
    arm = S["arm"]
    J, ax = np.array(arm["joint_mm"]), np.array(arm["axis"])
    asec = {}
    for s in arm["sections"]:
        P = np.array(s["pts"])
        A = P[(P[:, 2] > 0.5) & (np.hypot(P[:, 0], P[:, 1]) < 80)] if len(P) else P
        if len(A) >= 3:
            asec[s["s_mm"]] = dict(girth=pl.perimeter(pl.hull(A[:, :2])), top=A[np.argmax(A[:, 1]), 3:6],
                                   bottom=A[np.argmin(A[:, 1]), 3:6])
    ss = np.array(sorted(asec))
    arm_g = lambda s: float(np.interp(s, ss, [asec[k]["girth"] for k in ss]))   # noqa: E731
    bicep = max(arm_g(s) for s in np.arange(BICEP_S[0], BICEP_S[1] + 1, 5))
    W = bicep + 2 * math.pi * BICEP_GAP
    s_hem = (SLEEVE_S[0] + SLEEVE_S[1]) / 2
    arm_hem = arm_g(s_hem)
    Wh = arm_hem + 2 * math.pi * SLEEVE_GAP
    SPw = np.array([SP[0], SP[1], SP[2] * 10 + sole])
    top_pts = [SPw] + [asec[s]["top"] for s in ss if (asec[s]["top"] - SPw) @ ax > 5 and s <= SLEEVE_S[0]]
    top_len = path_len(top_pts) + SLEEVE_GAP                       # the sleeve's top line stands off the arm at its end
    UAw = np.array([UA[0], UA[1], UA[2] * 10 + sole])
    bot_pts = [UAw] + [asec[s]["bottom"] for s in ss if (asec[s]["bottom"] - UAw) @ ax > 5 and s <= SLEEVE_S[1]]
    under_len = path_len(bot_pts)

    def cap_half(h, t, half, sign):
        k1, k2 = CAP_SHAPE[half]
        p0, p3 = np.array([sign * W / 2, 0.0]), np.array([t, h])
        dx = p3[0] - p0[0]
        p1, p2 = p0 + np.array([k1 * dx, 0]), p3 - np.array([k2 * dx, 0])
        s = np.linspace(0, 1, 120)[:, None]
        return (1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * p1 + 3 * (1 - s) * s ** 2 * p2 + s ** 3 * p3

    def cap_err(h, t):
        return np.array([pl.perimeter_open(cap_half(h, t, "front", 1)) - (AHf + CAP_EASE / 2),
                         pl.perimeter_open(cap_half(h, t, "back", -1)) - (AHb + CAP_EASE / 2)])
    h, t = 95.0, 0.0
    for _ in range(60):
        e = cap_err(h, t)
        if np.abs(e).max() < 1e-3:
            break
        Jm = np.c_[(cap_err(h + .01, t) - e) / .01, (cap_err(h, t + .01) - e) / .01]
        dh, dt = np.linalg.solve(Jm, -e)
        h, t = h + dh, t + dt
    L_u = top_len - h                                              # the underarm seam: the centre line is the top line's length
    sl = [("hem", resample([(-Wh / 2, 0.0), (Wh / 2, 0.0)], 4.0)),
          ("underarm_front", resample([(Wh / 2, 0.0), (W / 2, L_u)], 4.0)),
          ("cap_front", resample(cap_half(h, t, "front", 1) + [0, L_u], 3.0)),
          ("cap_back", resample(cap_half(h, t, "back", -1)[::-1] + [0, L_u], 3.0)),
          ("underarm_back", resample([(-W / 2, L_u), (-Wh / 2, 0.0)], 4.0))]
    sleeve_L = build("sleeve_L", sl, notes={"cut": "1 + its mirror (sleeve_R)", "seen": "from outside; its front at +X"})
    # the mirror: x flipped, each run reversed, the runs in reverse order, starting from the hem again
    slR = [(n_, mir(r)) for n_, r in sl[::-1]]
    k0 = [n_ for n_, _ in slR].index("hem")
    sleeve_R = build("sleeve_R", slR[k0:] + slR[:k0], notes={"cut": "mirror of sleeve_L", "seen": "from outside; its front at -X"})

    Sm = pl.Seam
    seams = [Sm(("front", "side_L"), ("back", "side_L"), name="1 side seam L"),
             Sm(("front", "side_R"), ("back", "side_R"), name="2 side seam R"),
             Sm(("front", "shoulder_L"), ("back", "shoulder_L"), name="3 shoulder seam L"),
             Sm(("front", "shoulder_R"), ("back", "shoulder_R"), name="4 shoulder seam R"),
             Sm(("front", "armhole_L"), ("sleeve_L", "cap_front"), name="5 armhole front L"),
             Sm(("back", "armhole_L"), ("sleeve_L", "cap_back"), name="6 armhole back L"),
             Sm(("front", "armhole_R"), ("sleeve_R", "cap_front"), name="7 armhole front R"),
             Sm(("back", "armhole_R"), ("sleeve_R", "cap_back"), name="8 armhole back R"),
             Sm(("sleeve_L", "underarm_front"), ("sleeve_L", "underarm_back"), name="9 sleeve seam L"),
             Sm(("sleeve_R", "underarm_front"), ("sleeve_R", "underarm_back"), name="10 sleeve seam R")]
    notes = {"fabric": "white cotton jersey (single knit), stretch across the grain; fitted, a little negative ease",
             "outer_layer": "outlines end at the folds of the turned edges; thickness is added in Blender",
             "allowances_mm (turned under, not in the outlines)": ALLOW,
             "width_ease_by_height_cm": EASE_KEYS, "v_point_z_cm": round(z_v, 2), "v_band_point_z_cm": round(bz, 2),
             "free_edges": "front hem, v_L, v_R; back hem, neck; sleeve hems"}
    pat = pl.Pattern("tangerine-tide tee (outer layer)", [front, back, sleeve_L, sleeve_R], seams, notes)
    problems, seam_rows = pat.check()

    # ------------------------------------------------------------------ rows in the flat: guides and girths
    def flat_row(nm, z, eased=True):
        i0 = P_[nm]["rowk"][ki(z)]
        return P_[nm]["Ue" if eased else "U"][i0:i0 + M_COLS + 1], P_[nm]["V3"][i0:i0 + M_COLS + 1]

    def pattern_girth(z):
        return sum(2 * path_len(flat_row(nm, z)[0]) for nm in ("front", "back"))

    def form_half(z, nm):
        return path_len(flat_row(nm, z)[1][:, :2])

    guides = {nm: {k: flat_row(nm, z)[0] for k, z in stations.items() if z < z_np - 0.05 and np.isclose(rows, z).any()}
              for nm in ("front", "back")}
    chk = {"seams": seam_rows}
    chk["armhole_vs_cap"] = dict(front_armhole=round(AHf, 1), cap_front=round(sleeve_L.edge_length("cap_front"), 1),
                                 back_armhole=round(AHb, 1), cap_back=round(sleeve_L.edge_length("cap_back"), 1),
                                 armhole_total=round(AHf + AHb, 1),
                                 cap_total=round(sleeve_L.edge_length("cap_front") + sleeve_L.edge_length("cap_back"), 1),
                                 cap_ease_mm=CAP_EASE, cap_height=round(h, 1), cap_top_toward_front_mm=round(t, 1))
    g = {}
    for key in ("hem", "tuck", "band_top", "waist", "stripe4", "stripe3", "stripe2", "stripe1", "underbust", "bust", "underarm"):
        z = stations[key]
        pg = pattern_girth(z)
        fg = 2 * (form_half(z, "front") + form_half(z, "back"))
        bg = float(np.interp(z, ZS, girth_hull))
        g[key] = dict(z_cm=round(z, 2), body_tape=round(bg, 1), form=round(fg, 1), pattern=round(pg, 1),
                      pattern_vs_body_pct=round(100 * (pg / bg - 1), 1), pattern_vs_form_pct=round(100 * (pg / fg - 1), 1),
                      ease_set_pct=round(100 * ease(z), 1))
    chk["girths_mm"] = g
    chk["sleeve"] = dict(arm_at_underarm_line=round(bicep, 1), width_at_underarm=round(W, 1),
                         underarm_ease_pct=round(100 * (W / bicep - 1), 1),
                         arm_at_hem=round(arm_hem, 1), hem=round(Wh, 1), hem_ease_pct=round(100 * (Wh / arm_hem - 1), 1),
                         centre_length=round(top_len, 1), cap_height=round(h, 1), underarm_seam=round(L_u, 1),
                         body_underarm_line_to_s112=round(under_len, 1))
    vR = np.array(front.edge_points("v_R"))
    chk["v"] = dict(point_z_cm=round(z_v, 2), band_point_z_cm=round(bz, 2), band_target=V_BAND_Z,
                    point_above_band_mm=round((z_v - bz) * 10, 1), angle_to_cf_on_body_deg=round(alpha, 1),
                    angle_to_fold_flat_deg=round(math.degrees(math.atan2(abs(vR[0, 0] - vR[-1, 0]), abs(vR[0, 1] - vR[-1, 1]))), 1),
                    band_drop_along_cf_mm=round(V_BAND_W / math.sin(math.radians(alpha)), 1), **fr_info)
    chk["back_neck"] = bk_info
    for nm in ("front", "back"):
        st, E, V3 = P_[nm]["info"]["strain"], P_[nm]["info"]["E"], P_[nm]["V3"]
        midz = (V3[E[:, 0], 2] + V3[E[:, 1], 2]) / 20
        bb = (midz > z_ub - 1) & (midz < z_apex + 4)
        chk[f"{nm}_moulage"] = dict(points=len(V3), rounds=P_[nm]["info"]["iterations"], flipped=P_[nm]["info"]["flipped"],
                                    strain_pct=dict(p5=round(100 * np.percentile(st, 5), 2), p95=round(100 * np.percentile(st, 95), 2),
                                                    worst=round(100 * st[np.argmax(np.abs(st))], 2),
                                                    bust_band_p5=round(100 * np.percentile(st[bb], 5), 2),
                                                    bust_band_p95=round(100 * np.percentile(st[bb], 95), 2)))
    col_rep = {}
    for nm in ("front", "back"):
        p, out = P_[nm], {}
        for j in (0, M_COLS // 4, M_COLS // 2, 3 * M_COLS // 4, M_COLS):
            idx = [p["rowk"][k] + j for k in range(len(rows)) if rows[k] <= z_ua + 1e-9]
            l3, l2 = path_len(p["V3"][idx]), path_len(p["U"][idx])
            out[f"col{j}"] = dict(form=round(l3, 1), flat=round(l2, 1), diff=round(l2 - l3, 1))
        col_rep[nm] = out
    chk["columns_hem_to_underarm_line_mm"] = col_rep

    def mirror_err(piece_a, piece_b, pairs):
        e = 0.0
        for a, b in pairs:
            A, B = np.array(piece_a.edge_points(a)), mir(piece_b.edge_points(b))
            e = max(e, float(np.abs(A - B).max()) if A.shape == B.shape else 99.0)
        return round(e, 3)
    chk["left_right_mm"] = dict(
        front=mirror_err(front, front, [("side_R", "side_L"), ("armhole_R", "armhole_L"), ("shoulder_R", "shoulder_L"), ("v_R", "v_L")]),
        back=mirror_err(back, back, [("side_R", "side_L"), ("armhole_R", "armhole_L"), ("shoulder_R", "shoulder_L")]),
        sleeves=mirror_err(sleeve_L, sleeve_R, [(e_, e_) for e_ in ("cap_front", "cap_back", "hem", "underarm_front", "underarm_back")]))
    chk["problems"] = problems

    # ------------------------------------------------------------------ measurements.json
    zmid = (z_ua + z_sp) / 2
    q, a = row_arc(zmid)
    across_front = 2 * float(np.interp(seam_theta(AF, zmid), TH[:NA], a))
    across_back = 2 * (a[-1] - float(np.interp(seam_theta(AB, zmid), TH[:NA], a)))
    c3 = lambda P: np.c_[P[:, :2], P[:, 2] * 10]                   # noqa: E731
    sh_drop, sh_run = (z_np - z_sp) * 10, float(np.linalg.norm(NP[:2] - SP[:2]))

    def column(nm, z_at, arc_at):
        p = P_[nm]
        i0 = p["rowk"][int(np.argmin(np.abs(rows - z_at)))]
        P = p["V3"][i0:i0 + M_COLS + 1]
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]
        j = int(np.argmin(np.abs(d - arc_at)))
        return path_len(p["V3"][[p["rowk"][k] + j for k in range(len(rows))] + [p["apex"]]]), j
    qa, aa = row_arc(z_apex)
    front_len, jf = column("front", z_apex, float(np.interp(th_apex, TH[:NA], aa)))
    back_len, jb = column("back", 140.0, 90.0)
    side_pts = [P3(z, side_theta(z)) for z in np.arange(HEM_Z, z_ua + 1e-6, 0.25)]
    arm_form = {nm: path_len(P_[nm]["V3"][[P_[nm]["rowk"][k] + M_COLS for k in range(ki(z_ua), ki(z_sp) + 1)]])
                for nm in ("front", "back")}
    NB = np.array(S["neck_base_edges_mm"]).reshape(-1, 3)
    NB = NB[(NB[:, 2] > 1515) & (np.abs(NB[:, 0]) < 110)]
    cyn = float((NB[:, 1].max() + NB[:, 1].min()) / 2)
    ang = np.degrees(np.arctan2(NB[:, 0], NB[:, 1] - cyn)) % 360
    ring = np.array([NB[(ang >= b0) & (ang < b0 + 5)][np.argmin(NB[(ang >= b0) & (ang < b0 + 5), 2])]
                     for b0 in range(0, 360, 5) if ((ang >= b0) & (ang < b0 + 5)).any()])
    hh = lambda z, src: dict(z=round(float(z), 2), source=src)     # noqa: E731
    Mj = {"about": "Tangerine Tide tee, Body Type 1 (HUM_F), rest pose, the bust points smoothed to a bra-cup form (the "
                   "avatar the tee is draped on). Measured on the workbench body by tools/tangerine_tide_tee_pattern.py "
                   "(sections: tee-body-sections.json). Girths: the tape (convex hull of the section, arms dropped, clipped "
                   "at the armhole and shoulder seams above the underarm). 'form': the dress form the pattern is taken off "
                   "(the tape, with the hollow under the bust bridged down the front). Heights cm above the sole; lengths "
                   "and girths mm. Seam lines from the TT_Tee clay [TT], projected to the skin; the side seam and the V are "
                   "design lines (tee-construction.md). Every number here is measured unless it says otherwise.",
          "sole_world_z_m": S["sole_world_z_m"], "polar_axis_mm": C.tolist(), "bra_cups (the avatar)": cups,
          "heights_cm": {"hem (the tee's fold)": hh(HEM_Z, "brief"), "waistband top (the visible tee ends)": hh(TUCK_Z, "brief"),
                         "painted hem band top": hh(BAND_TOP_Z, "brief"),
                         "natural waist (narrowest tape, 118-130)": hh(z_waist, "measured"),
                         "underbust (the tape's deepest bridge under the apex)": hh(z_ub, "measured"),
                         "bust apex (smoothed)": hh(z_apex, "measured"),
                         "underarm (the armhole's lowest point)": hh(z_ua, "measured: TT armhole on the skin"),
                         "shoulder point (armhole top)": hh(z_sp, "measured: TT shoulder seam on the skin"),
                         "shoulder neck point": hh(z_np, "measured: TT shoulder seam on the skin"),
                         "back neck at the centre back": hh(z_bn, "measured: TT back neck edge on the skin"),
                         "V point": hh(z_v, "design: the painted band's point at 143.5"),
                         "V band point": hh(bz, "brief")},
          "girths_mm": {k: dict(z=v["z_cm"], tape=v["body_tape"], form=v["form"]) for k, v in g.items()},
          "girth_high_hip_z114_mm": round(float(np.interp(114.0, ZS, girth_hull)), 1),
          "half_arcs_mm (on the form, split at the side seam)": {
              k: dict(z=round(stations[k], 2), front_cf_to_side_seam=round(form_half(stations[k], "front"), 1),
                      back_cb_to_side_seam=round(form_half(stations[k], "back"), 1))
              for k in ("hem", "tuck", "waist", "stripe2", "underbust", "bust", "underarm")},
          "side_seam": dict(share_of_half_girth_from_cf=dict(hem=round(f_hem, 3), underarm=round(f_ua, 3)),
                            length_hem_to_underarm=round(path_len(side_pts), 1),
                            source="design [mine]: from the underarm point [TT] to the hip's widest point at the hem"),
          "shoulder": dict(neck_point_mm=np.round(NP, 1).tolist(), shoulder_point_mm=np.round(SP, 1).tolist(),
                           length_on_skin=round(path_len(c3(SH)), 1), drop=round(sh_drop, 1), run=round(sh_run, 1),
                           slope_deg=round(math.degrees(math.atan2(sh_drop, sh_run)), 1),
                           source="TT shoulder seam on the skin (a vertical plane 34 mm behind the body's axis)"),
          "neck_base_girth_approx": dict(girth=round(path_len(np.r_[ring, ring[:1]]), 1),
                                         note="the body mesh's open top edge (where the head joins): its lowest point per 5 deg round "
                                              "the neck; the mesh's top edge is split at its seams, so approximate"),
          "across_front": dict(z=round(zmid, 2), arc=round(across_front, 1), note="between the armhole seams, half way up the armhole"),
          "across_back": dict(z=round(zmid, 2), arc=round(across_back, 1)),
          "armhole": dict(depth_shoulder_point_to_underarm_vertical=round((z_sp - z_ua) * 10, 1),
                          girth_on_skin=round(path_len(c3(AF)) + path_len(c3(AB)), 1),
                          girth_TT_cloth=round(path_len(c3(by_z(af_c))) + path_len(c3(by_z(ab_c))), 1),
                          on_the_form=dict(front=round(arm_form["front"], 1), back=round(arm_form["back"], 1))),
          "upper_arm": dict(axis="shoulder joint to elbow joint (_L)",
                            shoulder_to_elbow=round(float(np.linalg.norm(np.array(arm["elbow_mm"]) - J)), 1),
                            angle_below_horizontal_deg=round(math.degrees(math.asin(-ax[2])), 1),
                            girth_by_s_mm={str(int(s)): round(asec[s]["girth"], 1) for s in ss if s % 20 == 0},
                            at_the_sleeve_hem=dict(s=s_hem, girth=round(arm_hem, 1)),
                            at_the_underarm_line_largest_s40_60=round(bicep, 1)),
          "lengths_mm (on the form)": dict(
              neck_point_to_hem_front_over_the_bust=dict(length=round(front_len, 1), grid_column=jf),
              neck_point_to_hem_back_over_the_blade=dict(length=round(back_len, 1), grid_column=jb),
              cf_hem_to_v_point=round(path_len([P3(z, 0) for z in np.arange(HEM_Z, z_v + 1e-6, 0.25)]), 1),
              cb_hem_to_back_neck=round(path_len([P3(z, 180) for z in np.arange(HEM_Z, z_bn + 1e-6, 0.25)]), 1),
              side_hem_to_underarm=round(path_len(side_pts), 1),
              sleeve_top_line_shoulder_point_to_s100=round(top_len - SLEEVE_GAP, 1),
              underarm_to_the_arms_underside_s112=round(under_len, 1)),
          "tt_reference": dict(sleeve_end_cloth_z_cm=[round(float(se_c[:, 2].min()), 2), round(float(se_c[:, 2].max()), 2)],
                               neck_point_cloth_mm=np.round(by_z(sh_c)[-1], 1).tolist(),
                               back_neck_cloth_z_cm=round(float(by_z(bn_c)[0, 2]), 2))}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT_W / "tee-measurements.json").write_text(json.dumps(Mj, indent=1) + "\n", encoding="utf-8")
    # ================================================================== THE BLOCK (2026-12-12, the method in use)
    # A knit T-shirt block drafted from the measurements above, not the surface taken off flat: front and back from one
    # block, cut on the fold, smaller than the body; the jersey's stretch takes the bust (the drape works it out).
    def form_girth(z):
        q = C + row_R(z)[:, None] * DIR
        return pl.perimeter(q)

    def tape_girth(z):
        return float(np.interp(z, ZS, girth_hull))

    def pchip(xk, yk, x):
        xk, yk = np.asarray(xk, float), np.asarray(yk, float)
        h = np.diff(xk)
        dl = np.diff(yk) / h
        m = np.zeros_like(yk)
        for i in range(1, len(xk) - 1):
            if dl[i - 1] * dl[i] > 0:
                w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                m[i] = (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i])
        m[0], m[-1] = dl[0], dl[-1]
        x = np.atleast_1d(np.asarray(x, float))
        i = np.clip(np.searchsorted(xk, x) - 1, 0, len(xk) - 2)
        t = (x - xk[i]) / h[i]
        h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        return h00 * yk[i] + h10 * h[i] * m[i] + h01 * yk[i + 1] + h11 * h[i] * m[i + 1]

    # heights in the flat: the back's own length up the centre back, as the back came off the body (line method: exact
    # up the CB), so the waist, bust and stripes sit at their heights [measured]
    Ub = P_["back"]["U"]
    rk = P_["back"]["rowk"]
    cb_rows = rows[rows <= z_bn + 1e-9]
    cb_y = np.array([Ub[rk[k], 1] for k in range(len(cb_rows))])

    def y_row(z):
        return float(np.interp(z, cb_rows, cb_y))
    y_ua = y_row(z_ua)
    # the neck and the shoulder from the body (2026-12-12, second correction: TT_Tee's scoop neck was far too wide).
    # The shoulder's top line (the ridge): for each x, the highest section reaching it, on the shoulder's top (-60 < y < 0)
    def ridge_pt(xt):
        best = None
        for s_ in S["sections"]:
            P = np.array(s_["pts"])
            if len(P):
                m = (np.abs(np.abs(P[:, 0]) - xt) < 3) & (P[:, 1] < 0) & (P[:, 1] > -60)
                if m.any():
                    best = (s_["z"] * 10, float(np.median(P[m, 1])))
        return best
    rx = np.arange(SNP_X, SP_X + 0.1, 5.0)
    rz = np.array([ridge_pt(x)[0] for x in rx])
    ry = np.array([ridge_pt(x)[1] for x in rx])
    cz, cy_ = np.polyfit(rx, rz, 2), np.polyfit(rx, ry, 1)       # smoothed (the sections are 5 mm apart in z)
    fx = np.linspace(SNP_X, SP_X, 400)
    R3 = np.c_[fx, np.polyval(cy_, fx), np.polyval(cz, fx)]
    rs_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R3, axis=0), axis=1))]
    SNP3 = R3[0]
    NP3 = np.array([np.interp(NECK_OUT, rs_, R3[:, k]) for k in range(3)])
    SP3 = R3[-1]
    L_sh = float(rs_[-1] - NECK_OUT)
    th = math.atan2(NP3[2] - SP3[2], math.hypot(SP3[0] - NP3[0], SP3[1] - NP3[1]))
    # the centre back's length above TT's back neck line, up the body's back at x = 0, to the neck base
    cbp = []
    for s_ in S["sections"]:
        P = np.array(s_["pts"])
        if len(P) and z_bn - 0.6 <= s_["z"] <= 158.0:
            m = np.abs(P[:, 0]) < 6
            if m.any():
                cbp.append((s_["z"] * 10, P[m, 1].min()))
    cbp = np.array(cbp)
    zq = np.linspace(z_bn * 10, Z_CB_NECK * 10, 60)
    cbl = np.c_[zq, np.interp(zq, cbp[:, 0], cbp[:, 1])]
    y_cb_base = y_row(z_bn) + path_len(cbl)                    # the centre back's flat height at the neck base

    def flat_of(p3, nm="back"):
        """a body point's place on the back as it came off flat: the nearest grid triangle's map (projected onto its
        plane; extrapolated a little past the grid's edge)"""
        V3_, F_, U_ = P_[nm]["V3"], P_[nm]["F"], P_[nm]["U"]
        cen = V3_[F_].mean(1)
        t_ = int(np.argmin(np.linalg.norm(cen - p3, axis=1)))
        A, B, Cc = V3_[F_[t_]]
        e1, e2 = B - A, Cc - A
        Mt = np.array([[e1 @ e1, e1 @ e2], [e1 @ e2, e2 @ e2]])
        u, v = np.linalg.solve(Mt, [(p3 - A) @ e1, (p3 - A) @ e2])
        Ua, Ub_, Uc = U_[F_[t_]]
        return Ua + u * (Ub_ - Ua) + v * (Uc - Ua)
    NPb = flat_of(NP3)
    SPb = flat_of(SP3)
    y_bn = NPb[1] - BACK_NECK_DEPTH
    z_cb_edge = float(np.interp(y_bn - y_cb_base, [0, path_len(np.c_[np.linspace(Z_CB_NECK * 10, 1575, 30), np.interp(np.linspace(Z_CB_NECK * 10, 1575, 30), cbp[:, 0], cbp[:, 1])])], [Z_CB_NECK, 157.5])) if y_bn > y_cb_base else float(np.interp(y_bn, [y_row(z_bn), y_cb_base], [z_bn, Z_CB_NECK]))
    SPw = np.array([SP3[0], SP3[1], SP3[2] + sole])
    top_pts = [SPw] + [asec[s_]["top"] for s_ in ss if (asec[s_]["top"] - SPw) @ ax > 5 and s_ <= SLEEVE_S[0]]
    top_len = path_len(top_pts) + SLEEVE_GAP                   # the sleeve's top line from the new shoulder point
    neck_info = dict(side_neck_point_3d_mm=np.round(SNP3, 1).tolist(), neck_point_3d_mm=np.round(NP3, 1).tolist(),
                     shoulder_point_3d_mm=np.round(SP3, 1).tolist(), neck_out_from_side_neck_point_mm=NECK_OUT,
                     shoulder_length_mm=round(L_sh, 1), shoulder_slope_deg=round(math.degrees(th), 1),
                     side_neck_to_shoulder_point_mm=round(float(rs_[-1]), 1),
                     tt_shoulder_point_mm=np.round(SP, 1).tolist(), shoulder_point_moved_out_mm=round(float(SP3[0] - SP[0]), 1),
                     neck_base_cb_z_cm=Z_CB_NECK, back_neck_edge_cb_z_cm=round(z_cb_edge, 2),
                     back_neck_depth_mm=BACK_NECK_DEPTH, neck_point_flat=np.round(NPb, 1).tolist(),
                     shoulder_point_flat=np.round(SPb, 1).tolist(),
                     shoulder_flat_mm=round(float(np.linalg.norm(SPb - NPb)), 1),
                     neck_width_at_shoulders_flat_mm=round(2 * NPb[0], 1),
                     neck_width_at_shoulders_on_body_mm=round(2 * NP3[0], 1))

    # widths: the pattern's girth at each height = the dress form's girth / (1 + the stretch the cloth takes there)
    zk = np.array([k for k, _ in STRETCH_KEYS])
    gk = np.array([form_girth(z) / (1 + s) for z, s in STRETCH_KEYS])
    zz = np.array(sorted(set(np.round(np.arange(HEM_Z, z_ua - 0.05, 0.25), 3)) | {FBA_Z[0], round(z_ua, 3)}))
    lo_ = zz <= FBA_Z[0] + 1e-9
    up_ = zz >= FBA_Z[0] - 1e-9
    q = pchip(zk, gk / 4, zz)                                    # a quarter of the pattern's girth
    if FB_SPLIT == "form":
        def near_row(z):                                         # the form's grid row nearest z (rows are 0.5 cm apart)
            return float(rows[int(np.argmin(np.abs(rows - z)))])
        fbk = np.array([(form_half(near_row(z), "front") - form_half(near_row(z), "back")) / (1 + s) for z, s in STRETCH_KEYS])
        if SPLIT_BLEND:
            wb = np.clip((zk - SPLIT_BLEND[0]) / (SPLIT_BLEND[1] - SPLIT_BLEND[0]), 0, 1)
            fbk = FB_DIFF + wb * (fbk - FB_DIFF)
        if FB_EXTRA:                                             # [study round 3] more of the bust's width to the front
            wb3 = np.clip((zk - SPLIT_BLEND[0]) / (SPLIT_BLEND[1] - SPLIT_BLEND[0]), 0, 1) if SPLIT_BLEND else np.ones(len(zk))
            fbk = fbk + 2 * FB_EXTRA * wb3
    else:
        fbk = np.full(len(zk), FB_DIFF)

    def fb_at(z):
        return float(pchip(zk, fbk, z)[0])
    fbd = pchip(zk, fbk, zz)
    side_b = np.c_[q - fbd / 2, [y_row(z) for z in zz]]
    side_f0 = np.c_[q + fbd / 2, side_b[:, 1]]

    def ramp(z):
        return float(np.clip((z - FBA_Z[0]) / (z_ua - FBA_Z[0]), 0, 1))

    def y_front(y, z=None):
        return y + FBA_LEN * (ramp(z) if z is not None else 1.0)
    side_f = np.c_[side_f0[:, 0], [y_front(y, z) for y, z in zip(side_f0[:, 1], zz)]]
    take = SIDE_TAKE * np.clip((zz - SIDE_TAKE_Z) / (z_ua - SIDE_TAKE_Z), 0, 1)
    side_b[:, 1] -= take
    side_f[:, 1] -= take

    # the armhole: one cubic from the underarm (leaving square to the side seam) to the shoulder point (leaving square
    # to the shoulder seam), its handles solved so it passes the across-back (front) half width half way up [mine]
    def armhole(UAp, SPp, NPp, across):
        sh = (NPp - SPp) / np.linalg.norm(NPp - SPp)
        t3 = np.array([sh[1], -sh[0]])                       # square to the shoulder line, into the armhole
        if t3[1] > 0:
            t3 = -t3
        y_mid = (UAp[1] + SPp[1]) / 2

        def curve(k1, k2):
            p1 = UAp + np.array([-k1, 0.0])
            p2 = SPp + t3 * k2
            s = np.linspace(0, 1, 200)[:, None]
            return (1 - s) ** 3 * UAp + 3 * (1 - s) ** 2 * s * p1 + 3 * (1 - s) * s ** 2 * p2 + s ** 3 * SPp

        def x_at_mid(k1, k2):
            c = curve(k1, k2)
            return float(np.interp(y_mid, c[:, 1], c[:, 0]))
        best = None
        for k1 in np.linspace(5, 120, 47):
            for k2 in np.linspace(10, 120, 45):
                c = curve(k1, k2)
                if np.any(np.diff(c[:, 1]) < -1e-9):
                    continue
                e = abs(x_at_mid(k1, k2) - across)
                if best is None or e < best[0]:
                    best = (e, k1, k2)
        return curve(best[1], best[2]), dict(handles=(round(best[1], 1), round(best[2], 1)), across_miss=round(best[0], 1))

    SPf, NPf = SPb + [0, FBA_LEN - SHOULDER_FWD], NPb + [0, FBA_LEN - SHOULDER_FWD]
    SPb, NPb = SPb + [0, SHOULDER_FWD], NPb + [0, SHOULDER_FWD]     # [study round 2] the back over the shoulder
    acr_b = SPb[0] - ACROSS_IN                                   # half way down the armhole, in from the shoulder point
    acr_f = acr_b - FRONT_SCOOP + ACROSS_F_ADD                    # [study round 2] ACROSS_F_ADD
    ah_b, ahb_info = armhole(side_b[-1], SPb, NPb, acr_b)
    ah_f, ahf_info = armhole(side_f[-1], SPf, NPf, acr_f)

    # the back neck: one cubic from the neck point, square to the fold at the centre back

    # the V: straight on the flat piece from the neck point to the centre front; its point placed so the painted band's
    # point (20 mm inside the edge, 20 / sin(half angle) down the fold) is at the centre front's length up to 143.5
    cfz = np.arange(HEM_Z, 150.0 + 1e-6, 0.1)
    cf_s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array([P3(z, 0.0) for z in cfz]), axis=0), axis=1))]
    y_band = float(np.interp(V_BAND_Z, cfz, cf_s)) * (1 + V_LEN_ALLOW)
    yv = y_band + 60
    for _ in range(80):
        al = math.atan2(NPf[0], NPf[1] - yv)
        yv = y_band + V_BAND_W / math.sin(al)
    al_flat = math.degrees(math.atan2(NPf[0], NPf[1] - yv))
    v_pt = np.array([0.0, yv])

    rs = lambda P, st=3.0: resample(P, st)   # noqa: E731

    def v_edge():
        """[study round 2] the V edge from the neck point to the V point: straight, or (V_PRECURVE mm) bowed toward the
        neck opening at its middle (a parabola), so it can come out straight on the curved chest"""
        if not V_PRECURVE:
            return [NPf, v_pt]
        s = np.linspace(0, 1, 41)[:, None]
        d_ = v_pt - NPf
        n_ = np.array([-d_[1], d_[0]]) / np.linalg.norm(d_)
        if n_[1] < 0:                                            # toward the opening: up the piece (and in toward the CF)
            n_ = -n_
        return NPf + s * d_ + V_PRECURVE * 4 * s * (1 - s) * n_
    front = build("front", [("hem", rs([(-side_f[0, 0], 0.0), (side_f[0, 0], 0.0)], 4.0)),
                            ("side_lower_R", rs(side_f[lo_])), ("side_upper_R", rs(side_f[up_])), ("armhole_R", rs(ah_f)), ("shoulder_R", rs([SPf, NPf])),
                            ("v_R", rs(v_edge())), ("v_L", mir(rs(v_edge()))), ("shoulder_L", mir(rs([SPf, NPf]))),
                            ("armhole_L", mir(rs(ah_f))), ("side_upper_L", mir(rs(side_f[up_]))),
                            ("side_lower_L", mir(rs(side_f[lo_])))],
                  notes={"cut": "1 on the fold (centre front)", "seen": "from outside; her right at +X"})
    # the back neck: one smooth shallow cubic, square to the fold at the CB, leaving the neck point at the same angle to
    # the shoulder seam as the V does, so the painted band (20 mm wide) meets the shoulder seam at the same point on both
    shd = (SPb - NPb) / np.linalg.norm(SPb - NPb)
    vdir = (v_pt - NPf) / np.linalg.norm(v_pt - NPf)
    ang_v = math.acos(float(np.clip(vdir @ shd, -1, 1)))         # the V edge against the shoulder line
    c_, s_a = math.cos(-ang_v), math.sin(-ang_v)
    t0 = np.array([c_ * shd[0] - s_a * shd[1], s_a * shd[0] + c_ * shd[1]])
    p0, p3 = NPb, np.array([0.0, y_bn])
    p1 = p0 + t0 * (0.6 * BACK_NECK_DEPTH / abs(t0[1]))
    p2 = p3 + np.array([0.45 * NPb[0], 0.0])
    sb_ = np.linspace(0, 1, 80)[:, None]
    neck_b = (1 - sb_) ** 3 * p0 + 3 * (1 - sb_) ** 2 * sb_ * p1 + 3 * (1 - sb_) * sb_ ** 2 * p2 + sb_ ** 3 * p3
    nb = rs(neck_b)

    def band_inner(edge, NPp, SPp):
        """the painted band's inner edge, 20 mm into the cloth from the neck edge (edge runs neck point -> fold),
        from the shoulder seam to the fold"""
        E_ = np.asarray(edge, float)
        d_ = np.gradient(E_, axis=0)
        d_ /= np.linalg.norm(d_, axis=1)[:, None]
        Q = E_ + V_BAND_W * np.c_[-d_[:, 1], d_[:, 0]]
        # start: where the offset meets the shoulder line
        a_, b_ = Q[0], Q[1] - Q[0]
        u_ = (SPp - NPp) / np.linalg.norm(SPp - NPp)
        Mi = np.array([[b_[0], -u_[0]], [b_[1], -u_[1]]])
        tt_, ss_ = np.linalg.solve(Mi, NPp - a_)
        start = a_ + tt_ * b_
        Q = np.r_[start[None], Q[1:]]
        # end: at the fold
        if Q[-1, 0] > 1e-6:
            a_, b_ = Q[-2], Q[-1] - Q[-2]
            Q[-1] = a_ + (-a_[0] / b_[0]) * b_
        return Q, float(np.linalg.norm(start - NPp))
    bf_i, dist_f = band_inner(rs(v_edge(), 2.0), NPf, SPf)
    bb_i, dist_b = band_inner(nb, NPb, SPb)
    bands = {}
    for nm_, outer, inner in (("front", rs(v_edge(), 2.0), bf_i), ("back", nb, bb_i)):
        o_full = np.r_[outer, mir(outer)[1:]]
        i_full = np.r_[inner, mir(inner)[1:]]
        bands[nm_] = dict(outer_edge=np.round(o_full, 2).tolist(), inner_edge=np.round(i_full, 2).tolist())
    # the swayback wedge: SWAY_CB mm out of the centre back between the hem and SWAY_Z, nothing at the side seams (a
    # cos^2 taper across the half width); the hem rises at the CB by SWAY_CB in the flat and is held level when worn
    y_sw = y_row(SWAY_Z)

    def sway(Pts):
        Q = np.array(Pts, float).copy()
        if SWAY_CB == 0:
            return Q
        for k_ in range(len(Q)):
            x_, y_ = Q[k_]
            if y_ < y_sw:
                xs_ = float(np.interp(y_, side_b[:, 1], side_b[:, 0]))
                c_w = math.cos(math.pi / 2 * min(abs(x_) / xs_, 1.0)) ** 2
                Q[k_, 1] = y_ + SWAY_CB * c_w * (1 - y_ / y_sw)
        return Q
    back = build("back", [(n_, sway(q_)) for n_, q_ in [
                          ("hem", rs([(-side_b[0, 0], 0.0), (side_b[0, 0], 0.0)], 4.0)),
                          ("side_lower_L", rs(side_b[lo_])), ("side_upper_L", rs(side_b[up_])), ("armhole_L", rs(ah_b)), ("shoulder_L", rs([SPb, NPb])),
                          ("neck", np.r_[nb[:-1], mir(nb)]),
                          ("shoulder_R", mir(rs([SPb, NPb]))), ("armhole_R", mir(rs(ah_b))),
                          ("side_upper_R", mir(rs(side_b[up_]))), ("side_lower_R", mir(rs(side_b[lo_])))]],
                 notes={"cut": "1 on the fold (centre back)", "seen": "from outside; her left at +X"})

    # the sleeve: the same knit sleeve block, its cap halves alike in shape, solved to the new armholes + the cap ease
    AHf, AHb = front.edge_length("armhole_R"), back.edge_length("armhole_L")
    CAP_SHAPE["front"] = CAP_SHAPE["back"] = CAP_SHAPE_BLOCK
    h, t = 90.0, 0.0
    if SLEEVE_MODE in ("pose", "cap"):
        # [study] the sleeve drafted to the arm's pose: underarm seam = the body's path from the underarm point to the
        # arm's underside at the sleeve end (+ UNDER_EXTRA); cap height = top line - that; width solved to the armhole
        h = top_len - (under_len + UNDER_EXTRA) if SLEEVE_MODE == "pose" else CAP_H

        def err_w(Wv, tv):
            nonlocal W
            W = Wv
            return cap_err(h, tv)
        Wc, tc = W, 0.0
        for _ in range(80):
            e = err_w(Wc, tc)
            if np.abs(e).max() < 1e-3:
                break
            Jm = np.c_[(err_w(Wc + .01, tc) - e) / .01, (err_w(Wc, tc + .01) - e) / .01]
            dW, dt = np.linalg.solve(Jm, -e)
            Wc, tc = Wc + dW, tc + dt
        err_w(Wc, tc)
        t = tc
    else:
        for _ in range(80):
            e = cap_err(h, t)
            if np.abs(e).max() < 1e-3:
                break
            Jm = np.c_[(cap_err(h + .01, t) - e) / .01, (cap_err(h, t + .01) - e) / .01]
            dh, dt = np.linalg.solve(Jm, -e)
            h, t = h + dh, t + dt
    L_u = top_len - h
    sl = [("hem", resample([(-Wh / 2, 0.0), (Wh / 2, 0.0)], 4.0)),
          ("underarm_front", resample([(Wh / 2, 0.0), (W / 2, L_u)], 4.0)),
          ("cap_front", resample(cap_half(h, t, "front", 1) + [0, L_u], 3.0)),
          ("cap_back", resample(cap_half(h, t, "back", -1)[::-1] + [0, L_u], 3.0)),
          ("underarm_back", resample([(-W / 2, L_u), (-Wh / 2, 0.0)], 4.0))]
    sleeve_L = build("sleeve_L", sl, notes={"cut": "1 + its mirror (sleeve_R)", "seen": "from outside; its front at +X"})
    slR = [(n_, mir(r)) for n_, r in sl[::-1]]
    k0 = [n_ for n_, _ in slR].index("hem")
    sleeve_R = build("sleeve_R", slR[k0:] + slR[:k0], notes={"cut": "mirror of sleeve_L", "seen": "from outside; its front at -X"})
    ce = "" if CAP_EASE == 0 else f" (cap ease {CAP_EASE / 2:.0f} mm)"
    seams = [Sm(("front", "side_lower_L"), ("back", "side_lower_L"), name="1 side seam L, hem to 134"),
             Sm(("front", "side_lower_R"), ("back", "side_lower_R"), name="2 side seam R, hem to 134"),
             Sm(("front", "side_upper_L"), ("back", "side_upper_L"), name=f"1b side seam L, 134 to underarm (front {FBA_LEN:.0f} mm ease)"),
             Sm(("front", "side_upper_R"), ("back", "side_upper_R"), name=f"2b side seam R, 134 to underarm (front {FBA_LEN:.0f} mm ease)"),
             Sm(("front", "shoulder_L"), ("back", "shoulder_L"), name="3 shoulder seam L"),
             Sm(("front", "shoulder_R"), ("back", "shoulder_R"), name="4 shoulder seam R"),
             Sm(("front", "armhole_L"), ("sleeve_L", "cap_front"), name="5 armhole front L" + ce),
             Sm(("back", "armhole_L"), ("sleeve_L", "cap_back"), name="6 armhole back L" + ce),
             Sm(("front", "armhole_R"), ("sleeve_R", "cap_front"), name="7 armhole front R" + ce),
             Sm(("back", "armhole_R"), ("sleeve_R", "cap_back"), name="8 armhole back R" + ce),
             Sm(("sleeve_L", "underarm_front"), ("sleeve_L", "underarm_back"), name="9 sleeve seam L"),
             Sm(("sleeve_R", "underarm_front"), ("sleeve_R", "underarm_back"), name="10 sleeve seam R")]
    notes = {"method": "a knit T-shirt block from the measurements (not the surface taken off flat); front and back "
                       "alike but for the V, a deeper front armhole and the front's extra length over the bust",
             "fabric": FABRIC, "outer_layer": "outlines end at the folds of the turned edges; thickness is added in Blender",
             "allowances_mm (turned under, not in the outlines)": ALLOW, "stretch_keys_vs_form": STRETCH_KEYS,
             "front_extra_length_mm": FBA_LEN, "front_extra_length_from_cm_to_underarm": FBA_Z[0],
             "front_minus_back_half_width_mm": {"split": FB_SPLIT, "by_z_cm": {f"{z:g}": round(float(v), 1) for z, v in zip(zk, fbk)}},
             "v_point_flat_y_mm": round(yv, 1),
             "v_band_point_flat_y_mm": round(y_band, 1), "v_length_allowance": V_LEN_ALLOW,
             "free_edges": "front hem, v_L, v_R; back hem, neck; sleeve hems",
             "painted_neck_band": dict(width_mm=V_BAND_W, about="the blue band painted all round the neck, 20 mm wide "
                                       "measured square to the neck edge; per piece, its outer edge (the neck edge) and its "
                                       "inner edge as polylines in pattern coordinates (mm), from the +X neck "
                                       "point round to the -X neck point; the inner edge's ends lie on the shoulder seams", **bands)}
    pat_uncut = None
    if BAND_RATIO:
        # [study round 3] the neck cut back to the painted band's inner line; a straight band sewn to it, mitred at the V
        pat_uncut = pl.Pattern("tangerine-tide tee (outer layer, uncut neck)", [front, back, sleeve_L, sleeve_R], list(seams),
                               json.loads(json.dumps(notes, default=float)))
        bfr, bbr = rs(bf_i), rs(bb_i)
        Sf, Sb = bfr[0], bbr[0]
        bfr[-1, 0] = 0.0
        bbr[-1, 0] = 0.0
        front = build("front", [("hem", rs([(-side_f[0, 0], 0.0), (side_f[0, 0], 0.0)], 4.0)),
                                ("side_lower_R", rs(side_f[lo_])), ("side_upper_R", rs(side_f[up_])), ("armhole_R", rs(ah_f)),
                                ("shoulder_R", rs([SPf, Sf])), ("v_R", bfr), ("v_L", mir(bfr)), ("shoulder_L", mir(rs([SPf, Sf]))),
                                ("armhole_L", mir(rs(ah_f))), ("side_upper_L", mir(rs(side_f[up_]))),
                                ("side_lower_L", mir(rs(side_f[lo_])))],
                      notes={"cut": "1 on the fold (centre front)", "seen": "from outside; her right at +X",
                             "neck": "cut back to the band's seam line"})
        back = build("back", [(n_, sway(q_)) for n_, q_ in [
                              ("hem", rs([(-side_b[0, 0], 0.0), (side_b[0, 0], 0.0)], 4.0)),
                              ("side_lower_L", rs(side_b[lo_])), ("side_upper_L", rs(side_b[up_])), ("armhole_L", rs(ah_b)),
                              ("shoulder_L", rs([SPb, Sb])), ("neck", np.r_[bbr[:-1], mir(bbr)]),
                              ("shoulder_R", mir(rs([SPb, Sb]))), ("armhole_R", mir(rs(ah_b))),
                              ("side_upper_R", mir(rs(side_b[up_]))), ("side_lower_R", mir(rs(side_b[lo_])))]],
                     notes={"cut": "1 on the fold (centre back)", "seen": "from outside; her left at +X",
                            "neck": "cut back to the band's seam line"})
        segR = bfr[::-1]                                         # front: the fold -> her right shoulder seam
        segB = np.r_[bbr[:-1], mir(bbr)][::-1]                   # back: her right (-X) -> her left (+X)
        segL = bfr * [-1, 1]                                     # front: her left shoulder seam (-X) -> the fold
        plen = lambda P: float(np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum())   # noqa: E731
        L1, L2, L3 = plen(segR), plen(segB), plen(segL)
        k_ = int(np.searchsorted(np.r_[0, np.cumsum(np.linalg.norm(np.diff(segR, axis=0), axis=1))], 10.0))
        dv = segR[max(k_, 1)] - segR[0]
        al_b = math.atan2(abs(dv[0]), dv[1])                     # the seam line against the fold, at the V
        mtr = V_BAND_W / math.tan(al_b)
        r_ = BAND_RATIO
        Lb = r_ * (L1 + L2 + L3)
        band = build("band", [("seam_R", rs([(0.0, 0.0), (r_ * L1, 0.0)])), ("seam_back", rs([(r_ * L1, 0.0), (r_ * (L1 + L2), 0.0)])),
                              ("seam_L", rs([(r_ * (L1 + L2), 0.0), (Lb, 0.0)])), ("end_L", rs([(Lb, 0.0), (Lb - mtr, V_BAND_W)], 2.0)),
                              ("free", rs([(Lb - mtr, V_BAND_W), (mtr, V_BAND_W)])), ("end_R", rs([(mtr, V_BAND_W), (0.0, 0.0)], 2.0))],
                     grain=(0.0, 1.0),
                     notes={"cut": "1, the stretch along its length", "seen": "from outside; x from the V up her right side",
                            "free edge": "the band's fold (outer layer only)"})
        seams = list(seams) + [Sm(("front", "v_R"), ("band", "seam_R"), name="11 band to the V, her right"),
                               Sm(("back", "neck"), ("band", "seam_back"), name="12 band to the back neck"),
                               Sm(("front", "v_L"), ("band", "seam_L"), name="13 band to the V, her left"),
                               Sm(("band", "end_L"), ("band", "end_R"), name="14 band mitre at the V")]
        notes["band_study"] = dict(ratio=r_, width_mm=V_BAND_W, gap_mm=BAND_GAP, mitre_mm=round(mtr, 1),
                                   v_angle_to_fold_deg=round(math.degrees(al_b), 1),
                                   seam_line_mm=dict(front_R=round(L1, 1), back=round(L2, 1), front_L=round(L3, 1)),
                                   band_seam_mm=round(Lb, 1), band_free_mm=round(Lb - 2 * mtr, 1),
                                   segments=dict(seam_R=dict(piece="front", curve=np.round(segR, 3).tolist()),
                                                 seam_back=dict(piece="back", curve=np.round(segB, 3).tolist()),
                                                 seam_L=dict(piece="front", curve=np.round(segL, 3).tolist())))
        print("BAND", {k: v for k, v in notes["band_study"].items() if k != "segments"}, flush=True)
        pat = pl.Pattern("tangerine-tide tee (outer layer, neckband)", [front, back, sleeve_L, sleeve_R, band], seams, notes)
    else:
        pat = pl.Pattern("tangerine-tide tee (outer layer)", [front, back, sleeve_L, sleeve_R], seams, notes)
    problems, seam_rows = pat.check()

    # the checks
    stret = []
    for z in np.arange(HEM_Z, z_ua + 1e-6, 0.5):
        pg = 4 * float(pchip(zk, gk / 4, z)[0])
        stret.append(dict(z=round(float(z), 1), form=round(form_girth(z), 1), tape=round(tape_girth(z), 1), pattern=round(pg, 1),
                          stretch_vs_form_pct=round(100 * (form_girth(z) / pg - 1), 1),
                          stretch_vs_tape_pct=round(100 * (tape_girth(z) / pg - 1), 1)))
    stat = {}
    for key in ("hem", "tuck", "band_top", "waist", "stripe4", "stripe3", "stripe2", "underbust", "stripe1", "bust", "underarm"):
        z = stations[key]
        pg = 4 * float(pchip(zk, gk / 4, z)[0])
        stat[key] = dict(z_cm=round(z, 2), body_tape=round(tape_girth(z), 1), form=round(form_girth(z), 1), pattern=round(pg, 1),
                         stretch_vs_form_pct=round(100 * (form_girth(z) / pg - 1), 1),
                         stretch_vs_tape_pct=round(100 * (tape_girth(z) / pg - 1), 1),
                         front_half=round(pg / 4 + fb_at(z) / 2, 1), back_half=round(pg / 4 - fb_at(z) / 2, 1),
                         flat_y_back=round(y_row(z), 1), flat_y_front=round(y_front(y_row(z), z), 1))
    sides = [front.edge_length("side_lower_R") + front.edge_length("side_upper_R"),
             back.edge_length("side_lower_R") + back.edge_length("side_upper_R")]
    chk = {"method": "knit block from measurements", "seams": seam_rows, "problems": problems,
           "side_seam": dict(front=round(sides[0], 1), back=round(sides[1], 1), front_eased_mm=round(sides[0] - sides[1], 1),
                             eased_between_cm=(FBA_Z[0], round(z_ua, 2)), mirror_shaped="the front's side is the back's moved out by "
                             + (f"{FB_DIFF:.0f} mm" if FB_SPLIT != "form" else "the form's front-minus-back half arc / (1 + stretch)")
                             + f" and lengthened {FBA_LEN:.0f} mm between {FBA_Z[0]} and the underarm"),
           "armhole_vs_cap": dict(front_armhole=round(AHf, 1), cap_front=round(sleeve_L.edge_length("cap_front"), 1),
                                  back_armhole=round(AHb, 1), cap_back=round(sleeve_L.edge_length("cap_back"), 1),
                                  cap_ease_mm=CAP_EASE, cap_height=round(h, 1), cap_top_toward_front_mm=round(t, 1),
                                  front_curve=ahf_info, back_curve=ahb_info, across_back_half=round(acr_b, 1),
                                  across_front_half=round(acr_f, 1)),
           "stretch_by_station": stat, "stretch_every_5mm": stret,
           "stretch_max_pct": max(r["stretch_vs_form_pct"] for r in stret),
           "sleeve": dict(arm_at_underarm_line=round(bicep, 1), width_at_underarm=round(W, 1),
                          underarm_ease_pct=round(100 * (W / bicep - 1), 1), arm_at_hem=round(arm_hem, 1), hem=round(Wh, 1),
                          hem_ease_pct=round(100 * (Wh / arm_hem - 1), 1), centre_length=round(top_len, 1),
                          cap_height=round(h, 1), underarm_seam=round(L_u, 1)),
           "v": dict(flat_point_y=round(yv, 1), flat_band_point_y=round(y_band, 1), half_angle_flat_deg=round(al_flat, 1),
                     band_drop_on_fold_mm=round(yv - y_band, 1), cf_length_hem_to_143_5_on_body=round(y_band / (1 + V_LEN_ALLOW), 1),
                     length_allowance=V_LEN_ALLOW, body_v_point_for_reference_cm=round(z_v, 2)),
           "neck": neck_info,
           "neck_band": dict(width_mm=V_BAND_W, along_shoulder_seam_front_mm=round(dist_f, 2),
                             along_shoulder_seam_back_mm=round(dist_b, 2),
                             mismatch_at_each_shoulder_mm=round(abs(dist_f - dist_b), 2),
                             v_edge_to_shoulder_deg=round(math.degrees(ang_v), 1),
                             back_neck_leaves_at_deg=round(math.degrees(ang_v), 1)),
           "shoulder": dict(length=round(float(np.linalg.norm(NPb - SPb)), 1),
                            slope_deg_flat=round(math.degrees(math.atan2(NPb[1] - SPb[1], SPb[0] - NPb[0])), 1),
                            neck_point_flat_back=np.round(NPb, 1).tolist(), shoulder_point_flat_back=np.round(SPb, 1).tolist(),
                            armhole_depth_flat=round(float(SPb[1] - side_b[-1, 1]), 1), back_neck_cb_flat_y=round(y_bn, 1)),
           "sizes_cm": {p.name: np.round((np.array(p.points).max(0) - np.array(p.points).min(0)) / 10, 1).tolist() for p in pat.pieces}}
    chk["left_right_mm"] = dict(
        front=mirror_err(front, front, [("side_lower_R", "side_lower_L"), ("side_upper_R", "side_upper_L"), ("armhole_R", "armhole_L"), ("shoulder_R", "shoulder_L"), ("v_R", "v_L")]),
        back=mirror_err(back, back, [("side_lower_R", "side_lower_L"), ("side_upper_R", "side_upper_L"), ("armhole_R", "armhole_L"), ("shoulder_R", "shoulder_L")]),
        sleeves=mirror_err(sleeve_L, sleeve_R, [(e_, e_) for e_ in ("cap_front", "cap_back", "hem", "underarm_front", "underarm_back")]))

    def level(nm, z):
        side = side_f if nm == "front" else side_b
        y = y_front(y_row(z), z) if nm == "front" else y_row(z)
        x = float(np.interp(y, side[:, 1], side[:, 0]))
        return np.array([[0.0, y], [x / 2, y], [x, y]])
    guides = {nm: {k: level(nm, z) for k, z in stations.items() if z <= z_ua + 1e-6} for nm in ("front", "back")}
    pat.notes["stations_cm"] = {k: round(v, 2) for k, v in stations.items()}
    pat.notes["guide_rows_flat_y_mm"] = {nm: {k: round(float(g[0, 1]), 1) for k, g in guides[nm].items()} for nm in guides}
    pl.to_json(pat, OUT_W / "tee.json")
    if pat_uncut is not None:                                    # [study round 3] for placing the cut pieces and the band
        pat_uncut.notes["stations_cm"] = pat.notes["stations_cm"]
        pat_uncut.notes["guide_rows_flat_y_mm"] = pat.notes["guide_rows_flat_y_mm"]
        pl.to_json(pat_uncut, OUT_W / "tee-uncut.json")
    (OUT_W / "tee-self-check.json").write_text(json.dumps(chk, indent=1) + "\n", encoding="utf-8")
    draw_sheet(pat, chk, guides, dict(z_v=z_v, stations=stations, v_flat=yv, bands=bands))
    print(json.dumps({k: v for k, v in chk.items() if k != "stretch_every_5mm"}, indent=1))


# ===================================================================================================== the sheet (PIL)
def draw_sheet(pat, chk, guides, info):
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    S = 2.0
    try:
        small = ImageFont.truetype("arial.ttf", 13)
        font = ImageFont.truetype("arial.ttf", 15)
        big = ImageFont.truetype("arialbd.ttf", 24)
        bold = ImageFont.truetype("arialbd.ttf", 16)
    except OSError:
        small = font = big = bold = ImageFont.load_default()
    col = {}
    for k, s in enumerate(pat.seams):
        for end in (s.a, s.b):
            col[end] = (SEAM_COL[k % len(SEAM_COL)], s.name.split(" ")[0])
    size = {p.name: (np.array(p.points).max(0) - np.array(p.points).min(0)) * S for p in pat.pieces}
    layout, y0 = {}, 140
    rows_ = (("front", "back"), ("sleeve_R", "sleeve_L")) + ((("band",),) if "band" in size else ())   # [study round 3]
    for row in rows_:
        x = 160
        for nm in row:
            layout[nm] = (x, y0)
            x += size[nm][0] + 420
        y0 += max(size[nm][1] for nm in row) + 120
    W_ = int(max(max(layout[n][0] + size[n][0] for n in layout) + 400, 2600))
    YT = int(y0)
    H_ = YT + 420
    im = Image.new("RGB", (W_, H_), "white")
    d = ImageDraw.Draw(im)
    for x in range(0, W_, int(10 * S)):
        d.line([(x, 0), (x, H_)], fill=(238, 238, 238))
    for y in range(0, H_, int(10 * S)):
        d.line([(0, y), (W_, y)], fill=(238, 238, 238))
    d.text((40, 20), "Tangerine Tide tee: knit block, outer layer (grid 1 cm, pieces at 2 px/mm, seen from outside)",
           fill=(0, 0, 0), font=big)
    d.text((40, 56), "Body Type 1 (HUM_F), rest pose, worn over a bra. Each seam's two edges share a colour and number; "
           "dashed grey = a free edge, turned under (allowances not drawn). Blue = painted bands and stripes (texture "
           "guides, not pieces).", fill=(60, 60, 60), font=font)
    d.text((40, 78), "Front and back are cut on the fold (dotted), smaller than the body: the jersey's stretch takes the bust. "
           "Guide lines are level. L/R = her left and right. Corners (dots) where seams change partner.",
           fill=(60, 60, 60), font=font)
    blue = (150, 172, 222)
    for p in pat.pieces:
        ox, oy = layout[p.name]
        P = np.array(p.points)
        mn, mx = P.min(0), P.max(0)
        tf = lambda q, mn=mn, mx=mx, ox=ox, oy=oy: (ox + (q[0] - mn[0]) * S, oy + 40 + (mx[1] - q[1]) * S)   # noqa: E731
        d.polygon([tf(q) for q in p.points], fill=(250, 246, 236))
        full = lambda U: np.r_[(np.asarray(U) * [-1, 1])[::-1], np.asarray(U)]   # noqa: E731
        if p.name in guides:
            G = guides[p.name]
            for k in range(1, 5):
                poly = np.r_[full(G[f"stripe{k}_top"]), full(G[f"stripe{k}_bottom"])[::-1]]
                d.polygon([tf(q) for q in poly], fill=blue)
                e_ = full(G[f"stripe{k}"])[-1]
                d.text((tf(e_)[0] + 10, tf(e_)[1] - 8), f"stripe {info['stations'][f'stripe{k}']}", fill=(40, 60, 150), font=small)
            poly = np.r_[full(G["band_top"]), full(G["hem"])[::-1]]
            d.polygon([tf(q) for q in poly], fill=blue)
            e_ = full(G["band_top"])[-1]
            d.text((tf(e_)[0] + 10, tf(e_)[1] - 8), "painted hem band from 120.0", fill=(40, 60, 150), font=small)
            pts = [tf(q) for q in full(G["tuck"])]
            d.line(pts, fill=(205, 105, 30), width=2)
            d.text((pts[-1][0] + 10, pts[-1][1] - 2), "skirt waistband top 117.9 (tucked below)", fill=(205, 105, 30), font=small)
            for key in ("bust", "underbust", "waist", "underarm"):
                pts = [tf(q) for q in full(G[key])]
                for a, b in zip(pts[::2], pts[1::2]):
                    d.line([a, b], fill=(140, 140, 140), width=1)
                d.text((pts[0][0] - 10 - d.textlength(f"{key} {info['stations'][key]:.1f}", font=small), pts[0][1] - 8),
                       f"{key} {info['stations'][key]:.1f}", fill=(120, 120, 120), font=small)
        if p.name in info.get("bands", {}):
            bd = info["bands"][p.name]
            d.polygon([tf(q) for q in bd["outer_edge"]] + [tf(q) for q in bd["inner_edge"][::-1]], fill=blue)
            if p.name == "front":
                q0 = np.array(bd["inner_edge"])[np.argmin(np.array(bd["inner_edge"])[:, 1])]
                d.text((tf(q0)[0] + 14, tf(q0)[1] - 4), f"V point {info['v_flat']:.0f} mm up the fold; painted band 20 mm "
                       "all round the neck, its point at z 143.5 worn", fill=(40, 60, 150), font=small)
        for e in p.edges:
            pts = [tf(q) for q in p.edge_points(e)]
            key = (p.name, e)
            if key in col:
                c, num = col[key]
                d.line(pts, fill=c, width=4)
            else:
                c, num = (120, 120, 120), ""
                for a, b in zip(pts, pts[1:]):
                    n = max(1, int(math.dist(a, b) / 8))
                    for q in range(0, n, 2):
                        d.line([(a[0] + (b[0] - a[0]) * q / n, a[1] + (b[1] - a[1]) * q / n),
                                (a[0] + (b[0] - a[0]) * (q + 1) / n, a[1] + (b[1] - a[1]) * (q + 1) / n)], fill=c, width=3)
            mid = pts[len(pts) // 2]
            lab = (f"{num} " if num else "") + f"{e} {p.edge_length(e):.0f}"
            cx = ox + (mx[0] - mn[0]) * S / 2
            dx = 8 if mid[0] >= cx else -8 - d.textlength(lab, font=small)
            d.text((mid[0] + dx, mid[1] - 8), lab, fill=c if num else (90, 90, 90), font=small)
        for q in p.corners():
            a = tf(p.points[q])
            d.ellipse([a[0] - 3, a[1] - 3, a[0] + 3, a[1] + 3], fill=(0, 0, 0))
        if p.name in ("front", "back"):
            a_, b_ = tf((0, mn[1])), tf((0, mx[1]))
            for k in range(int(a_[1]), int(b_[1]), -12):
                d.line([(a_[0], k), (a_[0], k - 6)], fill=(60, 60, 60), width=1)
            d.text((a_[0] + 5, a_[1] - 22), "fold", fill=(60, 60, 60), font=small)
        g = np.array(p.grain, float)
        c = tf(((mn[0] + mx[0]) / 2 + (60 if p.name in ("front", "back") else 0), mn[1] + 0.62 * (mx[1] - mn[1])))
        a, b = (c[0] - g[0] * 70, c[1] + g[1] * 70), (c[0] + g[0] * 70, c[1] - g[1] * 70)
        d.line([a, b], fill=(40, 40, 40), width=2)
        for end, sgn in ((b, 1), (a, -1)):
            ux, uy = g[0] * sgn, -g[1] * sgn
            d.polygon([end, (end[0] - 10 * ux + 5 * uy, end[1] - 10 * uy - 5 * ux), (end[0] - 10 * ux - 5 * uy, end[1] - 10 * uy + 5 * ux)], fill=(40, 40, 40))
        d.text((b[0] + 6, b[1]), "grain", fill=(40, 40, 40), font=small)
        w, hh = (mx - mn) / 10
        title = {"front": "Front, cut 1 on the fold (her right at +X)", "back": "Back, cut 1 on the fold (her left at +X)",
                 "sleeve_L": "Sleeve L (its front at +X)", "sleeve_R": "Sleeve R (mirror of L)",
                 "band": "Neckband, cut 1, mitred at the V (study round 3)"}[p.name]
        d.text((ox, oy), f"{title}   {w:.1f} x {hh:.1f} cm", fill=(0, 0, 0), font=bold)
    y = YT
    d.text((40, y), "Seams (both edges, mm; difference)", fill=(0, 0, 0), font=bold)
    for k, r in enumerate(chk["seams"]):
        d.text((40, y + 26 + 19 * k), f"{r['seam']}: {r['a']} / {r['b']}  ({r['diff']:+.1f})", fill=(40, 40, 40), font=small)
    G, sl, av, v, sd = chk["stretch_by_station"], chk["sleeve"], chk["armhole_vs_cap"], chk["v"], chk["side_seam"]
    lines = ["Stretch round the body (mm): body tape / dress form / pattern  (cloth stretch vs form, vs tape)"]
    for k in ("bust", "stripe1", "underbust", "stripe2", "stripe3", "waist", "band_top", "tuck", "hem"):
        q = G[k]
        lines.append(f"  {k} z {q['z_cm']}: {q['body_tape']} / {q['form']} / {q['pattern']}   ({q['stretch_vs_form_pct']:+.1f}%, "
                     f"{q['stretch_vs_tape_pct']:+.1f}%)")
    lines += [f"  largest stretch at any height, hem to underarm: {chk['stretch_max_pct']:.1f}% (vs the form)", "",
              f"Side seams: front {sd['front']} / back {sd['back']}: the front's {sd['front_eased_mm']} mm extra length over the "
              f"bust eased in between 134 and the underarm",
              f"Armhole front {av['front_armhole']} = cap front {av['cap_front']}; back {av['back_armhole']} = cap back "
              f"{av['cap_back']}; cap ease {av['cap_ease_mm']} mm; cap height {av['cap_height']}",
              f"Sleeve at the underarm line {sl['width_at_underarm']} (arm {sl['arm_at_underarm_line']}, {sl['underarm_ease_pct']:+.1f}%); "
              f"hem {sl['hem']} (arm {sl['arm_at_hem']}, {sl['hem_ease_pct']:+.1f}%)",
              f"V point {v['flat_point_y']} mm up the fold; the painted band's point {v['flat_band_point_y']} (= the centre front's "
              f"length to z 143.5); {v['half_angle_flat_deg']} deg to the fold",
              "Turned under, not drawn: body hem 20, sleeve hems 15, neck 10 mm. Fabric: jersey, 40-50% stretch across",
              f"Left and right: mirror images by construction (largest difference {max(chk['left_right_mm'].values()):.2f} mm)"]
    for k, s in enumerate(lines):
        d.text((820, y + 19 * k), s, fill=(0, 0, 0) if k == 0 else (40, 40, 40), font=bold if k == 0 else small)
    for k, s in enumerate(chk["problems"]):
        d.text((40, H_ - 60 + 18 * k), "PROBLEM: " + s, fill=(200, 0, 0), font=small)
    d.line([(40, H_ - 90), (40 + 100 * S, H_ - 90)], fill=(0, 0, 0), width=3)
    d.text((40, H_ - 84), "100 mm", fill=(0, 0, 0), font=small)
    im.save(OUT_W / "tee-pattern-sheet.png")
    print("OUT sheet", OUT_W / "tee-pattern-sheet.png")


if __name__ == "__main__" and "bpy" not in sys.modules and sys.argv[1:2] == ["draft"]:
    _o = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)
    OUT_W = STUDY / _o.get("tag", "scratch")
    OUT_W.mkdir(parents=True, exist_ok=True)
    _set = {}
    for _kv in [x for x in _o.get("set", "").split(";") if x.strip()]:
        _k, _v = _kv.split("=", 1)
        _set[_k.strip()] = eval(_v)
        globals()[_k.strip()] = _set[_k.strip()]
    print("STUDY tag", OUT_W.name, "overrides", _set, flush=True)
    (OUT_W / "draft-overrides.json").write_text(json.dumps({k: repr(v) for k, v in _set.items()}, indent=1))
    draft()
