"""Santa's Enchantress skirt: measure the body, draft the flat pattern, draw the pattern sheet (stage 2b,
references/pattern-drafting.md). No Marvelous Designer, no modelling: the flat pieces only.

FORKED from tools/tangerine_tide_skirt_pattern.py (an A-line mini drafted the same way; Tangerine Tide is not released,
so this is its method, not an approved recipe). The user, 2026-12-14: "go with MD" after the cut from Larian's bandit
skirt failed three times (handbook 2026-12-14). Kept: the five panels, the dress form (tape line + ease, sides close,
front/back hanging plumb), the centre back zip and darts, the flare at the centre front and back. Changed: heights
(waistband 108-111 under the belt, hem 86.3, slit top 99.4: pieces.json v8 stations), no rings or loops, and the slit
only on her right front seam (the drape sews the left one closed, tools/santa_enchantress_md_skirt.py); the velvet's
fur hem band is its own piece.

What follows is Tangerine Tide's description of the method, kept as written:

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/santa_enchantress_skirt_pattern.py -- measure
          the body's sections in the rest pose -> projects/santa-enchantress/pattern/body-sections.json (read-only: the
          workbench is never saved)
  python tools/santa_enchantress_skirt_pattern.py draft
          measurements.json, skirt.json (patternlib), pattern-sheet.png and .svg, the self-check on stdout

The garment (pieces.json v6, objects.md "After the block-out"): a short A-line skirt of five panels (centre front, a
side panel round each hip with no side seam, two back panels), a straight waistband (z 114.2 to 117.9 cm above the
sole), a concealed centre back zip, two back darts, a level hem at z 85.7, the lowest 120 mm of each front seam open
as a slit (pieces.json v9, 2026-12-12; 60 mm until drape v4, set by the movement study). Close at the sides (6 mm off the hip and outer thigh, no flare); loose at the front and back, hanging from
the hips and the seat on the tape-measure line.

Method. The dress form is the body's tape-measure line (the convex hull of each slice, arms dropped) plus the fit,
exactly as the approved block-out built it (tools/create_tangerine_tide_blockout.py, pass 2): front and back hang
straight down from the fullest point above (a running maximum of the hull radius from the waist down) + ease; the
sides follow the hull + 6 mm; blended by the angle from the side line. Each panel is a straight-skirt block whose width
at every height is its arc on that form between its two seam lines; the flare is added only to the centre front and
the back panels, from the hip line to the hem. Each edge's flat length is matched to its seam line's length on the
form, segment by segment (dy = sqrt(L3^2 - dx^2)), so the two sides of a seam agree and their notches meet.

Axes (Blender, metres): +y front, +x the rig's _L side (the workbench is mirror-handed), z up. Heights are cm above
the sole. Angle t from the centre front (+y) toward +x, about the hip box's centre c0 (the block-out's).

Numbers: [measured] on the workbench body; [pack] the approved views / pieces.json; [block-out] the approved block-out's
choices; [mine] this draft's own choice, unconfirmed.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "projects/santa-enchantress/pattern"
SECTIONS = OUT / "body-sections.json"
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))

ST = json.loads((ROOT / "projects/santa-enchantress/reference/pack/pieces.json").read_text(encoding="utf-8"))["stations"]
HEM = ST["skirt_hem"]                        # 86.3 [pack]
WB_LO, WB_HI = ST["skirt_waist"]             # 108, 111: under the belt [pack v5]
SLIT_TOP = ST["slit_top"]                    # 99.4 [pack]
RINGS_Z = ()                                 # no rings on this skirt
C0 = (0.0001, -0.0199)                       # the block-out's hull centre (m) [block-out]
Z0, Z1, DZ = 80.0, 124.0, 0.5                # section heights (cm)
NT = 360                                     # angles, 1 degree apart


# ===================================================================================================== measure (Blender)
def measure():
    import bpy
    import numpy as np
    import patternlib as pl
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    me = body.data
    V = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])          # base mesh: the rest pose
    ARMG = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Shoulder", "Elbow", "Wrist", "Finger"))}
    arm = np.array([sum(e.weight for e in v.groups if e.group in ARMG) > 0.5 for v in me.vertices])
    sole = float(V[:, 2].min())
    E = np.array(sorted({tuple(sorted(e)) for e in me.edge_keys}))
    E = E[~arm[E].any(1)]
    c0 = np.array(C0)
    th = np.radians(np.arange(NT))
    D = np.c_[np.sin(th), np.cos(th)]

    def section(zcm):
        a, b = V[E[:, 0]], V[E[:, 1]]
        h = sole + zcm / 100
        m = (a[:, 2] - h) * (b[:, 2] - h) <= 0
        a, b = a[m], b[m]
        t = (h - a[:, 2]) / np.where(np.abs(b[:, 2] - a[:, 2]) < 1e-9, 1e-9, b[:, 2] - a[:, 2])
        p = (a + (b - a) * t[:, None])[:, :2]
        return p[np.abs(p[:, 0]) < 0.30]

    def ray(hp, d):
        best = None
        for p, q in zip(hp, np.roll(hp, -1, 0)):
            e = q - p
            M = np.array([[d[0], -e[0]], [d[1], -e[1]]])
            if abs(np.linalg.det(M)) < 1e-12:
                continue
            r, u = np.linalg.solve(M, p - c0)
            if r > 0 and -1e-6 <= u <= 1 + 1e-6:
                best = r if best is None else max(best, r)
        return best

    zs = np.round(np.arange(Z0, Z1 + DZ / 2, DZ), 2)
    R, G, W, DEPTH, NLOOP = [], [], [], [], []
    for z in zs:
        p = section(z)
        hp = pl.hull(p)
        R.append([round(1000 * ray(hp, d), 2) for d in D])
        G.append(round(1000 * pl.perimeter(hp), 1))
        W.append(round(1000 * float(p[:, 0].max() - p[:, 0].min()), 1))
        DEPTH.append(round(1000 * float(p[:, 1].max() - p[:, 1].min()), 1))
    rest = bpy.data.objects["Armature"].data.pose_position
    data = {"about": "Santa's Enchantress skirt: the HUM_F body's sections in the rest pose (base mesh, the arms' vertices "
                     "dropped, |x| < 0.30 m), read from reference/game/workbench/santa-enchantress.blend by "
                     "tools/santa_enchantress_skirt_pattern.py measure. r_mm[z][t]: the convex hull's radius from c0 along "
                     "angle t (degrees from the centre front toward +x, the rig's _L side). girth_mm: the hull's "
                     "perimeter (the tape). All measured.",
            "sole_world_z_m": round(sole, 5), "c0_m": list(C0), "armature_pose_position": rest,
            "z_cm": zs.tolist(), "t_deg": list(range(NT)), "girth_mm": G, "width_x_mm": W, "depth_y_mm": DEPTH,
            "r_mm": R}
    OUT.mkdir(parents=True, exist_ok=True)
    SECTIONS.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    print("OUT sections", SECTIONS, len(zs), "heights; sole", round(sole, 4))


if "bpy" in sys.modules and "measure" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False:
    measure()
    sys.exit(0)


# ===================================================================================================== draft (plain Python)
# Design numbers. [block-out] = tools/create_tangerine_tide_blockout.py pass 2, approved with the pack; [pack] =
# pieces.json v6 or the approved views; [mine] = this draft's choice, unconfirmed.
EASE_WAIST, EASE_HIP = 3.0, 6.0     # mm off the tape line, front and back: 3 at the waist seam to 6 from 6 cm below [block-out]
SIDE_OFF = 6.0                      # mm off the hip and outer thigh at the sides, no hang [pack: side_standoff_mm]
SIDE_FULL, SIDE_ZERO = 25.0, 60.0   # deg from the side line: all side within 25, all front/back past 60 [block-out]
FRONT_SEAM_T = 56.2                 # the front seam at the hem, deg from the centre front (|x| 156 mm) [block-out]
SIDEBACK_T = 110.0                  # the side-back seam at the hem, deg from the centre front: 20 deg behind the side
#                                     line, at the back view's silhouette, so the plain back shows no seam and the rings
#                                     (35 mm radius) clear it [mine]
FLARE_CF = 15.0                     # mm added at each edge of the centre front panel at the hem, from 0 at the hip line:
#                                     the painted front's half-width grows 191 -> 206 mm from z 100 to 86 [mine, from pack]
FLARE_CB = 0.0                      # Santa's Enchantress drape v2 (2026-12-14): at 5.0 the centre back still folded in
#                                     under the seat, 22 mm inside the plumb line at the hem (the user: "a butt-crack crease")
#                                     Tangerine Tide's note follows. mm added at the centre back edge of each back panel at the hem, from 0 at the
#                                     zip's end [mine; drafted 15.0]. Drape v3 (2026-12-11, level hem): 15 each side
#                                     had nowhere to swing and folded the centre back in under the seat, 28 mm inside
#                                     the cloth's own hull at the hem
DART_FROM_CB = 70.0                 # mm round the waist seam from the centre back to the dart [mine]: the back view
#                                     draws it about 90 mm out [pack, by eye], but the side-back seam (at the view's
#                                     silhouette) is only 114 mm from CB there, so at 90 the dart sat 24 mm from the seam
DART_LEN = 100.0                    # [pack]
DART_SHARE = 0.5                    # the darts take this share of the back panel's seat-to-waist reduction [mine]
DART_MAX = 25.0                     # mm: more than this in a 100 mm dart puckers at the tip [mine, tailoring rule of thumb]
CB_IN = 0.0                         # mm taken in at the CB at the waist seam: none. The form's CB line already follows
#                                     the swayback and the seat, so a take-in here would only skew the panel [mine]
ZIP_MM = 180.0                      # from the band's top [pack]
# REJECTED 2026-12-15 (1.0.0.3), and removed: a band whose top rose 30 mm to a point at the centre back, to cover the
# cleft the in-game back view showed. The user: "the back looks ridiculous now because its just pulled up ... you went
# the direction of modifying the clothing to match the body"; off the body it was a spike at the zip that no tailor
# would cut. The cleft is answered by a thong instead (the user's choice). AGENTS.md, "What would a real tailor do?".
BAND_EASE = 3.0                     # mm off the tape line at the band's lower edge (the waist seam): tight [block-out waist
#                                     ease]. The skirt's waist edges come out a few mm longer than the form's girth and are
#                                     eased in
BAND_EASE_TOP = 4.0                 # mm off the tape line at the band's top edge: the tee's hem (z 117.4) is tucked under
#                                     it [orchestrator, provisional, 2026-12-11 drape v1; was 3.0 = BAND_EASE: upper edge
#                                     709.7 -> 741.1 mm]
MD_DIR = ROOT / "reference/game/santa-enchantress/md"   # the form's lines for placing the pieces in Marvelous Designer
RING_OD, RING_ID = 50.0, 28.0       # [pack v9, movement study; 70/48 until drape v4]
RING_FWD = 40.0                     # mm forward of the side line, on the panel [pack v9]
LOOP_W, LOOP_TAB = 12.0, 20.0       # loop width [pack]; stitched tab length past each ring's rim [mine]
HEM_SQUARED = False                 # the centre front and back panels' hem squared to the flared edge by lifting each
#                                     whole line (rise x u^2) [mine, drafted True]. Off since drape v3 (2026-12-11): the
#                                     lift curved the waist edge too (the centre front's dipped 11.5 mm), and a panel
#                                     with a curved top sewn to a level band hangs as a cone from the waist: drapes v1
#                                     (twill) and v2 (suede) stood 16-33 mm further out than the form at the front from
#                                     z 105 down, came to a prow at the centre front, and lifted the centre back hem
#                                     12 mm. Each line keeps its length on the form either way
STEP = 0.5                          # cm between stations


def smoothstep(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def draft():
    import numpy as np
    import patternlib as pl

    S = json.loads(SECTIONS.read_text(encoding="utf-8"))
    zg = np.array(S["z_cm"])
    Rraw = np.array(S["r_mm"])
    Rraw = (Rraw + Rraw[:, (-np.arange(NT)) % NT]) / 2                        # left and right averaged (they agree to 0.4 mm)
    # the dress form's surface is the tape line smoothed as the block-out smoothed it (3 cm, 15 deg), never inside it
    k = np.ones(7) / 7
    Rs = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, mode="edge"), k, "valid"), 0, Rraw)
    Rs = np.apply_along_axis(lambda r: np.convolve(np.r_[r[-7:], r, r[:7]], np.ones(15) / 15, "valid"), 1, Rs)
    Rs = np.maximum(Rs, Rraw)
    G = np.array(S["girth_mm"])
    c0 = np.array(C0) * 1000

    def body_r(z):
        return np.array([np.interp(z, zg, Rs[:, t]) for t in range(NT)])

    def girth(z):
        return float(np.interp(z, zg, G))

    # landmarks [measured]
    zz = np.arange(88, 110.01, 0.5)
    Z_HIP = float(zz[np.argmax([girth(z) for z in zz])])
    Z_SEAT = float(zz[np.argmax([np.interp(z, zg, Rraw[:, 180]) for z in zz])])
    zw_ = np.arange(110, 124.01, 0.5)
    Z_WAIST_NAT = float(zw_[np.argmin([girth(z) for z in zw_])])

    # stations, waist seam (k = 0) down to the hem
    Zs = sorted({WB_LO, HEM, SLIT_TOP, Z_HIP, *np.round(np.arange(WB_LO, HEM, -STEP), 2)}, reverse=True)
    Zs = np.array([z for z in Zs if HEM <= z <= WB_LO])
    NK = len(Zs)
    TH = np.radians(np.arange(NT))
    DIR = np.c_[np.sin(TH), np.cos(TH)]

    def ease(z):
        return EASE_WAIST + (EASE_HIP - EASE_WAIST) * min(1.0, max(0.0, (WB_LO - z) / 6.0))

    w_side = np.array([smoothstep((SIDE_ZERO - min(abs(t - 90), abs(t - 270))) / (SIDE_ZERO - SIDE_FULL)) for t in range(NT)])
    BODY = np.array([body_r(z) for z in Zs])
    HANG = np.maximum.accumulate(BODY, axis=0)                   # cloth falls from what holds it: running max downward
    def side_off(z):                                             # 3 mm at the waist seam to 6 from 6 cm down [block-out]
        return EASE_WAIST + (SIDE_OFF - EASE_WAIST) * min(1.0, max(0.0, (WB_LO - z) / 6.0))

    FORM = np.array([(HANG[i] + ease(z)) * (1 - w_side) + (BODY[i] + side_off(z)) * w_side for i, z in enumerate(Zs)])

    def arcs(Rk):
        q = c0 + Rk[:181, None] * DIR[:181]
        return np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]

    AF = np.array([arcs(FORM[i]) for i in range(NK)])          # form: arc from CF, t = 0..180 deg
    AB = np.array([arcs(BODY[i]) for i in range(NK)])          # body tape line
    tdeg = np.arange(181)

    def theta_of(i, a, A=AF):
        return float(np.interp(abs(a), A[i], tdeg))

    def p3(i, a, R=FORM):
        t = theta_of(i, a, AF if R is FORM else AB)
        r = float(np.interp(t, np.arange(NT), R[i]))
        tr = math.radians(t)
        return np.array([c0[0] + r * math.sin(tr), c0[1] + r * math.cos(tr), Zs[i] * 10])

    A90, A180 = AF[:, 90], AF[:, 180]
    a_f = np.interp(FRONT_SEAM_T, tdeg, AF[-1]) / A90[-1]
    a_b = (np.interp(SIDEBACK_T, tdeg, AF[-1]) - A90[-1]) / (A180[-1] - A90[-1])
    AFS = a_f * A90                                              # the front seam, arc from CF on the form
    ASB = A90 + a_b * (A180 - A90)                               # the side-back seam
    seam_t = dict(front=[theta_of(i, AFS[i]) for i in (0, NK - 1)], sideback=[theta_of(i, ASB[i]) for i in (0, NK - 1)])

    def line(arc, X, y0=0.0):
        """A line down the panel: its arc from CF on the form and its flat x at every station. Flat y from the hem up:
        each segment as long in the flat as on the form (dy = sqrt(L3^2 - dx^2))."""
        P = np.array([p3(i, arc[i]) for i in range(NK)])
        L3 = np.linalg.norm(np.diff(P, axis=0), axis=1)          # segment k: station k to k+1 (k+1 lower)
        dX = np.diff(np.asarray(X, float))
        bad = int((np.abs(dX) > L3).sum())
        dy = np.sqrt(np.maximum(L3 ** 2 - dX ** 2, 0))
        y = np.zeros(NK)
        y[-1] = y0
        for kk in range(NK - 2, -1, -1):
            y[kk] = y[kk + 1] + dy[kk]
        return np.c_[X, y], L3, bad

    def flare(z, start, F):
        return F * min(1.0, max(0.0, (start - z) / (start - HEM)))

    i_slit = int(np.where(np.isclose(Zs, SLIT_TOP))[0][0])
    i_hip = int(np.where(np.isclose(Zs, Z_HIP))[0][0])
    problems = []

    # ------------------------------------------------------------------ centre front panel (seen from outside)
    Fcf = np.array([flare(z, Z_HIP, FLARE_CF) for z in Zs])
    # its edge slope over the flare, for a hem square to the flared edge
    seamP = np.array([p3(i, AFS[i]) for i in range(NK)])
    run = float(np.linalg.norm(np.diff(seamP[i_hip:], axis=0), axis=1).sum())
    W = AFS[-1] + FLARE_CF
    rise_cf_was = (FLARE_CF / run) * W / 2
    rise_cf = rise_cf_was if HEM_SQUARED else 0.0
    US = np.linspace(-1, 1, 13)
    cf_lines = {}
    for u in US:
        ln, L3, bad = line(np.abs(u) * AFS, u * (AFS + Fcf), rise_cf * u * u)
        cf_lines[round(u, 4)] = ln
        if bad:
            problems.append(f"centre front line u={u:.2f}: {bad} segments wider than long")
    R_, L_ = cf_lines[1.0], cf_lines[-1.0]
    cf_runs = [("hem", [cf_lines[round(u, 4)][-1] for u in US]),
               ("slit_R", R_[i_slit:][::-1]),
               ("front_seam_R", R_[:i_slit + 1][::-1]),
               ("waist", [cf_lines[round(u, 4)][0] for u in US[::-1]]),
               ("front_seam_L", L_[:i_slit + 1]),
               ("slit_L", L_[i_slit:])]

    # ------------------------------------------------------------------ side panel, her _L side (front to the right)
    sd_lines = {}
    US2 = np.linspace(0, 1, 9)                                   # 0: the side-back seam, 1: the front seam
    for u in US2:
        arc = ASB + u * (AFS - ASB)
        ln, L3, bad = line(arc, A90 - arc)
        sd_lines[round(u, 4)] = ln
        if bad:
            problems.append(f"side line u={u:.2f}: {bad} segments wider than long")
    grain_side, _, _ = line(A90, np.zeros(NK))
    Fr, Bk = sd_lines[1.0], sd_lines[0.0]
    side_runs = [("hem", [sd_lines[round(u, 4)][-1] for u in US2]),
                 ("slit", Fr[i_slit:][::-1]),
                 ("front_seam", Fr[:i_slit + 1][::-1]),
                 ("waist", [sd_lines[round(u, 4)][0] for u in US2[::-1]]),
                 ("back_seam", Bk)]

    # ------------------------------------------------------------------ back panel, her _L side (centre back to the left)
    BT = A180 - ASB                                              # body arc, centre back to the side-back seam
    red_back = float(np.interp(Z_SEAT, Zs[::-1], BT[::-1]) - BT[0])
    D = round(min(DART_MAX, DART_SHARE * red_back))
    # the centre back line on the form, and the zip's end on it
    cbP = np.array([p3(i, A180[i]) for i in range(NK)])
    cb_s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cbP, axis=0), axis=1))]      # length from the waist seam
    zip_on_skirt = ZIP_MM - (WB_HI - WB_LO) * 10
    Z_ZIP = float(np.interp(zip_on_skirt, cb_s, Zs))
    Fcb = np.array([flare(z, Z_ZIP, FLARE_CB) for z in Zs])
    cbin = np.array([CB_IN * max(0.0, 1 - s / 100.0) for s in cb_s])
    xc = CB_IN + DART_FROM_CB + D / 2                            # the dart's centre line, flat
    dP = np.array([p3(i, A180[i] - (DART_FROM_CB + D / 2)) for i in range(NK)])
    d_s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(dP, axis=0), axis=1))]
    # the dart's width at each station: tapered to the tip with no corner (a straight-sided dart left a kink in the
    # side-back edge at the tip's height), its sides curved in a little [mine]
    dw = np.array([D * max(0.0, 1 - s / DART_LEN) ** 2 for s in d_s])
    bd = xc - dw / 2 - cbin                                      # body arc from CB to the dart's CB-side leg

    def back_line(b, right_of_dart):
        X = cbin - Fcb * (1 - b / BT) + b + (dw if right_of_dart else 0)
        return line(A180 - b, X)

    W_b = BT[-1] + FLARE_CB
    cbP_run = float(np.linalg.norm(np.diff(cbP[Zs <= Z_ZIP + 1e-9], axis=0), axis=1).sum())
    rise_b_was = (FLARE_CB / cbP_run) * W_b / 2
    rise_b = rise_b_was if HEM_SQUARED else 0.0
    bk_left, bk_right = [], []
    for f in (0, 1 / 3, 2 / 3):
        ln, _, bad = back_line(f * bd, False)
        bk_left.append(ln)
    leg1, _, _ = back_line(bd, False)
    leg2, _, _ = back_line(bd, True)
    for f in (1 / 3, 2 / 3, 1):
        ln, _, bad = back_line(bd + f * (BT - bd), True)
        bk_right.append(ln)
    # the hem rises toward the flared centre back, square to it; re-run each line from its hem height
    allb = bk_left + [leg1, leg2] + bk_right
    xs_hem = np.array([ln[-1, 0] for ln in allb])
    xr = xs_hem.max()
    shifted = []
    for ln in allb:
        u = (xr - ln[-1, 0]) / (xr - xs_hem.min())
        shifted.append(ln + np.array([0, rise_b * u * u]))
    bk_left, leg1, leg2, bk_right = shifted[:3], shifted[3], shifted[4], shifted[5:]

    # true the waist edges: each panel's interior line tops onto a smooth curve (a quadratic in x through the two end
    # tops, least squares), the corners where seams and dart legs start left where they are, so no seam changes length.
    # Drape v1's dry run: MD's tracer split a waist edge at the 2-4 deg wobbles of the side panels' line tops and at a
    # 24 deg kink beside each back dart's mouth (the line next to leg 2 stood 3.1 mm proud), and a split line can't be
    # sewn whole to the band [2026-12-11, mine]
    trued = {}

    def true_tops(group, key, curve=True):
        X = np.array([ln[0, 0] for ln in group])
        Y = np.array([ln[0, 1] for ln in group])
        x0, x1, y0, y1 = X[0], X[-1], Y[0], Y[-1]
        base = y0 + (y1 - y0) * (X - x0) / (x1 - x0)
        q = (X - x0) * (X - x1)
        c = float(((Y - base) * q).sum() / max((q * q).sum(), 1e-9)) if curve else 0.0
        new = base + c * q
        for ln, yn in zip(group[1:-1], new[1:-1]):
            ln[0, 1] = yn
        trued[key] = round(float(np.abs(new - Y).max()), 2)
    true_tops([cf_lines[round(u, 4)] for u in US], "centre_front")
    true_tops([sd_lines[round(u, 4)] for u in US2], "side")
    true_tops(bk_left + [leg1], "back_cb_of_dart")
    true_tops([leg2] + bk_right, "back_side_of_dart", curve=False)   # 44 mm, 4 tops: a quadratic still turned 15-17 deg
    i_tip = int(np.argmax(d_s >= DART_LEN))
    t_ = (DART_LEN - d_s[i_tip - 1]) / (d_s[i_tip] - d_s[i_tip - 1])
    tip = leg1[i_tip - 1] + t_ * (leg1[i_tip] - leg1[i_tip - 1])
    # the zip's end on the flat CB edge, at its length from the top
    cb = bk_left[0]
    seg = np.linalg.norm(np.diff(cb, axis=0), axis=1)
    s_cb = np.r_[0, np.cumsum(seg)]
    j = int(np.searchsorted(s_cb, zip_on_skirt))
    zip_pt = cb[j - 1] + (zip_on_skirt - s_cb[j - 1]) / seg[j - 1] * (cb[j] - cb[j - 1])
    cb_upper = np.vstack([cb[:j], zip_pt])
    cb_lower = np.vstack([zip_pt, cb[j:]])
    SB = bk_right[-1]
    back_runs = [("hem", [ln[-1] for ln in [bk_left[0], bk_left[1], bk_left[2], leg1] + bk_right]),
                 ("side_seam", SB[::-1]),
                 ("waist_side", [ln[0] for ln in bk_right[::-1]] + [leg2[0]]),
                 ("dart_b", np.vstack([leg2[:i_tip], tip])),
                 ("dart_a", np.vstack([tip, leg1[:i_tip][::-1]])),
                 ("waist_cb", [leg1[0]] + [ln[0] for ln in bk_left[::-1]]),
                 ("cb_zip", cb_upper),
                 ("cb", cb_lower)]

    # ------------------------------------------------------------------ pieces
    def build(name, runs, grain=(0.0, 1.0), notes=None):
        pts, edges = [], {}
        for nm, run in runs:
            run = [tuple(map(float, p)) for p in run]
            i0 = len(pts)
            pts += run[:-1]
            edges[nm] = (i0, len(pts))
        n = len(pts)
        edges = {k: (a % n, b % n) for k, (a, b) in edges.items()}
        return pl.Piece(name, [tuple(np.round(p, 2)) for p in pts], edges, grain, notes or {})

    def mirror(name, runs, notes=None):
        rr = [(nm, [(-p[0], p[1]) for p in run][::-1]) for nm, run in runs[::-1]]
        k0 = [nm for nm, _ in rr].index("hem")
        return build(name, rr[k0:] + rr[:k0], notes=notes)

    def ren(runs, m):
        return [(m.get(nm, nm), r) for nm, r in runs]

    cf = build("centre_front", cf_runs, notes={"cut": "1, on the fold or whole; + 1 facing"})
    side_L = build("side_L", side_runs, notes={"cut": "1 + 1 facing; side_R is its mirror"})
    side_R = mirror("side_R", side_runs)
    back_L = build("back_L", back_runs, notes={"cut": "1 + 1 facing; back_R is its mirror"})
    back_R = mirror("back_R", back_runs)

    # waistband: a contour band (an annular sector), its lower edge the skirt's waist edges end to end
    order = [(back_L, "waist_cb"), (back_L, "waist_side"), (side_L, "waist"), (cf, "waist"), (side_R, "waist"),
             (back_R, "waist_side"), (back_R, "waist_cb")]
    skirt_len = [p.edge_length(e) for p, e in order]
    Ls = float(sum(skirt_len))
    Lb = girth(WB_LO) + 2 * math.pi * BAND_EASE                  # the band's lower edge: the form's girth at the seam
    seglen = [L * Lb / Ls for L in skirt_len]                    # the skirt's waist eased in, evenly
    Lt = girth(WB_HI) + 2 * math.pi * BAND_EASE_TOP
    H = (WB_HI - WB_LO) * 10
    Rin = H * Lt / (Lb - Lt)
    Rout = Rin + H
    ang = Lt / Rin
    def arcpt(r, a):
        return (r * math.cos(a), r * math.sin(a))
    a0, a1 = -math.pi / 2 - ang / 2, -math.pi / 2 + ang / 2
    band_runs = []
    acc = 0.0
    names = ["w_back_L_cb", "w_back_L_side", "w_side_L", "w_centre_front", "w_side_R", "w_back_R_side", "w_back_R_cb"]
    for nm, L in zip(names, seglen):
        aa, bb = a0 + acc / Rout, a0 + (acc + L) / Rout
        m = max(2, int(math.ceil((bb - aa) * Rout / 8)))
        band_runs.append((nm, [arcpt(Rout, aa + (bb - aa) * q / m) for q in range(m + 1)]))
        acc += L
    band_runs.append(("end_R", [arcpt(Rout, a1), arcpt(Rin, a1)]))
    m = int(math.ceil(ang * Rin / 8))
    band_runs.append(("top", [arcpt(Rin, a1 - ang * q / m) for q in range(m + 1)]))
    band_runs.append(("end_L", [arcpt(Rin, a0), arcpt(Rout, a0)]))
    band_runs = [(nm, [(p[0], p[1] + Rout) for p in r]) for nm, r in band_runs]
    band = build("waistband", band_runs, grain=(1.0, 0.0),
                 notes={"cut": "outer face shown; cut 1 as two halves joined at the top fold, or a facing; interfaced"})

    S_ = pl.Seam
    seams = [S_(("centre_front", "front_seam_L"), ("side_L", "front_seam"), name="1 front seam L"),
             S_(("centre_front", "slit_L"), ("side_L", "slit"), name="1b front seam L below the slit top (her left has no slit)"),
             S_(("centre_front", "front_seam_R"), ("side_R", "front_seam"), name="2 front seam R"),
             S_(("side_L", "back_seam"), ("back_L", "side_seam"), name="3 side-back seam L"),
             S_(("side_R", "back_seam"), ("back_R", "side_seam"), name="4 side-back seam R"),
             S_(("back_L", "cb"), ("back_R", "cb"), name="5 centre back below the zip"),
             S_(("back_L", "cb_zip"), ("back_R", "cb_zip"), name="6 centre back zip (closed as worn)"),
             S_(("back_L", "dart_b"), ("back_L", "dart_a"), name="7 dart L"),
             S_(("back_R", "dart_b"), ("back_R", "dart_a"), name="8 dart R")]
    for k_, ((p, e), nm) in enumerate(zip(order, names)):
        seams.append(S_(("waistband", nm), (p.name, e), name=f"{9 + k_} waist seam {p.name}.{e}, skirt eased"))
    pieces = [cf, side_L, side_R, back_L, back_R, band]

    # ------------------------------------------------------------------ rings and loops on the side panel (pattern coords)
    def side_y(z):
        return float(np.interp(z, Zs[::-1], grain_side[::-1, 1]))
    rings, loops = [], []
    for z in RINGS_Z:
        yc = side_y(z)
        rings.append(dict(z_cm=z, centre_mm=[RING_FWD, round(yc, 1)], od_mm=RING_OD, id_mm=RING_ID, forward_of_side_line_mm=RING_FWD))
    r_ = RING_OD / 2
    up, lo = (rings[0]["centre_mm"][1], rings[1]["centre_mm"][1]) if rings else (0.0, 0.0)
    loops = [] if not rings else [dict(what="top loop: over the upper ring's top rim, both ends stitched side by side above it",
                  x_mm=[RING_FWD - LOOP_W / 2, RING_FWD + LOOP_W / 2], y_mm=[round(up + r_ - 6, 1), round(up + r_ + LOOP_TAB, 1)]),
             dict(what="joining strip: round the upper ring's bottom rim and the lower ring's top rim, stitched along its length",
                  x_mm=[RING_FWD - LOOP_W / 2, RING_FWD + LOOP_W / 2], y_mm=[round(lo + r_ - 6, 1), round(up - r_ + 6, 1)]),
             dict(what="bottom loop: under the lower ring's bottom rim, both ends stitched side by side below it",
                  x_mm=[RING_FWD - LOOP_W / 2, RING_FWD + LOOP_W / 2], y_mm=[round(lo - r_ - LOOP_TAB, 1), round(lo - r_ + 6, 1)])]

    notes = {"form": "tape line (convex hull) + ease, front/back hang from the fullest point above, sides hull + 6 mm",
             "ease_mm": f"waist seam {EASE_WAIST}, hips and below {EASE_HIP} (front/back, on the hang); sides {SIDE_OFF}",
             "flare_mm": f"centre front {FLARE_CF} each edge from z {Z_HIP}; back {FLARE_CB} at each CB edge from z {Z_ZIP:.1f}",
             "dart_mm": f"{D} wide x {DART_LEN:.0f} long, {DART_FROM_CB:.0f} from CB at the waist seam",
             "zip_mm": f"{ZIP_MM:.0f} from the band's top ({zip_on_skirt:.0f} on the skirt's CB)",
             "seams_on_body_deg": seam_t}
    pat = pl.Pattern("santa-enchantress skirt (outer layer)", pieces, seams, notes)
    prob, rows = pat.check()
    problems += prob

    # ------------------------------------------------------------------ the self-check
    def width_at(piece_lines_r, piece_lines_l, i):
        return float(piece_lines_r[i, 0] - piece_lines_l[i, 0])
    chk = {}
    chk["seams"] = rows
    chk["waistband"] = dict(skirt_waist_edges=round(Ls, 1), eased_in=round(Ls - Lb, 1), lower_edge=round(Lb, 1), body_girth_at_lower=round(girth(WB_LO), 1),
                            lower_ease=round(Lb - girth(WB_LO), 1), upper_edge=round(Lt, 1),
                            body_girth_at_upper=round(girth(WB_HI), 1), upper_ease=round(Lt - girth(WB_HI), 1),
                            contour_radius_inner=round(Rin, 1), contour_angle_deg=round(math.degrees(ang), 1),
                            straight_band_cut_to_lower_edge_gap_at_top_mm=round((Lb - girth(WB_HI)) / (2 * math.pi) - BAND_EASE_TOP, 1),
                            straight_band_cut_to_upper_edge_short_at_lower_mm=round(Lb - Lt, 1))
    hem = {p.name: round(p.edge_length("hem"), 1) for p in pieces if "hem" in p.edges}
    chk["hem"] = dict(per_panel=hem, total=round(sum(hem.values()), 1), hip_girth=round(girth(Z_HIP), 1),
                      hem_over_hip=round(sum(hem.values()) - girth(Z_HIP), 1),
                      body_girth_at_hem=round(girth(HEM), 1), form_girth_at_hem=round(2 * AF[-1, 180], 1))
    chk["side_panel_width"] = {f"z{Zs[i]:.1f}": round(width_at(Fr, Bk, i), 1) for i in (0, i_hip, i_slit, NK - 1)}
    chk["centre_front_width"] = {f"z{Zs[i]:.1f}": round(width_at(R_, L_, i), 1) for i in (0, i_hip, NK - 1)}
    chk["back_width"] = {f"z{Zs[i]:.1f}": round(float(SB[i, 0] - cb[i, 0]), 1) for i in (0, NK - 1)}
    # ring clearance: the side panel's half-widths on the form at the rings' top, centre and bottom
    clear = {}
    for z in RINGS_Z:
        for dzc in (r_ / 10, 0, -r_ / 10):
            zz_ = z + dzc
            fr = float(np.interp(zz_, Zs[::-1], (A90 - AFS)[::-1]))
            bk = float(np.interp(zz_, Zs[::-1], (ASB - A90)[::-1]))
            clear[f"z{zz_:.1f}"] = dict(to_front_seam=round(fr - r_ - RING_FWD, 1), to_sideback_seam=round(bk - r_ + RING_FWD, 1))
    chk["ring_clearance_mm"] = clear
    chk["dart"] = dict(width=D, back_panel_reduction_seat_to_waist=round(red_back, 1), tip_z_cm=round(float(np.interp(DART_LEN, d_s, Zs)), 1))
    chk["hem_squared_rise_mm"] = dict(used=HEM_SQUARED, centre_front=round(rise_cf_was, 1), back=round(rise_b_was, 1))
    chk["waist_trued_mm"] = trued                                 # most a line top moved, per group
    chk["problems"] = problems

    # ------------------------------------------------------------------ measurements.json
    def body_arc(z, t0, t1):
        i = int(np.argmin(np.abs(Zs - z)))
        return float(np.interp(t1, tdeg, AB[i]) - np.interp(t0, tdeg, AB[i]))
    stations = {"waistband_top": WB_HI, "waist_seam (waistband_lower_edge)": WB_LO,
                "seat_fullest": Z_SEAT, "hip_widest": Z_HIP, "slit_top": SLIT_TOP, "hem": HEM}
    arcs_out = {}
    for nm, z in stations.items():
        if z > WB_LO + 1e-6:
            continue
        i = int(np.argmin(np.abs(Zs - z)))
        tf, tb = theta_of(i, AFS[i]), theta_of(i, ASB[i])
        arcs_out[nm] = dict(z_cm=z, seam_deg=dict(front=round(tf, 1), sideback=round(tb, 1)),
                            body=dict(cf_to_front_seam=round(body_arc(z, 0, tf), 1),
                                      front_seam_to_side_line=round(body_arc(z, tf, 90), 1),
                                      side_line_to_sideback_seam=round(body_arc(z, 90, tb), 1),
                                      sideback_seam_to_cb=round(body_arc(z, tb, 180), 1),
                                      half_girth=round(body_arc(z, 0, 180), 1)),
                            form=dict(cf_to_front_seam=round(AFS[i], 1), front_seam_to_side_line=round(A90[i] - AFS[i], 1),
                                      side_line_to_sideback_seam=round(ASB[i] - A90[i], 1),
                                      sideback_seam_to_cb=round(A180[i] - ASB[i], 1), half_girth=round(A180[i], 1)))

    def vlen(R, t, z0, z1):
        sel = (Zs <= z0 + 1e-9) & (Zs >= z1 - 1e-9)
        idx = np.where(sel)[0]
        P = np.array([[c0[0] + R[i, t] * math.sin(math.radians(t)), c0[1] + R[i, t] * math.cos(math.radians(t)), Zs[i] * 10] for i in idx])
        return round(float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()), 1)
    M = {"about": "Santa's Enchantress skirt, Body Type 1 (HUM_F), rest pose: measured on the workbench body "
                  "(reference/game/workbench/santa-enchantress.blend, HUM_F_NKD_Body_A_Mesh base mesh, arms dropped) by "
                  "tools/santa_enchantress_skirt_pattern.py. Girths: the tape (convex hull perimeter of the slice). Heights: "
                  "cm above the sole. Sections: body-sections.json. Seam positions are design numbers (see construction.md); "
                  "the arcs between them are measured on the body's tape line ('body') and on the dress form the pattern "
                  "is drafted on ('form' = tape line + ease, front/back hanging).",
         "sole_world_z_m": S["sole_world_z_m"], "c0_m": S["c0_m"],
         "heights_cm": {"natural_waist (narrowest girth, 110-124)": dict(z=Z_WAIST_NAT, source="measured"),
                        "waistband_top": dict(z=WB_HI, source="pack"), "waist_seam": dict(z=WB_LO, source="pack"),
                        "seat_fullest (furthest back, 88-110)": dict(z=Z_SEAT, source="measured"),
                        "hip_widest (largest girth, 88-110)": dict(z=Z_HIP, source="measured"),
                        "slit_top": dict(z=SLIT_TOP, source="pack"), "hem": dict(z=HEM, source="pack")},
         "girths_mm (measured)": {"natural_waist": round(girth(Z_WAIST_NAT), 1), "waistband_top": round(girth(WB_HI), 1),
                                  "waist_seam": round(girth(WB_LO), 1),
                                  "seat_fullest": round(girth(Z_SEAT), 1), "hip_widest": round(girth(Z_HIP), 1),
                                  "slit_top": round(girth(SLIT_TOP), 1),
                                  "hem": round(girth(HEM), 1)},
         "half_arcs_mm (measured, split at the seams)": arcs_out,
         "lengths_mm (measured along the tape line / along the form, vertical lines)": {
             nm: dict(waist_seam_to_hip_body=vlen(BODY, t, WB_LO, Z_HIP), waist_seam_to_hem_body=vlen(BODY, t, WB_LO, HEM),
                      waist_seam_to_hip_form=vlen(FORM, t, WB_LO, Z_HIP), waist_seam_to_hem_form=vlen(FORM, t, WB_LO, HEM),
                      plumb=round((WB_LO - HEM) * 10, 1))
             for nm, t in (("centre_front", 0), ("side_line", 90), ("centre_back", 180))},
         "standoff_form_minus_body_mm": {f"z{Zs[i]:.1f}": dict(front=round(FORM[i, 0] - BODY[i, 0], 1),
                                                               side=round(FORM[i, 90] - BODY[i, 90], 1),
                                                               back=round(FORM[i, 180] - BODY[i, 180], 1))
                                         for i in (0, i_hip, i_slit, NK - 1)},
         "left_right": "the body is symmetric: the radii left and right agree within 0.4 mm (z 113-115), 0.1 mm elsewhere"}
    (OUT / "measurements.json").write_text(json.dumps(M, indent=1) + "\n", encoding="utf-8")
    pat.notes["rings_on_side_panel"] = rings
    pat.notes["ring_loops"] = loops
    pl.to_json(pat, OUT / "skirt.json")
    # the form's lines, for placing each piece in Marvelous Designer (tools/santa_enchantress_md_skirt.py): each drafted
    # line down a panel as its flat points and its arc from the centre front on the form at every station
    def dump(lines_arcs):
        return [dict(flat=np.round(f, 3).tolist(), arc=np.round(a, 3).tolist()) for f, a in lines_arcs]
    form_lines = dict(
        about="the dress form (tape line + ease) and each drafted line down the panels: flat mm (seen from outside) and "
              "arc mm from the centre front on the form, at each station (waist seam down to the hem); +x side (_L)",
        Zs=Zs.tolist(), c0_mm=c0.tolist(), FORM=np.round(FORM, 2).tolist(), AF=np.round(AF, 2).tolist(),
        i_slit=i_slit, i_tip=i_tip, tip=np.round(tip, 3).tolist(),
        centre_front=dump([(cf_lines[round(u, 4)], np.abs(u) * AFS * (1 if u <= 0 else -1)) for u in US]),
        side_L=dump([(sd_lines[round(u, 4)], ASB + u * (AFS - ASB)) for u in US2]),
        back_L=dump([(ln, A180 - b) for ln, b in zip(bk_left + [leg1, leg2] + bk_right,
                                                      [0 * bd, bd / 3, 2 * bd / 3, bd, bd,
                                                       bd + (BT - bd) / 3, bd + 2 * (BT - bd) / 3, BT])]),
        band=dict(Lb=Lb, Lt=Lt, H=H, Rin=Rin, Rout=Rout, ang=ang, seglen=seglen, names=names,
                  ease_lo=BAND_EASE, ease_top=BAND_EASE_TOP))
    MD_DIR.mkdir(parents=True, exist_ok=True)
    (MD_DIR / "form-lines.json").write_text(json.dumps(form_lines) + "\n", encoding="utf-8")
    pl.sheet(pat, OUT / "pattern-sheet.svg", title="Santa's Enchantress skirt, outer layer (mm)")
    (OUT / "self-check.json").write_text(json.dumps(chk, indent=1) + "\n", encoding="utf-8")
    draw_sheet(pat, rings, loops, chk, M, dict(D=D, Z_HIP=Z_HIP, Z_ZIP=Z_ZIP, tip=tip.tolist(), zip_pt=zip_pt.tolist(),
                                              i_slit=i_slit, hip_y={"centre_front": float(R_[i_hip, 1]), "side_L": float(grain_side[i_hip, 1])}))
    print(json.dumps(chk, indent=1))


# ===================================================================================================== the sheet (PIL)
SEAM_COL = [(214, 39, 40), (31, 119, 180), (44, 160, 44), (148, 103, 189), (255, 127, 14), (23, 190, 207),
            (227, 119, 194), (140, 86, 75), (188, 189, 34)]


def draw_sheet(pat, rings, loops, chk, M, info):
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    S = 2.0                                                      # px per mm
    try:
        font = ImageFont.truetype("arial.ttf", 15)
        small = ImageFont.truetype("arial.ttf", 13)
        big = ImageFont.truetype("arialbd.ttf", 24)
        bold = ImageFont.truetype("arialbd.ttf", 16)
    except OSError:
        font = small = big = bold = ImageFont.load_default()
    # seam colours: the waist seam is one colour for all its segments
    col = {}
    for k, s in enumerate(pat.seams):
        c = SEAM_COL[k % len(SEAM_COL)] if not s.name.split(" ", 1)[1].startswith("waist seam") else (90, 90, 90)
        if "dart" in s.name:
            c = (227, 119, 194)
        for end in (s.a, s.b):
            col[end] = (c, s.name.split(" ")[0])
    size = {p.name: (np.array(p.points).max(0) - np.array(p.points).min(0)) * S for p in pat.pieces}
    layout, y0 = {}, 130
    for row in (("side_R", "centre_front", "side_L"), ("back_R", "back_L", "waistband")):
        x = 170
        for nm in row:
            layout[nm] = (x, y0)
            x += size[nm][0] + 110
        y0 += max(size[nm][1] for nm in row) + 120
    W_ = int(max(layout[n][0] + size[n][0] for n in layout) + 200)
    W_ = max(W_, 2300)
    YT = int(y0)
    H_ = YT + 520
    im = Image.new("RGB", (W_, H_), "white")
    d = ImageDraw.Draw(im)
    for x in range(0, W_, int(10 * S)):
        d.line([(x, 0), (x, H_)], fill=(238, 238, 238))
    for y in range(0, H_, int(10 * S)):
        d.line([(0, y), (W_, y)], fill=(238, 238, 238))
    d.text((40, 20), "Santa's Enchantress skirt: the flat pattern, outer layer (grid 1 cm, pieces at 1:1 x 2 px/mm, seen from "
           "outside)", fill=(0, 0, 0), font=big)
    d.text((40, 56), "Body Type 1 (HUM_F), rest pose. Each seam's two edges share a colour and number; grey = waist seam "
           "(band to skirt); dashed = unsewn (hem, slit: joined to the facing). L/R = the rig's _L/_R side.",
           fill=(60, 60, 60), font=font)
    d.text((40, 78), "Every panel is cut twice: the outer (shown) and a full facing of the same cloth from the same piece, "
           "bagged at the hem and the slit edges.", fill=(60, 60, 60), font=font)
    for p in pat.pieces:
        ox, oy = layout[p.name]
        P = np.array(p.points)
        mn, mx = P.min(0), P.max(0)
        tf = lambda q, mn=mn, mx=mx, ox=ox, oy=oy: (ox + (q[0] - mn[0]) * S, oy + 40 + (mx[1] - q[1]) * S)   # noqa: E731
        d.polygon([tf(q) for q in p.points], fill=(250, 240, 226))
        for e in p.edges:
            pts = [tf(q) for q in p.edge_points(e)]
            key = (p.name, e)
            if key in col:
                c, num = col[key]
                d.line(pts, fill=c, width=4)
            else:
                c, num = (120, 120, 120), ""
                for a, b in zip(pts, pts[1:]):                     # dashed: unsewn
                    n = max(1, int(math.dist(a, b) / 8))
                    for q in range(0, n, 2):
                        d.line([(a[0] + (b[0] - a[0]) * q / n, a[1] + (b[1] - a[1]) * q / n),
                                (a[0] + (b[0] - a[0]) * (q + 1) / n, a[1] + (b[1] - a[1]) * (q + 1) / n)], fill=c, width=3)
            mid = pts[len(pts) // 2]
            L = p.edge_length(e)
            lab = (f"{num} " if num else "") + f"{e} {L:.0f}"
            if p.name == "waistband":
                lab = (f"{num} " if num else "") + f"{L:.0f}"
            cx = (P.mean(0)[0] - mn[0]) * S + ox
            dx = 6 if mid[0] >= cx else -6 - d.textlength(lab, font=small)
            d.text((mid[0] + dx, mid[1] - 8), lab, fill=c if num else (90, 90, 90), font=small)
        for q in p.corners():
            a = tf(p.points[q])
            d.ellipse([a[0] - 3, a[1] - 3, a[0] + 3, a[1] + 3], fill=(0, 0, 0))
        # grain
        g = np.array(p.grain, float)
        c = tf(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2 - (25 if p.name != "waistband" else 0)))
        if p.name.startswith("side"):
            c = tf((0, (mn[1] + mx[1]) / 2 - 60))
        a, b = (c[0] - g[0] * 70, c[1] + g[1] * 70), (c[0] + g[0] * 70, c[1] - g[1] * 70)
        d.line([a, b], fill=(40, 40, 40), width=2)
        for end, sgn in ((b, 1), (a, -1)):
            ux, uy = g[0] * sgn, -g[1] * sgn
            d.polygon([end, (end[0] - 10 * ux + 5 * uy, end[1] - 10 * uy - 5 * ux), (end[0] - 10 * ux - 5 * uy, end[1] - 10 * uy + 5 * ux)], fill=(40, 40, 40))
        d.text((b[0] + 6, b[1]), "grain", fill=(40, 40, 40), font=small)
        # hip line notch
        if p.name in info["hip_y"] or p.name == "side_R":
            yh = info["hip_y"].get(p.name, info["hip_y"]["side_L"])
            d.line([tf((mn[0], yh)), tf((mx[0], yh))], fill=(170, 170, 170), width=1)
            d.text((tf((mn[0], yh))[0] + 4, tf((mn[0], yh))[1] + 2), f"hip line z {info['Z_HIP']:.1f}", fill=(130, 130, 130), font=small)
        if p.name.startswith("side"):
            sx = 1 if p.name == "side_L" else -1                  # side_R is the mirror: its front is to the left
            for r in rings:
                cx_, cy_ = tf((sx * r["centre_mm"][0], r["centre_mm"][1]))
                for dia in (r["od_mm"], r["id_mm"]):
                    rr = dia / 2 * S
                    d.ellipse([cx_ - rr, cy_ - rr, cx_ + rr, cy_ + rr], outline=(110, 110, 130), width=2)
                d.text((cx_ + r["od_mm"] / 2 * S + 6, cy_ - 8), f"ring z {r['z_cm']}", fill=(90, 90, 110), font=small)
            for lp in loops:
                xa, xb = sorted((sx * lp["x_mm"][0], sx * lp["x_mm"][1]))
                a_ = tf((xa, lp["y_mm"][1]))
                b_ = tf((xb, lp["y_mm"][0]))
                d.rectangle([a_, b_], outline=(200, 90, 20), width=2)
        if p.name.startswith("back"):
            sgn = 1 if p.name == "back_L" else -1
            for key, lab in (("zip_pt", "zip end"), ("tip", "dart tip")):
                q = info[key]
                a_ = tf((sgn * q[0], q[1]))
                d.ellipse([a_[0] - 5, a_[1] - 5, a_[0] + 5, a_[1] + 5], outline=(0, 0, 0), width=2)
                d.text((a_[0] + (8 if sgn > 0 else -70), a_[1] - 20), lab, fill=(0, 0, 0), font=small)
        w, h = (mx - mn) / 10
        title = {"centre_front": "Centre front (1)", "side_L": "Side panel L",
                 "side_R": "Side panel R (mirror of L)", "back_L": "Back L (CB left)", "back_R": "Back R (mirror of L)",
                 "waistband": f"Waistband: contour band, outer face ({(WB_HI - WB_LO) * 10:.0f} mm)"}[p.name]
        d.text((ox, oy), f"{title}   {w:.1f} x {h:.1f} cm", fill=(0, 0, 0), font=bold)
    # tables
    y = YT
    d.text((40, y), "Seams (both edges, mm; difference)", fill=(0, 0, 0), font=bold)
    for k, r in enumerate(chk["seams"]):
        d.text((40, y + 26 + 19 * k), f"{r['seam']}: {r['a']} / {r['b']}  ({r['diff']:+.1f})", fill=(40, 40, 40), font=small)
    x2 = 1150
    wb, hm = chk["waistband"], chk["hem"]
    G = M["girths_mm (measured)"]
    lines = ["Body (measured, tape line, mm)",
             f"waist seam z {WB_LO}: {G['waist_seam']}   band top z {WB_HI}: {G['waistband_top']}   narrowest z "
             f"{M['heights_cm']['natural_waist (narrowest girth, 110-124)']['z']}: {G['natural_waist']}",
             f"widest hip z {info['Z_HIP']}: {G['hip_widest']}   fullest seat: {G['seat_fullest']}   hem z {HEM}: {G['hem']}",
             "",
             "Self-check",
             f"band lower edge {wb['lower_edge']} = waist seam girth + {wb['lower_ease']}; upper {wb['upper_edge']} = "
             f"girth + {wb['upper_ease']}",
             f"hem total {hm['total']} = widest hip + {hm['hem_over_hip']}",
             "side panel width: " + ", ".join(f"{k} {v}" for k, v in chk["side_panel_width"].items()),
             "centre front width: " + ", ".join(f"{k} {v}" for k, v in chk["centre_front_width"].items()),
             "",
             "Design numbers (mine unless marked)",
             f"ease off the tape line: 3 mm at the waist seam, 6 mm from 6 cm down [block-out]; sides 6 mm, no hang [pack]",
             f"flare: centre front +{FLARE_CF:.0f} each edge at the hem, from the hip line; back +{FLARE_CB:.0f} at each CB",
             f"   edge, from the zip's end (z {info['Z_ZIP']:.1f})",
             f"front seam at the hem {FRONT_SEAM_T} deg from CF [block-out]; side-back seam {SIDEBACK_T:.0f} deg (back view's silhouette)",
             f"darts {info['D']} x {DART_LEN:.0f} mm [pack], {DART_FROM_CB:.0f} from CB (the back view: about 90); no CB take-in",
             f"zip {ZIP_MM:.0f} from the band top [pack]; slit {(SLIT_TOP - HEM) * 10:.0f} mm, top z {SLIT_TOP} [pack v9]",
             "no rings; slit on her right front seam only (the left is sewn to the hem)",
             f"band: contour (an annular sector), {(WB_HI - WB_LO) * 10:.0f} mm under the belt [pack stations]"]
    for k, s in enumerate(lines):
        d.text((x2, y + 19 * k), s, fill=(0, 0, 0) if s and not s[0].islower() and k in (0, 4, 10) else (40, 40, 40),
               font=bold if k in (0, 4, 10) else small)
    for k, s in enumerate(chk["problems"]):
        d.text((40, H_ - 60 + 18 * k), "PROBLEM: " + s, fill=(200, 0, 0), font=small)
    d.line([(40, H_ - 90), (40 + 100 * S, H_ - 90)], fill=(0, 0, 0), width=3)
    d.text((40, H_ - 84), "100 mm", fill=(0, 0, 0), font=small)
    im.save(OUT / "pattern-sheet.png")
    print("OUT sheet", OUT / "pattern-sheet.png")


if __name__ == "__main__" and "bpy" not in sys.modules and sys.argv[1:2] == ["draft"]:
    draft()
