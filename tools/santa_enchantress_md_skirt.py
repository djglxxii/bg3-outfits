"""Santa's Enchantress skirt: the approved flat pattern sewn and draped in Marvelous Designer (stage 2b, 2026-12-14).

FORKED from tools/santa_enchantress_md_skirt.py (the same five-panel draft). Changed: paths, the band's heights, and her
left front seam sewn on down to the hem (the slit is on her right only, 99.4 cm to the hem). Velvet, not twill.
The user approved the pattern sheet 2026-12-14 ("approved, sew and drape it in MD").

What follows is the Tangerine Tide description, kept as written:

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/santa_enchantress_md_skirt.py -- avatar
          the HUM_F body in the rest pose, arms dropped (avatar.obj, for measuring) and the same with the seat's cleft
          filled to the tape line (avatar_hull.obj, the collider), from a read-only copy of the workbench
  python tools/santa_enchantress_md_skirt.py pieces
          each pattern piece as an OBJ placed on the dress form with its flat pattern as UVs, and outlines.json
  python tools/santa_enchantress_md_skirt.py drape [tag=v1] [pd=7] [steps=100,300,600,900] [fabric=twill] [dry=1]
          MD: put on (traced import), sew by position, fabric, band frozen, settle on the CPU, export every step, save
  python tools/santa_enchantress_md_skirt.py measure [tag=v1]
          projects/tangerine-tide/pattern/drape-<tag>.json

The pattern is projects/tangerine-tide/pattern/skirt.json (tools/tangerine_tide_skirt_pattern.py draft, which also
writes form-lines.json here: every drafted line down a panel, flat and as an arc on the form). The outer layer only:
centre front, two side panels, two back panels with their darts, the contour waistband. The front seams are sewn from
the waist to the slit top (z 91.7; the lowest 60 mm stay open), the side-back seams, the darts and the centre back
(zip closed as worn). No facing, rings, loops or thickness here.

Placement (references/marvelous-designer.md section 8): each panel's drafted lines are laid on the form (tape line +
ease, the front and back hanging from the fullest point above), spread evenly across the panel's arc so a dart is
placed open, pushed PLACE_OFF out so every point starts clear of the body and of the band, the flare pushed out with it,
and each panel's sewn edges placed GAP apart so MD does not weld them. The band is placed on the tape line + its ease
(3 mm at the waist seam, 8 mm at the top) and frozen: it is what holds the skirt.

Axes: Blender metres, +x the rig's _L side (mirror-handed workbench), +y front, z up. Heights in cm above the sole.
Numbers: [pattern] the approved draft; [orchestrator] the brief; [mine] this drape's own choice.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
D = ROOT / "reference/game/santa-enchantress/md"
PAT = ROOT / "projects/santa-enchantress/pattern"
SOLE = -0.00676                 # the workbench body's sole, world z (m) [measurements.json]

PLACE_OFF = 8.0                 # mm: panels placed this far outside the form, clear of the band's lower edge [mine]
GAP = 8.0                       # mm between sewn edges as placed (Gladiatrix's 8: touching edges weld) [mine]
STEP = 4.0                      # mm between outline points (mdsew)
EDGE_MM = {"side_L": 0.4, "side_R": 0.4}   # mm, per piece, default 1.0: see `panel` (picked by dry runs v1)
EDGE_NUDGE = 0.3                # mm: the edge column's waist point, in toward the hem (see `panel`)
ROTATE = {}                   # piece -> True to turn it 180 deg on MD's board (see `pieces`; tried in the v1 dry runs, not used)
COL_MM = 10.0                   # mm: most between grid columns across a panel [mine]
ORDER = ["band", "centre_front", "side_L", "side_R", "back_L", "back_R"]
MIRRORS = [("back_R", "back_L")]            # side_R is not MD's mirror of side_L: only side_R has the slit's V
SLIT_V_MM = 22.0                # mm cut off each slit edge at the hem, to 0 at the slit top: the slit hangs open as an
#                                 upside-down V (the user, 2026-12-14: "can't the slit be cut as a V"; drape v1 hung 9 mm open) [mine]
NAMES = {"band": "Waistband", "centre_front": "Centre front", "side_L": "Side L", "side_R": "Side R",
         "back_L": "Back L", "back_R": "Back R"}
FABDIR = "C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/"
FABRICS = {"twill": "V2_Woven_Twill_1", "suede": "V2_Animal_Alternatives_VeganSuede_1", "denim": "V2_Woven_Denim_1",
           "canvas": "V2_Woven_Canvas_1", "poplin": "V2_Woven_Poplin_1",
           "velveteen": "V2_Woven_Velvet_Velveteen_1", "velvet": "V2_Cut_Sew_Knit_Velvet_1"}
# seams: (piece A, corner, corner, piece B, corner, corner): A's first corner sewn to B's first
SEAMS = [("centre_front", "wl", "st_L", "side_L", "wf", "st"),          # 1 front seam L, waist to the slit top
         ("centre_front", "st_L", "hl", "side_L", "st", "hf"),          # 1b front seam L, on below the slit top: no slit on her left
         ("centre_front", "wr", "st_R", "side_R", "wf", "st"),          # 2 front seam R
         ("side_L", "wb", "hb", "back_L", "ws", "hs"),                  # 3 side-back seam L
         ("side_R", "wb", "hb", "back_R", "ws", "hs"),                  # 4 side-back seam R
         ("back_L", "wc", "hc", "back_R", "wc", "hc"),                  # 5+6 centre back, the zip closed as worn
         ("back_L", "dm_s", "dt", "back_L", "dm_c", "dt"),              # 7 dart L
         ("back_R", "dm_s", "dt", "back_R", "dm_c", "dt"),              # 8 dart R
         ("band", "e_L", "n1", "back_L", "wc", "dm_c"),                 # 9-15 the waist seam, band order from its _L end
         ("band", "n1", "n2", "back_L", "dm_s", "ws"),
         ("band", "n2", "n3", "side_L", "wb", "wf"),
         ("band", "n3", "n4", "centre_front", "wl", "wr"),
         ("band", "n4", "n5", "side_R", "wf", "wb"),
         ("band", "n5", "n6", "back_R", "ws", "dm_s"),
         ("band", "n6", "e_R", "back_R", "dm_c", "wc")]


def write_obj(path, V, F, UV, name):
    """V in Blender metres -> MD's frame (x, z, y); the swap mirrors, so faces are reversed (as tools/gladiatrix_md_mini.py)."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    if UV is not None:
        lines += [f"vt {u:.6f} {v:.6f}" for u, v in UV]
        lines += ["f " + " ".join(f"{i + 1}/{i + 1}" for i in f[::-1]) for f in F]
    else:
        lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in F]
    path.write_text("\n".join(lines) + "\n")


