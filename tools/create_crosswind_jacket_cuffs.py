"""Crosswind jacket cuffs: stiff leather bands made in Blender, the sleeve's end gathered into each (2026-12-17).

The user, 2026-12-17: "make the cuffs in Blender as stiff bands", after three Marvelous Designer drapes in which the
Strengthened leather cuffs bunched up inside the sleeve ends (handbook, "Crosswind jacket: the Hello Owlie MD recipe on
a three-quarter leather sleeve"). The jacket is draped without cuffs (tools/crosswind_md_jacket_prep.py, cuffs=0).

What a maker does: cuts a leather strip CUFF_CIRC long plus a tab, closes it round the arm with two snaps, and gathers
the sleeve's end into its top edge. So each cuff here is:
- an oval cylinder (its own few numbers: circumference CUFF_CIRC, the oval's ratio and tilt, CUFF_LEN deep, its top
  edge at the sleeve's planned cut TIP below the elbow, along the forearm bone); the oval's ratio and tilt are the
  forearm's section there (its size, not its shape: the band is one oval, never pressed onto the skin);
- THICK leather, with a closed rolled edge top and bottom;
- a tab: the strip's end carried TAB_LEN past the closure, over the band, its end rounded (the snaps are painted on
  it; their places are in the report for the texture);
- the sleeve's open end moved onto the band's top edge, by angle round the bone (the gather: 300 mm of sleeve into
  the 250 mm cuff), faded up the sleeve over GATHER_FADE.

Writes a copy of the drape with the cuffs added, as an MD-style obj (mm, MD's axes), for the drape renders and for the
jacket's import later; never saves the workbench.

  blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/create_crosswind_jacket_cuffs.py -- [--md-obj=<drape.obj>] [--out=<obj>]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
D = ROOT / "reference/game/crosswind/md-jacket"
MD_OBJ = Path(OPT.get("md-obj", str(D / "drape-d-600.obj")))
OUT = Path(OPT.get("out", str(MD_OBJ.with_name(MD_OBJ.stem + "-cuffs.obj"))))
REPORT = ROOT / "projects/crosswind-clothes/review/stage3-jacket-cuffs.json"
MM = 0.001

CUFF_CIRC = float(OPT.get("circ", 0.265))   # as the pattern's (crosswind_md_jacket_prep.py): the forearm 236-240 mm round + 10 mm
CUFF_LEN = 0.045                             # sleeve_cuffs, as the prep's
CUFF_GAP = 0.170                             # its lower edge 170 mm above the wrist, as the prep's
THICK = 2.0 * MM                             # one layer of leather, the band's [mine]
TAB_LEN = 0.035                              # the tab past the closure: sleeve_cuffs tab_overlap_mm 35 (pieces file)
MIN_GAP = 1.0 * MM                           # the band's inside clear of the skin by this, its round grown 5 mm at a time [mine]
UNDERLAP = 0.15                              # the band starts this share of the tab's length past the closure, under the tab [mine]
TUCK, IN_GAP, MOUTH = 0.5 * MM, 0.5 * MM, 12 * MM   # [mine; MOUTH: at 2 x THICK the sleeve's 18 mm faces crossed the band's top roll 192 times]
GATHER_FADE = 0.060                          # the sleeve eased onto the band over its last 60 mm [mine]
NA, NL = 96, 6

scene = bpy.context.scene
rig = next(o for o in scene.objects if o.type == "ARMATURE")
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, True)
BV = np.asarray(BV, float)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
UNDERS = []
for nm in ("CW_SuitTop",):
    if nm in bpy.data.objects:
        UNDERS.append(nm)

V, pieces = mdlib.read_obj(MD_OBJ)
V = V.copy()
names = [n for n, _ in pieces]
report = dict(md_obj=MD_OBJ.name, circ_mm=CUFF_CIRC / MM, len_mm=CUFF_LEN / MM, thick_mm=THICK / MM, tab_mm=TAB_LEN / MM)


def ellipse_axes(perim, ratio):
    """Semi-axes (a, b), a >= b, of an oval with this perimeter and a/b = ratio (Ramanujan)."""
    b = 1.0
    a = ratio
    h = ((a - b) / (a + b)) ** 2
    p = math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))
    return a * perim / p, b * perim / p


new_pieces = []
cuff_report = {}
for side, sgn in (("l", 1), ("r", -1)):
    e_ = rig.matrix_world @ rig.data.bones[f"Elbow_{side.upper()}"].head_local
    w_ = rig.matrix_world @ rig.data.bones[f"Wrist_{side.upper()}"].head_local
    ax = np.array((w_ - e_).normalized())
    E = np.array(e_)
    fore = (w_ - e_).length
    t0 = fore - CUFF_GAP - CUFF_LEN          # the band's top edge (the sleeve's planned cut), from the elbow
    t1 = t0 + CUFF_LEN
    b1 = np.cross(ax, (0, 0, 1.0))
    b1 /= np.linalg.norm(b1)
    b2 = np.cross(ax, b1)
    # the forearm's section across the band: its size and the tilt of its long axis (principal axes of the skin's
    # points in the slab), the oval's centre at their middle
    tt = (BV - E) @ ax
    rad = BV - E - np.outer(tt, ax)
    near = (tt > t0) & (tt < t1) & (np.linalg.norm(rad, axis=1) < 0.06)
    Q = np.stack([rad[near] @ b1, rad[near] @ b2], 1)
    cen = Q.mean(0)
    ev, evec = np.linalg.eigh(np.cov((Q - cen).T))
    major = evec[:, 1]
    tilt = math.atan2(major[1], major[0])
    span = [(Q - cen) @ evec[:, k] for k in (1, 0)]
    ratio = float((span[0].max() - span[0].min()) / (span[1].max() - span[1].min()))
    # the oval's centre: the middle of the section's extent along its axes (the mean leans to the denser side)
    cen = cen + evec[:, 1] * (span[0].max() + span[0].min()) / 2 + evec[:, 0] * (span[1].max() + span[1].min()) / 2
    C = E + cen[0] * b1 + cen[1] * b2
    u_ = math.cos(tilt) * b1 + math.sin(tilt) * b2           # the oval's long axis
    v_ = np.cross(ax, u_)

    # its size and where it rests: CUFF_CIRC round (the fresh-eyes review: "cut it to about 25 to 26 cm"; at 250 the
    # oval cut into the arm, whose section is no oval), grown 5 mm at a time only if no place clears the skin; then let
    # down, as loose leather is, until its inside rests on the top of the forearm (MIN_GAP off the skin there)
    up = np.array((0, 0, 1.0)) - ax * ax[2]
    up /= np.linalg.norm(up)
    C0 = C.copy()

    def kt(t, tp):               # the cone: the oval's size at t, 1 at the top edge, 1 - tp at the bottom edge
        return 1.0 - tp * min(max((t - t0) / CUFF_LEN, 0.0), 1.0)

    def min_gap(Cc, A_, B_, tp=0.0):
        g_ = []
        for t in np.linspace(t0, t1, 7):
            for a in np.linspace(0, 2 * math.pi, 48, endpoint=False):
                p = Cc + ax * t + u_ * A_ * kt(t, tp) * math.cos(a) + v_ * B_ * kt(t, tp) * math.sin(a)
                q, _, _, d = SKIN.find_nearest(Vector(p))
                g_.append(-d if (np.array(q) - p) @ (p - (Cc + ax * t)) > 0 else d)
        return min(g_)

    # a straight band jammed at its elbow end (the forearm tapers) and stood off at its wrist end, a bell: the strip is
    # cut curved, so the band is a slight cone, its bottom edge TAPER smaller round; the most taper that still clears
    circ, drop, TP = CUFF_CIRC, None, 0.0
    while drop is None and circ <= CUFF_CIRC + 0.04:
        A, B = ellipse_axes(circ, ratio)
        for TP in (0.14, 0.12, 0.10, 0.08, 0.06, 0.04, 0.02, 0.0):
            ok = [s_ for s_ in np.arange(-0.010, 0.0301, 0.001) if min_gap(C0 - up * s_, A, B, TP) >= MIN_GAP]
            if ok:
                drop = max(ok)
                break
        if drop is None:
            circ += 0.005
    drop = 0.0 if drop is None else drop
    C = C0 - up * drop

    def ring(t, off=0.0, angs=None):
        angs = np.linspace(0, 2 * math.pi, NA, endpoint=False) if angs is None else angs
        k_ = kt(t, TP)
        return np.array([C + ax * t + u_ * (A * k_ + off) * math.cos(a) + v_ * (B * k_ + off) * math.sin(a) for a in angs])

    # clearance of the band's inside face from the skin, over its depth
    gaps = []
    for t in np.linspace(t0, t1, 7):
        for p in ring(t):
            q, _, _, d = SKIN.find_nearest(Vector(p))
            inside = (np.array(q) - p) @ (p - (C + ax * t)) > 0
            gaps.append(-d if inside else d)
    gaps = np.array(gaps) / MM

    # the closure on the outside of the arm (away from the body: +x for her left, -x for her right) [mine]
    out_dir = np.array((sgn, 0.0, 0.0))
    a_close = math.atan2(out_dir @ v_ / B, out_dir @ u_ / A)
    da = TAB_LEN / math.hypot(A * math.sin(a_close), B * math.cos(a_close))      # TAB_LEN as an angle there
    # the band: one strip from its underlap's end (under the tab, UNDERLAP of the tab's length past the closure) once
    # round to the closure, where it steps up one layer and runs on as the tab over the underlap (the fresh-eyes
    # review: a tab "pressed into a closed ring" fastens nothing). Its section: inner face, rolled bottom, outer face,
    # rolled top; both ends closed.
    NR = 4
    angs = np.linspace(a_close + UNDERLAP * da, a_close + 2 * math.pi, NA + 1)
    rows = []
    for j in range(NL + 1):
        rows.append(ring(t0 + CUFF_LEN * j / NL, 0.0, angs))
    for k in range(1, NR):
        a = math.pi * k / NR
        rows.append(ring(t1 + THICK / 2 * math.sin(a), THICK / 2 * (1 - math.cos(a)), angs))
    for j in range(NL, -1, -1):
        rows.append(ring(t0 + CUFF_LEN * j / NL, THICK, angs))
    for k in range(1, NR):
        a = math.pi * k / NR
        rows.append(ring(t0 - THICK / 2 * math.sin(a), THICK / 2 * (1 + math.cos(a)), angs))
    nr, nc = len(rows), NA + 1
    base = len(V)
    BVs = np.concatenate(rows)
    faces = []
    for r in range(nr):
        r2 = (r + 1) % nr
        for k in range(NA):
            faces.append([base + r * nc + k, base + r * nc + k + 1, base + r2 * nc + k + 1, base + r2 * nc + k])
    caps = []
    for kc in (0, NA):
        sec = np.array([BVs[r * nc + kc] for r in range(nr)])
        caps.append(sec.mean(0))
    V = np.concatenate([V, BVs, np.array(caps)])
    for n_, kc in enumerate((0, NA)):
        ci = base + nr * nc + n_
        for r in range(nr):
            f = [base + r * nc + kc, base + ((r + 1) % nr) * nc + kc, ci]
            faces.append(f if kc == NA else f[::-1])
    f0 = faces[(NL + NR + 1) * NA]
    nrm = np.cross(V[f0[1]] - V[f0[0]], V[f0[2]] - V[f0[0]])
    if nrm @ (V[f0[0]] - (C + ax * ((V[f0[0]] - C) @ ax))) < 0:
        faces = [f[::-1] for f in faces]
    new_pieces.append((f"Cuff {side.upper()}", faces))

    # the tab: from the closure on over the underlap, one layer up (THICK), its end rounded
    NT, NW = 10, 6
    tb = len(V)
    pts = []
    margin = 4 * MM
    for i in range(NT + 1):
        a = a_close + da * i / NT
        f = i / NT
        half = (CUFF_LEN / 2 - margin) * (math.sqrt(max(0.0, 1 - ((f - 2 / 3) / (1 / 3)) ** 2)) if f > 2 / 3 else 1.0)
        half = max(half, 1.5 * MM)
        if i == 0:
            half = CUFF_LEN / 2 - margin
        for jw in range(NW + 1):
            t = t0 + CUFF_LEN / 2 + half * (2 * jw / NW - 1)
            for lay in (THICK * 1.05, THICK * 2.05):
                pts.append(C + ax * t + u_ * (A * kt(t, TP) + lay) * math.cos(a) + v_ * (B * kt(t, TP) + lay) * math.sin(a))
    P = np.array(pts)
    idx = lambda i, jw, lay: tb + (i * (NW + 1) + jw) * 2 + lay
    tf = []
    for i in range(NT):
        for jw in range(NW):
            tf.append([idx(i, jw, 1), idx(i + 1, jw, 1), idx(i + 1, jw + 1, 1), idx(i, jw + 1, 1)])
            tf.append([idx(i, jw, 0), idx(i, jw + 1, 0), idx(i + 1, jw + 1, 0), idx(i + 1, jw, 0)])
    for i in range(NT):
        tf.append([idx(i, 0, 0), idx(i + 1, 0, 0), idx(i + 1, 0, 1), idx(i, 0, 1)])
        tf.append([idx(i, NW, 1), idx(i + 1, NW, 1), idx(i + 1, NW, 0), idx(i, NW, 0)])
    for jw in range(NW):
        tf.append([idx(NT, jw, 0), idx(NT, jw + 1, 0), idx(NT, jw + 1, 1), idx(NT, jw, 1)])
        tf.append([idx(0, jw, 1), idx(0, jw + 1, 1), idx(0, jw + 1, 0), idx(0, jw, 0)])      # its root, on the band's end
    f0 = tf[0]
    nrm = np.cross(P[f0[1] - tb] - P[f0[0] - tb], P[f0[2] - tb] - P[f0[0] - tb])
    if nrm @ (P[f0[0] - tb] - (C + ax * ((P[f0[0] - tb] - C) @ ax))) < 0:
        tf = [f[::-1] for f in tf]
    V = np.concatenate([V, P])
    new_pieces.append((f"Cuff Tab {side.upper()}", tf))
    km = kt(t0 + CUFF_LEN / 2, TP)
    snaps = [C + ax * (t0 + CUFF_LEN / 2) + u_ * (A * km + 2 * THICK) * math.cos(a) + v_ * (B * km + 2 * THICK) * math.sin(a)
             for a in (a_close + da * 0.35, a_close + da * 0.8)]

    # the sleeve's open end onto the band's top edge (by angle round the band's axis), faded up the sleeve
    si = names.index(f"Sleeve {side.upper()}")
    sf = pieces[si][1]
    sv = sorted({i for f in sf for i in f})
    ec = {}
    for f in sf:
        for k in range(len(f)):
            e = tuple(sorted((f[k], f[(k + 1) % len(f)])))
            ec[e] = ec.get(e, 0) + 1
    T = (V[sv] - C) @ ax
    tmax = T.max()
    end_e = [e for e, c in ec.items() if c == 1 and min((V[e[0]] - C) @ ax, (V[e[1]] - C) @ ax) > tmax - 0.08
             and abs((V[e[1]] - V[e[0]]) @ ax) < 0.5 * np.linalg.norm(V[e[1]] - V[e[0]])]
    loop = sorted({i for e in end_e for i in e})
    ang = lambda p: math.atan2((p - C) @ v_ / B, (p - C) @ u_ / A)
    lt = np.array([(V[i] - C) @ ax for i in loop])
    lang = np.array([ang(V[i]) for i in loop])
    # the sleeve's end sewn inside the band: TUCK below its top edge, its outside IN_GAP inside the band's inner face (the
    # sleeve's leather is thickened inward later; on the band's middle, as first made, it crossed the band 503 times)
    target = {i: C + ax * (t0 + TUCK) + u_ * (A - IN_GAP) * math.cos(a) + v_ * (B - IN_GAP) * math.sin(a)
              for i, a in zip(loop, lang)}
    disp = {i: target[i] - V[i] for i in loop}
    order = np.argsort(lang)
    la, ld = lang[order], np.array([disp[loop[k]] for k in order])
    la_w = np.concatenate([la - 2 * math.pi, la, la + 2 * math.pi])
    ld_w = np.concatenate([ld, ld, ld])
    moved = []
    for i in sv:
        t = (V[i] - C) @ ax
        a = ang(V[i])
        d = np.array([np.interp(a, la_w, ld_w[:, c]) for c in range(3)])
        t_end = np.interp(a, la_w, np.concatenate([lt[order]] * 3))
        w = np.clip(1 - (t_end - t) / GATHER_FADE, 0, 1)
        w = w * w * (3 - 2 * w)
        if w > 0:
            V[i] = V[i] + d * w
            moved.append(float(np.linalg.norm(d * w)))
    # what of the sleeve lies within the band's depth (and its top roll) is inside it: held there by the band, IN_GAP in
    held_in = 0
    for i in sv:
        d_ = V[i] - C
        t = d_ @ ax
        if t0 - MOUTH < t < t1 + 2 * THICK:     # and MOUTH above it: the gathered cloth narrows into the band's mouth
            x_, y_ = d_ @ u_, d_ @ v_
            k_ = kt(t, TP)
            rho = math.hypot(x_ / (A * k_), y_ / (B * k_))
            lim = 1 - (IN_GAP + 0.3 * MM) / (B * k_)
            if rho > lim:
                V[i] = V[i] - (u_ * x_ + v_ * y_) * (1 - lim / rho)
                held_in += 1
    cuff_report_held = held_in
    # the sleeve ends at the band's seam: any of it further down the arm than TUCK below the band's top edge is cut off
    # (the second fresh-eyes review: a tongue of the left sleeve hung loose inside its cuff, a raw edge)
    beyond = {i for i in sv if (V[i] - C) @ ax > t0 + TUCK + 1.0 * MM}
    kept = [f for f in sf if not any(i in beyond for i in f)]
    trimmed = len(sf) - len(kept)
    pieces[si] = (pieces[si][0], kept)
    cuff_report[side] = dict(
        top_mm_below_elbow=round(t0 / MM, 1), circ_mm=round(circ / MM, 1), let_down_mm=round(drop / MM, 1), bottom_circ_mm=round(circ * (1 - TP) / MM, 1), taper=TP, oval_mm=[round(2 * A / MM, 1), round(2 * B / MM, 1)], ratio=round(ratio, 3),
        tilt_deg=round(math.degrees(tilt), 1),
        inside_gap_to_skin_mm=dict(min=round(float(gaps.min()), 1), p50=round(float(np.median(gaps)), 1), max=round(float(gaps.max()), 1)),
        sleeve_end=dict(loop_vertices=len(loop), end_mm_below_elbow=dict(min=round(float((lt.min() + (C - E) @ ax) / MM), 1),
                                                                          max=round(float((lt.max() + (C - E) @ ax) / MM), 1)),
                        moved_mm=dict(p50=round(float(np.median(moved)) / MM, 1), max=round(float(max(moved)) / MM, 1))),
        snaps=[[round(float(x), 4) for x in s] for s in snaps], sleeve_held_inside=cuff_report_held, sleeve_faces_trimmed=trimmed)
report["cuffs"] = cuff_report

# write the drape plus the cuffs, as MD writes it (mm; MD's x, y up, z = the workbench's y; winding reversed back)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(f"# {MD_OBJ.name} with the Blender cuffs (tools/create_crosswind_jacket_cuffs.py)\n")
    for x, y, z in V:
        fh.write(f"v {x / MM:.5f} {z / MM:.5f} {y / MM:.5f}\n")
    for name, faces in list(pieces) + new_pieces:
        fh.write(f"g {name}\n")
        for f in faces:
            fh.write("f " + " ".join(str(i + 1) for i in f[::-1]) + "\n")
REPORT.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("OUT", OUT, json.dumps(report["cuffs"]), flush=True)