# ==================================================================================================== Blender: avatar
def avatar():
    import bpy
    D.mkdir(parents=True, exist_ok=True)
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    arm_groups = {g.index for g in body.vertex_groups
                  if any(k in g.name for k in ("Arm", "Elbow", "Wrist", "Hand", "Finger", "Thumb", "Index", "Middle",
                                                "Ring", "Pinky", "Clavicle", "Scapula", "Shoulder"))}
    armw = np.zeros(len(body.data.vertices))
    for v in body.data.vertices:
        armw[v.index] = sum(g.weight for g in v.groups if g.group in arm_groups)
    dg = bpy.context.evaluated_depsgraph_get()
    e = body.evaluated_get(dg)
    m = e.to_mesh()
    V = np.array([tuple(body.matrix_world @ v.co) for v in m.vertices])
    F = [tuple(p.vertices) for p in m.polygons if max(armw[i] for i in p.vertices) < .3]
    e.to_mesh_clear()
    sole = float(V[:, 2].min())
    keepf = [f for f in F if all(.40 <= V[i][2] <= 1.30 for i in f)]
    used = sorted({i for f in keepf for i in f})
    re = {o: n for n, o in enumerate(used)}
    AV = V[used]
    AF = [tuple(re[i] for i in f) for f in keepf]
    write_obj(D / "avatar.obj", AV, AF, None, "avatar")

    # the collider: the seat's cleft filled to the tape line, and a strip between the thighs under the seat
    # (references/marvelous-designer.md section 8, "Fill only the cleft in the collider"; the Gladiatrix mini's region)
    import patternlib as pl
    sl = AV[np.abs(AV[:, 2] - 1.0) < .01]
    cy0 = float((sl[:, 1].max() + sl[:, 1].min()) / 2)
    HV, moved = AV.copy(), 0
    for k, q in enumerate(AV):
        # the strip between the thighs runs down past this skirt's hem (86.3 cm) [mine]. Not the fix for drape v2's centre
        # back fold (the user: "a butt-crack crease"): the cloth hung 93 mm off the centre there, outside any collider;
        # a sheet across the thighs' backs at the slices' hull (68-105 mm) touched nothing and was taken out
        if not ((.955 <= q[2] <= 1.13 and abs(q[0]) < .07) or (.835 <= q[2] < .955 and abs(q[0]) < .04)) or q[1] >= cy0:
            continue
        H = np.array(pl.hull(AV[np.abs(AV[:, 2] - q[2]) < .006][:, :2]))
        d = np.array([q[0], q[1] - cy0])
        d /= np.linalg.norm(d)
        best = 0.0
        for a_, b_ in zip(H, np.roll(H, -1, 0)):
            e_ = b_ - a_
            den = d[0] * e_[1] - d[1] * e_[0]
            if abs(den) < 1e-12:
                continue
            tt = (a_[0] * e_[1] - (a_[1] - cy0) * e_[0]) / den
            uu = (a_[0] * d[1] - (a_[1] - cy0) * d[0]) / den
            if tt > 0 and -1e-9 <= uu <= 1 + 1e-9:
                best = max(best, tt)
        if best > math.hypot(q[0], q[1] - cy0) + .001:
            HV[k] = (d[0] * best, cy0 + d[1] * best, q[2])
            moved += 1
    write_obj(D / "avatar_hull.obj", HV, AF, None, "avatar")
    print(f"OUT avatar {len(AV)} vertices, {len(AF)} faces, sole {sole:.5f} (pattern {SOLE}); cleft fill moved {moved}",
          flush=True)


# ==================================================================================================== pieces (plain Python)
def pieces():
    import patternlib as pl
    FL = json.loads((D / "form-lines.json").read_text())
    S = json.loads((PAT / "body-sections.json").read_text())
    Zs = np.array(FL["Zs"])
    FORM = np.array(FL["FORM"])
    AF = np.array(FL["AF"])
    c0 = np.array(FL["c0_mm"])
    NK = len(Zs)
    tdeg = np.arange(181)

    def t_of(i, arc):
        return float(np.interp(abs(arc), AF[i], tdeg))

    def p3(i, arc, off=0.0):
        """The form's point at station i, arc mm from the centre front (negative: the -x side), off mm further out."""
        t = t_of(i, arc)
        r = float(np.interp(t, np.arange(360), FORM[i])) + off
        s = 1 if arc >= 0 else -1
        tr = math.radians(t)
        return np.array([c0[0] + s * r * math.sin(tr), c0[1] + r * math.cos(tr), Zs[i] * 10])

    def th(i, arc):
        """The signed angle (radians) from the centre front, + toward +x, of the form's point at arc."""
        return math.radians(t_of(i, arc)) * (1 if arc >= 0 else -1)

    def to_world(P):
        P = np.asarray(P, float)
        return np.c_[P[:, 0] / 1000, P[:, 1] / 1000, SOLE + P[:, 2] / 1000]

    out_lines, built = {}, {}

    def panel(name, lines, mirror=False, dart=None, vcut=None):
        """lines: the drafted lines across the panel (flat NKx2, arc NK), left to right as seen from outside.
        dart: (index of leg1, index of leg2, i_tip): no faces between the legs above the tip, one vertex below."""
        L = [dict(flat=np.array(l["flat"], float), arc=np.array(l["arc"], float)) for l in lines]
        if mirror:
            L = [dict(flat=l["flat"] * [-1, 1], arc=-l["arc"]) for l in L][::-1]
            if dart:
                n = len(L)
                dart = (n - 1 - dart[1], n - 1 - dart[0], dart[2])
        if vcut:
            # the slit's V: below the slit top, the panel narrowed from its slit edge ("first" or "last" line) by
            # w(i), 0 at the slit top to SLIT_V_MM at the hem; every line keeps its place along the panel's width
            # (flat x and arc scaled toward the other edge), so the cut is a straight line from the apex to the hem
            edge, i0 = vcut
            k_cut, k_keep = (0, -1) if edge == "first" else (-1, 0)
            fx_keep, fx_cut = L[k_keep]["flat"][:, 0].copy(), L[k_cut]["flat"][:, 0].copy()
            ar_keep, ar_cut = L[k_keep]["arc"].copy(), L[k_cut]["arc"].copy()
            for i in range(i0, NK):
                w = SLIT_V_MM * (Zs[i0] - Zs[i]) / (Zs[i0] - Zs[-1])
                sf = 1 - w / abs(fx_cut[i] - fx_keep[i])
                sa = 1 - w / abs(ar_cut[i] - ar_keep[i])
                for l in L:
                    l["flat"][i, 0] = fx_keep[i] + (l["flat"][i, 0] - fx_keep[i]) * sf
                    l["arc"][i] = ar_keep[i] + (l["arc"][i] - ar_keep[i]) * sa
        # columns: each drafted line, with columns between so none is over COL_MM apart (none between a dart's legs)
        # between drafted lines, a Catmull-Rom spline through them (each side of a dart on its own), so the waist and
        # hem run smoothly: joined straight, each drafted line left a kink that MD's tracer split a line at (dry run v1)
        groups = [(0, len(L) - 1)] if not dart else [(0, dart[0]), (dart[1], len(L) - 1)]

        def grp(j):
            return next(g for g in groups if g[0] <= j <= g[1])

        def ctrl(j, g):
            if j < g[0]:
                return 2 * L[g[0]]["flat"] - L[g[0] + 1]["flat"]
            if j > g[1]:
                return 2 * L[g[1]]["flat"] - L[g[1] - 1]["flat"]
            return L[j]["flat"]
        cols = []                                         # flat NKx2 per column, left to right
        for j in range(len(L)):
            if j == 0:
                cols.append(L[0]["flat"])
                continue
            a, b = L[j - 1]["flat"], L[j]["flat"]
            if dart and j - 1 == dart[0]:
                cols.append(b)
                continue
            g = grp(j - 1)
            p0, p1, p2, p3_ = ctrl(j - 2, g), a, b, ctrl(j + 1, g)
            n = max(1, int(math.ceil(np.abs(b[:, 0] - a[:, 0]).max() / COL_MM)))
            for k in range(1, n + 1):
                t = k / n
                cols.append(.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3_) * t * t +
                                  (-p0 + 3 * p1 - 3 * p2 + p3_) * t ** 3))
        dart_cols = None
        if dart:                                          # (indices before the 1 mm column goes in)                                          # the legs' column indices
            acc, idx = 0, {}
            for j in range(len(L)):
                if j == 0:
                    idx[0] = 0
                    continue
                a, b = L[j - 1]["flat"], L[j]["flat"]
                n = 1 if (dart and j - 1 == dart[0]) else max(1, int(math.ceil(np.abs(b[:, 0] - a[:, 0]).max() / COL_MM)))
                acc += n
                idx[j] = acc
            dart_cols = (idx[dart[0]], idx[dart[1]], dart[2])
        # a column 1 mm in from the left edge: MD's tracer breaks the outline at the vertex after the piece's top-left
        # corner whatever the OBJ's order (dry runs v1); this makes that stray line 1 mm long instead of 6-16 mm
        d0 = float(np.linalg.norm(cols[1][0] - cols[0][0]))
        cols.insert(1, cols[0] + (cols[1] - cols[0]) * (EDGE_MM.get(name, 1.0) / d0))
        if dart_cols:
            dart_cols = (dart_cols[0] + 1, dart_cols[1] + 1, dart_cols[2])
        C = len(cols)
        a_first, a_last = L[0]["arc"], L[-1]["arc"]
        x_first, x_last = L[0]["flat"][:, 0], L[-1]["flat"][:, 0]
        # placed arcs: spread evenly across the panel by flat x, GAP/2 in from each sewn edge
        sgn = np.sign(a_last - a_first)
        a0, a1 = a_first + sgn * GAP / 2, a_last - sgn * GAP / 2
        # the flare's push: the panel's flat width over its arc on the form (only where there is no dart)
        V, UV, vid = [], [], {}
        for i in range(NK):
            span = abs(th(i, a_last[i]) - th(i, a_first[i]))
            wflat = abs(x_last[i] - x_first[i])
            warc = abs(a_last[i] - a_first[i])
            push = 0.0
            if not (dart_cols and i < dart_cols[2]):
                push = max(0.0, wflat - warc) / max(span, 1e-6)
            for c in range(C):
                if dart_cols and i >= dart_cols[2] and c == dart_cols[1]:
                    vid[(i, c)] = vid[(i, dart_cols[0])]
                    continue
                f = cols[c][i]
                u = (f[0] - x_first[i]) / (x_last[i] - x_first[i])
                arc = a0[i] + (a1[i] - a0[i]) * u
                V.append(p3(i, arc, PLACE_OFF + push))
                UV.append(f)
                vid[(i, c)] = len(V) - 1
        # and that column's waist point 0.3 mm in toward the hem (as the band's notches): on a straight waist (drape v3,
        # the hem lift off) the tracer dropped the collinear 1 mm point and broke the line 23 mm in instead
        k1 = vid[(0, 1)]
        UV[k1] = np.array([UV[k1][0], UV[k1][1] - EDGE_NUDGE])
        F = []
        for i in range(NK - 1):
            for c in range(C - 1):
                if dart_cols and c == dart_cols[0]:
                    continue                              # the dart's open wedge; below the tip the legs are one column
                q = [vid[(i, c)], vid[(i, c + 1)], vid[(i + 1, c + 1)], vid[(i + 1, c)]]
                if len(set(q)) == 4:
                    F.append(q)
        built[name] = dict(V=np.array(V), UV=np.array(UV, float), F=F, vid=vid, C=C, dart=dart_cols,
                           start=vid[(NK - 1, C // 2)])
        return built[name]

    # ---------------------------------------------------------------- the panels
    i_slit = FL["i_slit"]
    cf = panel("centre_front", FL["centre_front"], vcut=("last", i_slit))     # her right: the last line
    sideL = panel("side_L", FL["side_L"])                # drafted from the side-back seam (u 0, left) to the front seam
    sideR = panel("side_R", FL["side_L"], mirror=True, vcut=("first", i_slit))   # mirrored: its front seam is first
    bl = FL["back_L"]
    backL = panel("back_L", bl, dart=(3, 4, FL["i_tip"]))
    backR = panel("back_R", bl, mirror=True, dart=(3, 4, FL["i_tip"]))
    last = NK - 1

    def cn(b, pairs):
        return {nm: b["vid"][rc] for nm, rc in pairs.items()}
    C_ = lambda b: b["C"] - 1                            # noqa: E731
    named = {
        "centre_front": cn(cf, {"hl": (last, 0), "st_L": (i_slit, 0), "wl": (0, 0), "wr": (0, C_(cf)),
                                "st_R": (i_slit, C_(cf)), "hr": (last, C_(cf))}),
        "side_L": cn(sideL, {"hf": (last, C_(sideL)), "st": (i_slit, C_(sideL)), "wf": (0, C_(sideL)),
                             "wb": (0, 0), "hb": (last, 0)}),
        "side_R": cn(sideR, {"hf": (last, 0), "st": (i_slit, 0), "wf": (0, 0), "wb": (0, C_(sideR)),
                             "hb": (last, C_(sideR))}),
    }
    for nm, b, cb_left in (("back_L", backL, True), ("back_R", backR, False)):
        l1, l2, it = b["dart"]
        cbc, sbc = (0, C_(b)) if cb_left else (C_(b), 0)
        leg_cb, leg_sd = (l1, l2) if cb_left else (l2, l1)
        named[nm] = cn(b, {"hc": (last, cbc), "wc": (0, cbc), "dm_c": (0, leg_cb), "dt": (it, l1), "dm_s": (0, leg_sd),
                           "ws": (0, sbc), "hs": (last, sbc)})
    notches = {"centre_front": ["st_L", "st_R"], "side_L": ["st"], "side_R": ["st"]}

    # ---------------------------------------------------------------- the waistband: on the tape line + ease, frozen
    B = FL["band"]
    zS = np.array(S["z_cm"])
    Rh = np.array(S["r_mm"])
    Rh = (Rh + Rh[:, (-np.arange(360)) % 360]) / 2       # left and right averaged, as the draft

    def ring(zcm, ease, n=720):
        r = np.array([np.interp(zcm, zS, Rh[:, t]) for t in range(360)]) + ease
        t = 180 - 360 * np.arange(n + 1) / n             # from the centre back round the +x side
        rr = np.interp(t % 360, np.r_[np.arange(360), 360], np.r_[r, r[0]])
        P = np.c_[c0[0] + rr * np.sin(np.radians(t)), c0[1] + rr * np.cos(np.radians(t)), np.full(n + 1, zcm * 10)]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        return P, s
    WB_LO, WB_HI = Zs[0], json.loads((ROOT / "projects/santa-enchantress/reference/pack/pieces.json").read_text(
        encoding="utf-8"))["stations"]["skirt_waist"][1]
    Plo, slo = ring(WB_LO, B["ease_lo"])
    Phi, shi = ring(WB_HI, B["ease_top"])
    nu, nv = 600, 4                                      # fine: the band's stray break is one column (3.3 mm at 240)
    V, UV = [], []
    us = np.r_[0, EDGE_MM.get("band", 1.0) / B["Lb"], np.arange(1, nu + 1) / nu]   # the same 1 mm column at its _L end
    nu = len(us) - 1
    for j in range(nv + 1):
        v = j / nv
        for k in range(nu + 1):
            u = us[k]
            a = -math.pi / 2 - B["ang"] / 2 + u * B["ang"]
            r = B["Rout"] - v * B["H"]
            UV.append((r * math.cos(a), r * math.sin(a) + B["Rout"]))
            pl_ = np.array([np.interp(GAP / 2 + u * (slo[-1] - GAP), slo, Plo[:, q]) for q in range(3)])
            ph_ = np.array([np.interp(GAP / 2 + u * (shi[-1] - GAP), shi, Phi[:, q]) for q in range(3)])
            V.append(pl_ + (ph_ - pl_) * v)
    F = [[j * (nu + 1) + k, j * (nu + 1) + k + 1, (j + 1) * (nu + 1) + k + 1, (j + 1) * (nu + 1) + k]
         for j in range(nv) for k in range(nu)]
    cum = np.cumsum(B["seglen"])[:-1] / B["Lb"]
    bn = {"e_L": 0, "e_R": nu, "t_R": nv * (nu + 1) + nu, "t_L": nv * (nu + 1)}
    for q, c in enumerate(cum):
        bn[f"n{q + 1}"] = int(np.argmin(np.abs(us - c)))
    built["band"] = dict(V=np.array(V), UV=np.array(UV), F=F, start=nv * (nu + 1) + nu // 2)
    named["band"] = bn
    notches["band"] = [f"n{q + 1}" for q in range(len(cum))]
    print("band notches at u", [round(c, 4) for c in cum], "lower edge placed",
          round(slo[-1] - GAP, 1), "flat", round(B["Lb"], 1), "| top placed", round(shi[-1] - GAP, 1), "flat", round(B["Lt"], 1))

    # ---------------------------------------------------------------- write: orient, notches, OBJs, outlines
    outl, report = {}, {}
    for name in ORDER:
        b = built[name]
        # the OBJ starts at the middle of an unsewn edge (the hem, the band's top): MD's tracer broke a line one vertex
        # after the first vertex (dry run v1: every waist edge split 3-16 mm from the corner the OBJ started at)
        st = b["start"]
        loop0 = pl.boundary_loop(b["F"])
        k_ = loop0.index(st)
        st2 = loop0[(k_ + 1) % len(loop0)]                # its neighbour along the open edge becomes vertex 1
        perm = [st, st2] + [v for v in range(len(b["V"])) if v not in (st, st2)]
        inv = {o: n for n, o in enumerate(perm)}
        b["V"], b["UV"] = b["V"][perm], b["UV"][perm]
        b["F"] = [[inv[v] for v in f] for f in b["F"]]
        named[name] = {k: inv[v] for k, v in named[name].items()}
        # and its first face is the one at that start vertex, wound so its first edge is the open edge: the break was
        # one vertex along the first face's first edge, not at the first vertex
        F = b["F"]
        k = next(j for j, f in enumerate(F) if 0 in f)
        f0 = F[k]
        r = f0.index(0)
        f0 = f0[r:] + f0[:r]
        b["F"] = [f0] + F[:k] + F[k + 1:]
        P, UVm, F = to_world(b["V"]), b["UV"].copy(), b["F"]
        # UV winding against the outward normal (as the Gladiatrix mini's `orient`)
        f = F[len(F) // 2]
        a_, b_, c_ = P[f[0]], P[f[1]], P[f[2]]
        n3 = np.cross(b_ - a_, c_ - a_)
        outw = np.array([a_[0] - c0[0] / 1000, a_[1] - c0[1] / 1000, 0])
        ua, ub, uc = UVm[f[0]], UVm[f[1]], UVm[f[2]]
        n2 = (ub[0] - ua[0]) * (uc[1] - ua[1]) - (ub[1] - ua[1]) * (uc[0] - ua[0])
        flipped = bool((n3 @ outw > 0) != (n2 > 0))
        if flipped:
            UVm[:, 0] = UVm[:, 0].max() - UVm[:, 0]
        if ROTATE.get(name, False):
            # turned 180 deg on MD's board (the same grain, the same winding): MD's tracer breaks the outline next to
            # the piece's top-left corner on the board, wherever the OBJ starts (dry runs v1); turned, that corner is a
            # hem corner, where both edges are unsewn
            UVm = -UVm
        UVm -= UVm.min(0)
        loop = pl.boundary_loop(F)
        nb_count = len({v for f in F for v in f})
        # notches: 0.8 mm into the piece, so the tracer breaks the line there
        for nm in notches.get(name, []):
            v = named[name][nm]
            k = loop.index(v)
            pa, pc = UVm[loop[k - 1]], UVm[loop[(k + 1) % len(loop)]]
            t = pc - pa
            nrm = np.array([-t[1], t[0]]) / np.linalg.norm(t)
            inside = UVm.mean(0) - UVm[v]
            depth = .3 if name == "band" else .8          # the band's columns are 1.3 mm apart: 0.8 traced as 3 lines
            UVm[v] = UVm[v] + nrm * depth * (1 if nrm @ inside > 0 else -1)
        rev = {v: nm for nm, v in named[name].items()}
        ks = [k for k, v in enumerate(loop) if v in rev]
        k0 = ks[0]
        order_ = [loop[(k0 + j) % len(loop)] for j in range(len(loop))]
        pts, names, lastp = [], [], None
        for v in order_:
            q = UVm[v]
            if v in rev:
                pts.append([float(q[0]), float(q[1]), 0])
                names.append(rev[v])
                lastp = q
            elif np.linalg.norm(q - lastp) >= STEP:
                pts.append([float(q[0]), float(q[1]), 2])
                lastp = q
        signed = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2
        outl[name] = dict(points=pts, corners=names, ccw=bool(signed > 0))
        write_obj(D / f"{name}.obj", P, F, UVm / 1000, name)
        # placed area against cut area, and the closest point to the band's lower edge / the body's tape line
        def area3(Q, F):
            return sum(np.linalg.norm(np.cross(Q[f[1]] - Q[f[0]], Q[f[2]] - Q[f[0]])) / 2 +
                       (np.linalg.norm(np.cross(Q[f[2]] - Q[f[0]], Q[f[3]] - Q[f[0]])) / 2 if len(f) == 4 else 0) for f in F)
        U3 = np.c_[UVm, np.zeros(len(UVm))]
        ratio = area3(P * 1000, F) / area3(U3, F)
        report[name] = dict(vertices=len(P), faces=len(F), loop=len(loop), used=nb_count, uv_flipped=flipped,
                            placed_over_cut_area=round(ratio, 4), flat_mm=np.round(UVm.max(0), 1).tolist(),
                            corners=names, outline_points=len(pts))
        print(name, report[name], flush=True)
    (D / "outlines.json").write_text(json.dumps(outl))
    (D / "pieces-report.json").write_text(json.dumps(report, indent=1))


# ==================================================================================================== MD: drape
def dialogs_now():
    return sorted(p.name for p in (D / "dialogs").glob("*"))


def md_call(code, timeout, log):
    import mdsew
    before = set(dialogs_now())
    r = mdsew.md(code, timeout, watch=False)
    new = sorted(set(dialogs_now()) - before)
    if new:
        log.setdefault("dialogs", []).extend(new)
        print("DIALOGS closed by the watcher:", new, flush=True)
    return r


def drape(opts):
    import mdsew
    log = {}
    O = json.loads((D / "outlines.json").read_text())
    r = md_call("import utility_api\nutility_api.NewProject()\nresult = 1", 120, log)
    if r.get("error"):
        raise SystemExit(r["error"])
    # the _R panels are MD's mirrors of the _L ones: the tracer split the two backs differently (dry run v1: back_R's
    # centre back in two lines at the flare's start, back_L's in one), so the pair would not sew alike
    mirrors = [] if opts.get("mirror") == "0" else MIRRORS
    order = mdsew.placed_order(ORDER, mirrors)
    r = md_call(mdsew.md_vars(CLEAN="", AVATAR=(D / opts.get("avatar", "avatar_hull.obj")).as_posix(),
                              OBJS=[f"{D.as_posix()}/{n}.obj" for n in ORDER], ORDER=ORDER, MIRRORS=mirrors,
                              NAMES=[NAMES[n] for n in order]) + mdsew.PLACE, 900, log)
    if r.get("error"):
        raise SystemExit(r["error"])
    placed = r["result"]["pieces"]
    (D / f"placed-{opts.get('tag', 'v1')}.json").write_text(json.dumps(placed))
    # corner bits under 2 mm (the stray breaks left at 0.4-1.3 mm) sew nothing and could be claimed by both seams
    # that meet at their corner; drop them from the matching (a local wrap, the library is unchanged)
    _runs = mdsew.seam_runs
    mdsew.seam_runs = lambda *a, **k: (lambda r: ([x for x in r[0] if x[1] >= 2.0], r[1]))(_runs(*a, **k))
    pairs, fit, report = mdsew.sew_by_position(O, placed, order, SEAMS, by=opts.get("by", "box"),
                                                slack=float(opts.get("slack", 6)))
    shrink = mdsew.shrinkage(fit, order)
    shrink[order.index("band")] = 100.0                  # frozen where it is placed
    print("shrinkage back to the cut size, % per piece:", dict(zip(order, shrink)))
    for n in order:
        f, sc = fit[n], fit[n]["scale"]
        print(f"{n}: {len(f['lines'])} traced lines; MD's piece {100 * (1 / sc[0] - 1):+.2f}% across, "
              f"{100 * (1 / sc[1] - 1):+.2f}% up; points within {f['worst']:.1f} mm of the draft")
    print("\n".join(report))
    log.update(order=order, shrink=dict(zip(order, shrink)), sewing=report, pairs=pairs)
    tag = opts.get("tag", "v1")
    if opts.get("dry") == "1":
        (D / f"drape-{tag}-log.json").write_text(json.dumps(log, indent=1, default=str))
        return
    fab = FABDIR + FABRICS[opts.get("fabric", "velveteen")] + ".zfab"
    steps = [int(s) for s in opts.get("steps", "100,300,600,900").split(",")]
    head = mdsew.md_vars(DRAPE=f"{D.as_posix()}/drape-{tag}-", ZPRJ=f"{D.as_posix()}/santa-skirt-{tag}.zprj",
                         FABRIC=fab, PAIRS=pairs, LAYER=[0] * len(order), SHRINK=shrink,
                         FROZEN=[order.index("band")], PD=float(opts.get("pd", 7)), STEPS=steps)
    r = md_call(head + mdsew.SIMULATE, 3000, log)
    print("MD", r.get("error") or r["result"], flush=True)
    log["simulate"] = r.get("error") or r["result"]
    # what MD says about the fabric and the solver
    r = md_call("import fabric_api, pattern_api, utility_api\n"
                "result = dict(fabric=[fabric_api.GetFabricName(fabric_api.GetFabricIndexForPattern(p)) for p in range(pattern_api.GetPatternCount())],"
                " quality=str(utility_api.GetSimulationQuality()))", 120, log)
    log["state"] = r.get("error") or r["result"]
    print("state", log["state"])
    (D / f"drape-{tag}-log.json").write_text(json.dumps(log, indent=1, default=str))


def measure(opts):
    import mdsew
    tag = opts.get("tag", "v1")
    steps = opts.get("steps", "100,300,600,900").split(",")
    frames = [(fr, D / f"drape-{tag}-{fr}.obj") for fr in ["start"] + steps]
    print("\n".join(mdsew.measure_lines(mdsew.measure_drape(frames, D / "avatar.obj"), frames,
                                        height_offset_cm=-SOLE * 100)))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cmd = args[0] if args else ""
    opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
    if cmd == "avatar":
        avatar()
    elif cmd == "pieces":
        pieces()
    elif cmd == "drape":
        drape(opts)
    elif cmd == "measure":
        measure(opts)
    else:
        raise SystemExit(__doc__)
