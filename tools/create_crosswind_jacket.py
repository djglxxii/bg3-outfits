"""Crosswind jacket: the Marvelous Designer drape made a game piece, with its cuffs and hardware (2026-12-17).

The drape is tools/crosswind_md_jacket.py's drape e (full-grain leather, sleeves cut 50 mm shorter), its cuffs added by
tools/create_crosswind_jacket_cuffs.py as stiff bands (the user: "make the cuffs in Blender as stiff bands"). The user
approved the drape alone and worn ("yes, build the full jacket in Blender", 2026-12-17). The recipe is Hello Owlie's
(tools/create_hello_owlie_jacket_mdtest.py): one welded sheet, its MD seams kept as UV seams; laid over what is worn
under it; its thickness inward with a lining and rolled rims.

Pieces (the pieces file, projects/crosswind/reference/pack/pieces.json):
- jacket_shell, jacket_sleeves, jacket_collar, jacket_hem_band, jacket_lining: the sheet, THICK 2.5 mm (leather 1.7 +
  lining 0.8), lined everywhere but the sleeves (never seen past the cuffs). The collar pressed: a stiff turned collar has
  no crumple (MD left one at her left back).
- sleeve_cuffs: the Blender bands, two snap heads each (low domes 9 mm across, 2 mm high) on the tab.
- jacket_zip: the tapes and teeth painted along each front edge (their path in the report); the slider and pull
  modelled at the left hem (the wearer's left tape).
- chest_tabs: a leather carrier 25 x 45 mm on each upper front, from the yoke line at 150.5 cm down to 146, two metal
  bars (30 x 4 x 3 mm) across it and a snap head at its lower end, laid on the jacket's outside.
- hem_rings: a D-ring (22 mm across, 16 mm bar, 3 mm wire) on a folded keeper 12 x 25 mm at each side seam, sewn into
  the seam between shell and hem band, the ring hanging at the hem's edge.

Objects (collection CW_Jacket, material CW_SuitTop, tags in CW_Region): CW_Jacket (outside 100, lining 101, rim 102),
CW_JacketCuffs (band 110, tab 111, snaps 120), CW_JacketHardware (chest tabs 113, keepers 112, bars, rings, slider,
pull, snaps 120).

  blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/create_crosswind_jacket.py -- [--md-obj=<drape with cuffs.obj>] [--save]
"""
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402
import mp_objlib as ob  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
D = ROOT / "reference/game/crosswind/md-jacket"
MD_OBJ = Path(OPT.get("md-obj", str(D / "drape-e-600-cuffs.obj")))
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0068
REVIEW = ROOT / "projects/crosswind-clothes/review"
Z = lambda h_cm: h_cm * CM - H0
report = dict(md_obj=MD_OBJ.name)
PIECES = json.loads((ROOT / "projects/crosswind/reference/pack/pieces.json").read_text(encoding="utf-8"))
ST = PIECES["stations"]

THICK = 2.5 * MM                     # jacket_shell thickness: leather 1.7 + lining 0.8 (pieces file)
COLL, MAT, TAG = "CW_Jacket", "CW_SuitTop", "CW_Region"
UNDER_NAMES = ("CW_SuitTop", "CW_SuitCollar")

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)

if COLL not in bpy.data.collections:
    c_ = bpy.data.collections.new(COLL)
    bpy.context.scene.collection.children.link(c_)
coll = bpy.data.collections[COLL]
for o in list(coll.objects):
    bpy.data.objects.remove(o, do_unlink=True)
tris = {}


def make(name, part, **kw):
    o_, n_ = ml.make_object(name, part, COLL, MAT, tag_attr=TAG, **kw)
    for c in list(o_.users_collection):
        c.objects.unlink(o_)
    coll.objects.link(o_)
    tris[name] = n_
    return o_


# ---- the drape: one welded sheet, the cuffs apart ------------------------------------------------------------------
V, pieces_all = mdlib.read_obj(MD_OBJ)
N_MD = len(V)
# the user, 2026-12-17: "make the collar in Blender as a stiff band" (its left back buckled in every drape: pressing,
# smoothing its top edge and a recut each failed). MD's collar is dropped; the band is made below on the neck seam.
pieces = [p for p in pieces_all if not p[0].startswith("Cuff") and p[0] != "Collar"]
MD_COLLAR = next(p for p in pieces_all if p[0] == "Collar")
# the neckline trimmed to its oval (neck-oval.json, the prep's cut): MD's soft collar drew the back and sides 5-22 mm up
# inside it (drape g); the cloth inside the oval is cut away again, as a maker trims a neckline to its pattern line. The
# fronts, falling open off the bust, lie outside it and keep their draped edge.
NO = json.loads((D / "neck-oval.json").read_text())
_OB, _OAX, _OU1, _OU2 = (np.array(NO[k]) for k in ("base", "axis", "u1", "u2"))
def oval_f_(p):
    d_ = np.asarray(p) - _OB
    if d_ @ _OAX < NO["t_min"]:
        return 1.0
    return math.hypot((d_ @ _OU1) / NO["a"], (d_ @ _OU2 - NO["centre_v"]) / NO["b"]) - 1.0
def clip_pieces(V, pieces, fn, which=("Back", "Front L", "Front R", "Facing L", "Facing R", "Facing Back")):
    """Each face of the named pieces clipped to fn >= 0, the cut points shared along each edge. Returns (V, pieces,
    faces cut, the new points' indices)."""
    V = [np.array(v, float) for v in V]
    fv_ = [fn(v) for v in V] if callable(fn) else [float(x) for x in fn]   # or one value per point, given
    fv_ = [x if abs(x) > 1e-9 else 1e-9 for x in fv_]
    mid_, newp, ncut = {}, [], 0
    for name_, faces_ in pieces:
        if name_ not in which:
            newp.append((name_, faces_))
            continue
        out_f = []
        for f in faces_:
            o_ = []
            for k in range(len(f)):
                a_, b_ = f[k], f[(k + 1) % len(f)]
                if fv_[a_] >= 0:
                    o_.append(a_)
                if (fv_[a_] >= 0) != (fv_[b_] >= 0):
                    key = (min(a_, b_), max(a_, b_))
                    if key not in mid_:
                        t_ = fv_[a_] / (fv_[a_] - fv_[b_])
                        mid_[key] = len(V)
                        V.append(V[a_] + (V[b_] - V[a_]) * t_)
                        fv_.append(0.0)
                    o_.append(mid_[key])
            if len(o_) >= 3:
                out_f.append(o_)
            if len(o_) != len(f):
                ncut += 1
        newp.append((name_, out_f))
    return np.array(V), newp, ncut, set(mid_.values())


def oval_frame_(p):
    d_ = np.asarray(p) - _OB
    u_, v_ = d_ @ _OU1, d_ @ _OU2 - NO["centre_v"]
    return math.atan2(u_ / NO["a"], v_ / NO["b"]), math.hypot(u_ / NO["a"], v_ / NO["b"]), d_ @ _OAX


CUT_PTS = []
if OPT.get("trim-neck", "1") == "1":
    V, pieces, ncut, cut1 = clip_pieces(V, pieces, oval_f_)
    report["neck_trim"] = dict(faces_cut=ncut, new_points=len(cut1))
    # then the neckline's height round the oval as one smooth line (the third fresh-eyes review: the collar's foot
    # "waves up and down across the back"; the leather rose and fell along the neck edge): the trimmed edge's height
    # along the axis fitted by a few harmonics of the angle, set at its 10th percentile so it only cuts down, and the
    # cloth near the oval above that line cut away. The fronts' hanging edge below the hook is left as it falls.
    E = np.array([oval_frame_(V[i]) for i in cut1])
    keep = np.abs(np.sin(E[:, 0] / 2)) > math.sin(math.radians(25))   # off the throat, where the fronts fall forward
    if OPT.get("collar-own", "1") == "1":      # the throat in the fit: the opened fronts cross the oval ~5 cm lower than
        keep = np.ones(len(E), bool)           # the back, and the band must come down to them (drape n, plane: a ring
                                               # floating over a deep U)
    th_, t_ = E[keep, 0], E[keep, 2]
    # collar-own=1 (the user, 2026-12-17: "yes, build from drape n"): one tilted plane (NH 1), so the collar's foot is
    # the neck oval cut by one plane, set by its own numbers and not by the drape's wave (drapes g-j)
    NH = int(OPT.get("collar-nh", 2)) if OPT.get("collar-own", "1") == "1" else 3
    M_ = lambda th: np.stack([np.ones_like(th)] + [g(k * th) for k in range(1, NH + 1) for g in (np.cos, np.sin)], 1)
    coef = np.linalg.lstsq(M_(th_), t_, rcond=None)[0]
    res = t_ - M_(th_) @ coef
    coef[0] += np.percentile(res, 10)
    t_s = lambda th: float(M_(np.array([th])) @ coef)
    report["neck_height_wave_mm"] = dict(before=round(float(np.ptp(res)) / MM, 1), lowered_mm=round(-float(np.percentile(res, 10)) / MM, 1))
    def cap_f(p):
        th, rho, t = oval_frame_(p)
        if rho > float(OPT.get("cap-rho", 2.0)) or abs(math.sin(th / 2)) < math.sin(math.radians(25)) or t < NO["t_min"]:
            return 1.0
        return t_s(th) - t
    # only the strip hanging down from the neck edge: cloth above the line reached from the trimmed edge through cloth
    # above the line (out to 1.6 times the oval, the back of the shoulder rises above the line and the cut made a hole
    # there, joining the neck edge to it; drape n)
    cv_ = [cap_f(v) for v in V]
    adj_ = defaultdict(set)
    for nm_, fs_ in pieces:
        if nm_ in ("Back", "Front L", "Front R"):
            for f in fs_:
                for k in range(len(f)):
                    adj_[f[k]].add(f[(k + 1) % len(f)]); adj_[f[(k + 1) % len(f)]].add(f[k])
    seen_ = {i for i in cut1 if i < len(cv_) and cv_[i] < 0}
    stack_ = list(seen_)
    while stack_:
        i = stack_.pop()
        for j in adj_[i]:
            if j not in seen_ and cv_[j] < 0:
                seen_.add(j); stack_.append(j)
    cv_ = [x if (i in seen_ or x >= 0) else 1 * MM for i, x in enumerate(cv_)]
    report["neck_cap_strip_points"] = len(seen_)
    V, pieces, ncut2, cut2 = clip_pieces(V, pieces, cv_)
    report["neck_cap"] = dict(faces_cut=ncut2, new_points=len(cut2))
    CUT_PTS = [V[i] for i in (cut1 | cut2) if i < len(V)]
    NECK_PLANE = t_s
cuff_pieces = [p for p in pieces_all if p[0].startswith("Cuff")]
sheet, piece_of, names, flipped, seams = mdlib.garment(V, pieces, SKIN)
report["sheet"] = dict(verts=len(sheet.verts), faces=len(sheet.faces), pieces=names, turned=flipped, md_seam_edges=len(seams))


def neighbours():
    nb = defaultdict(set)
    vp = defaultdict(set)
    for f, p in zip(sheet.faces, piece_of):
        for k in range(len(f)):
            nb[f[k]].update((f[k - 1], f[(k + 1) % len(f)]))
            vp[f[k]].add(names[p])
    return nb, vp


# ---- junctions (Hello Owlie BT2: MD leaves a small point where three pieces meet) ------------------------------------
def relax_junctions(rings=2, rounds=10):
    nb, vp = neighbours()
    held = {v for e in mdlib.open_edges(sheet.faces) for v in e}
    zone = {v for v, ps in vp.items() if len(ps) >= 3 and v not in held}
    core = len(zone)
    for _ in range(rings):
        zone |= {w for v in zone for w in nb[v] if w not in held}
    P = np.array([tuple(v) for v in sheet.verts])
    P0 = P.copy()
    for _ in range(rounds):
        Q = P.copy()
        for i in zone:
            Q[i] = P[i] + 0.5 * (P[list(nb[i])].mean(0) - P[i])
        P = Q
    for i in zone:
        sheet.verts[i] = Vector(P[i])
    mv = np.linalg.norm(P[list(zone)] - P0[list(zone)], axis=1) / MM if zone else np.zeros(1)
    return dict(junction_vertices=core, zone=len(zone), moved_mm_max=round(float(mv.max()), 2))


report["junctions"] = relax_junctions()


# ---- over the bodysuit, then its thickness -------------------------------------------------------------------------
TV, TF = [], []
for nm in UNDER_NAMES:
    if nm in bpy.data.objects:
        v_, f_ = ml.world_mesh(bpy.data.objects[nm], True)
        TF += [tuple(i + len(TV) for i in f) for f in f_]
        TV += [tuple(v) for v in v_]
TOPT = BVHTree.FromPolygons([tuple(v) for v in TV], TF, all_triangles=True)
report["sheet_over_suit"] = mdlib.clear_layer(sheet, SKIN, TOPT)
# and off the bare skin (the arms): THICK + 0.5 mm, as the shell grows THICK inward (drape h: the left sleeve lay on the
# back of the elbow, its inside through the skin); each lift spread over 15 mm, as clear_layer spreads its own
_need = {}
from mathutils.kdtree import KDTree as _KD
_cv = sorted({i for _, f_ in cuff_pieces for f in f_ for i in f})
_ckd = _KD(len(_cv))
for k_, i in enumerate(_cv):
    _ckd.insert(Vector(tuple(V[i])), k_)
_ckd.balance()
_near_cuff = lambda v: _ckd.find(v)[2] < 12 * MM      # the sleeve's end, sewn to the band: the cuff sets its place
for i, v in enumerate(sheet.verts):
    if _near_cuff(v):
        continue
    q, n, _, d = SKIN.find_nearest(v)
    if q is None or d > 0.02:
        continue
    sd = (Vector(v) - q).dot(n)
    if sd < THICK + 0.5 * MM:
        _need[i] = (THICK + 0.5 * MM - sd, n)
if _need:
    _kd = _KD(len(_need))
    for k_, i in enumerate(_need):
        _kd.insert(sheet.verts[i], k_)
    _kd.balance()
    _keys = list(_need)
    for i, v in enumerate(sheet.verts):
        best = None
        if _near_cuff(v):
            continue
        for co_, k_, dd in _kd.find_range(v, 0.03):
            amt, n_ = _need[_keys[k_]]
            w = amt * math.exp(-(dd / (15 * MM)) ** 2)
            if best is None or w > best[0]:
                best = (w, n_)
        if best is not None and best[0] > 1e-5:
            sheet.verts[i] = Vector(v) + best[1] * best[0]
report["sheet_off_skin"] = dict(vertices=len(_need), max_mm=round(max((a_ for a_, _ in _need.values()), default=0) / MM, 2))


def lift_crossings(under, step=0.6 * MM, rounds=15):
    out = []
    for _ in range(rounds):
        st = BVHTree.FromPolygons(sheet.verts, [tuple(f) for f in sheet.faces])
        hit = {a for a, _ in st.overlap(under)}
        out.append(len(hit))
        if not hit:
            break
        Nn = mdlib.vertex_normals(sheet.verts, sheet.faces)
        vs = {v for fi in hit for v in sheet.faces[fi]}
        ring = {w for f in sheet.faces if vs & set(f) for w in f} - vs
        for v in vs:
            sheet.verts[v] = sheet.verts[v] + Nn[v] * step
        for v in ring:
            sheet.verts[v] = sheet.verts[v] + Nn[v] * (step / 2)
    return out


report["sheet_lifted_off_suit"] = lift_crossings(TOPT)
report["sheet_untangle"] = mdlib.untangle(sheet)
UNDER = BVHTree.FromPolygons([tuple(v) for v in BV] + [tuple(v) for v in TV],
                             [tuple(f) for f in BF] + [tuple(i + len(BV) for i in f) for f in TF])
lined = {i for i, n in enumerate(names) if not n.startswith("Sleeve")}
shell, info = mdlib.shell(sheet, piece_of, THICK, body=UNDER, lined=lined)
d_mm = info["depth"] / MM
report["shell"] = dict(crossings_by_round=info["crossings"], flat_vertices=info["flat"], sheet_crossings=info["sheet_crossings"],
                       depth_mm=dict(p5=round(float(np.percentile(d_mm, 5)), 1), median=round(float(np.median(d_mm)), 1)),
                       unlined=[n for i, n in enumerate(names) if i not in lined])


def thin_lining(under, rounds=12):
    sheet_of = {li: si for si, li in info["lining_of"].items()} if isinstance(info["lining_of"], dict) else \
        {li: si for si, li in enumerate(info["lining_of"]) if li is not None and li >= 0}
    out = []
    for _ in range(rounds):
        st = BVHTree.FromPolygons(shell.verts, [tuple(f) for f in shell.faces])
        hit = {a for a, _ in st.overlap(under)}
        out.append(len(hit))
        if not hit:
            break
        for v in {v for fi in hit for v in shell.faces[fi]}:
            if v in sheet_of:
                o_ = shell.verts[sheet_of[v]]
                shell.verts[v] = shell.verts[v] + (o_ - shell.verts[v]) * 0.4
    return out


report["lining_thinned_off_suit"] = thin_lining(TOPT)
NV = len(sheet.verts)
jk = make("CW_Jacket", shell, sharp_tags=((100, 102), (101, 102)))
mdlib.mark_seams(jk, seams, offset=NV)
mdlib.write_int_attribute(jk, "CW_MDPiece", info["piece_of"])
jk["md_pieces"] = json.dumps(names)
jk["md_source"] = MD_OBJ.name
SV = sheet.verts
SHEET = BVHTree.FromPolygons(SV, [tuple(f) for f in sheet.faces])
JK_TREE = BVHTree.FromPolygons(shell.verts, [tuple(f) for f in shell.faces])
SN = info["normals"]

# ---- the cuffs: the Blender bands, and their snap heads --------------------------------------------------------------
cuffs = ml.Part()
for name, faces in cuff_pieces:
    used = sorted({i for f in faces for i in f})
    idx = {v: j for j, v in enumerate(used)}
    cuffs.add([Vector(V[i]) for i in used], [tuple(idx[i] for i in f) for f in faces],
              [111 if "Tab" in name else 110] * len(faces))
CUFF_TREE = BVHTree.FromPolygons(cuffs.verts, cuffs.faces)
cuff_rep = json.loads((REVIEW / "stage3-jacket-cuffs.json").read_text(encoding="utf-8"))
SNAP_PROFILE = [(0.85, 1.2), (0.55, 1.9), (0.0, 2.0)]        # a snap head: 9 mm across, 2 mm high (pieces file)
snap_n = 0
for side, sgn in (("l", 1), ("r", -1)):
    for s in cuff_rep["cuffs"][side]["snaps"]:
        c = Vector(s)
        q, n, _, _ = CUFF_TREE.find_nearest(c)
        vs, fs, hb, ax = ml.dome([CUFF_TREE], q, n, 4.5 * MM, 20, SNAP_PROFILE, handed=sgn)
        cuffs.add(vs, fs, [120] * len(fs))
        snap_n += 1
ob.weld(cuffs)
make("CW_JacketCuffs", cuffs, sharp_angle=50)
report["cuffs"] = dict(from_=cuff_rep["cuffs"], snaps=snap_n)

# ---- the collar: a stiff stand band on the neck seam ------------------------------------------------------------------
# A turned leather stand collar, interfaced: its own few numbers, set on the jacket's neck seam (MD's line, where the
# draped collar was sewn): COLLAR_BACK high at the centre back tapering to COLLAR_FRONT at the front corners (pieces
# file, jacket_collar), the corners rounded CORNER_R, leaning out from upright by one angle (the least, in 5 degree
# steps, that keeps its inside COLLAR_CLEAR off the suit's collar: "stands 10 to 15 mm clear of suit_collar"), two layers
# COLLAR_T thick with a rolled top edge, its foot FOOT below the seam over the jacket's outside.
from mathutils.kdtree import KDTree
COLLAR_BACK, COLLAR_FRONT, CORNER_R = 60 * MM, 40 * MM, 8 * MM
FOOT_LIFT = float(OPT.get("foot-lift", 2.0)) * MM   # the band's foot this far off the jacket (1.2 left the left side neck through it, drape h) [mine]
COLLAR_T, FOOT, COLLAR_CLEAR = 3.0 * MM, 0.0, 10 * MM     # FOOT: 4 mm below the seam it crossed the jacket 1,122 times (the shoulders slope away under an upright band)
cv = sorted({i for f in MD_COLLAR[1] for i in f})
kd = KDTree(len(cv))
for k, i in enumerate(cv):
    kd.insert(V[i], k)
kd.balance()
oe_ = mdlib.open_edges(sheet.faces)
_ckd2 = KDTree(max(len(CUT_PTS), 1))
for k_, q_ in enumerate(CUT_PTS):
    _ckd2.insert(Vector(tuple(q_)), k_)
_ckd2.balance()
_near = lambda i: kd.find(SV[i])[2] < 0.5 * MM or (CUT_PTS and _ckd2.find(SV[i])[2] < 3 * MM)
neck_e = [(a_, b_) for a_, b_ in oe_ if _near(a_) and _near(b_)]
nxt = defaultdict(list)
for a_, b_ in neck_e:
    nxt[a_].append(b_)
    nxt[b_].append(a_)
pts = [Vector(SV[i]) for i in nxt]     # the draped seam, measured only (drape g sewed the back 83%: two runs)
# The band on the neckline's own oval (the user, 2026-12-17: "fix both as you proposed"): the prep cut the neckline as an
# oval cylinder coaxial with the suit's neck (neck-oval.json); the band's foot is that oval where it meets the jacket's
# outside, its top a smaller oval on the same axis, COLLAR_TOP_G off the suit collar's top (the least, in 1 mm steps,
# that keeps the band's inside COLLAR_CLEAR off the suit's collar): a curved stand that leans in, as a tailor cuts one
# with its top edge shorter than its neck edge. The draped seam is only measured against the oval.
NO = json.loads((D / "neck-oval.json").read_text())
OB, OAX, OU1, OU2 = (Vector(NO[k]) for k in ("base", "axis", "u1", "u2"))
OA, OBR, OCV = NO["a"], NO["b"], NO["centre_v"]
def frame_of(p):
    d_ = p - OB
    return d_.dot(OU1), d_.dot(OU2) - OCV, d_.dot(OAX)
def theta_of(p):
    u_, v_, _ = frame_of(p)
    return math.atan2(u_ / OA, v_ / OBR)          # 0 at the front, + her left (x > 0)
dev = [(math.hypot(frame_of(p)[0] / OA, frame_of(p)[1] / OBR) - 1) * min(OA, OBR) for p in pts]
if OPT.get("diag"):
    for p_, d_ in sorted(zip(pts, dev), key=lambda q: theta_of(q[0]) % math.tau):
        print("NECKDEV th %5.0f dev %6.1f z %6.1f x %6.1f y %6.1f" % (math.degrees(theta_of(p_) % math.tau), d_ / MM, (p_.z + H0) / CM, p_.x / CM, p_.y / CM))
report["neck_seam_off_oval_mm"] = dict(min=round(min(dev) / MM, 1), p50=round(float(np.median(dev)) / MM, 1), max=round(max(dev) / MM, 1))
_ths = [theta_of(p) % math.tau for p in pts]
th0, th1 = min(_ths), max(_ths)                    # her left front corner, her right (the front opening round 0)
# the band's foot on the trimmed neckline as it hangs: the oval at the back and sides, the fronts' draped edge where
# they fall open (they are sewn to it); one chain from her left front corner round the back to her right
ends = [v for v in nxt if len(nxt[v]) == 1]
if not ends:
    # the hook and eye closes the neckline at the throat: one loop, its two ends at the centre front
    start = min(nxt, key=lambda v: abs((theta_of(Vector(SV[v])) + math.pi) % math.tau - math.pi))
    first = max(nxt[start], key=lambda w: SV[w].x)             # round her left first
    chain, prev = [start, first], start
    while True:
        nx_ = [w for w in nxt[chain[-1]] if w != prev]
        if not nx_ or nx_[0] == start:
            break
        prev = chain[-1]
        chain.append(nx_[0])
    chain.append(start)
    report["neck_closed_at_throat"] = True
else:
    report["neck_seam_ends"] = [[round(SV[v].x / CM, 1), round(SV[v].y / CM, 1), round((SV[v].z + H0) / CM, 1),
                                 round(math.degrees(theta_of(Vector(SV[v])))), len(nxt[v])] for v in ends]
    print("OUT neck_seam_ends:", report["neck_seam_ends"], len(neck_e), flush=True)
    assert len(ends) == 2, ("neck seam ends", len(ends), len(neck_e))
    start = max(ends, key=lambda v: SV[v].x)
    chain, prev = [start], None
    while True:
        nx_ = [w for w in nxt[chain[-1]] if w != prev]
        if not nx_:
            break
        prev = chain[-1]
        chain.append(nx_[0])
at_, Ltot = ml.polyline([Vector(SV[i]) for i in chain])
NC = max(60, int(Ltot / (4 * MM)))
seam = [Vector(at_(Ltot * k / NC)[0]) for k in range(NC + 1)]
for _ in range(6):
    seam = [seam[0]] + [(seam[k - 1] + 2 * seam[k] + seam[k + 1]) / 4 for k in range(1, NC)] + [seam[-1]]
seam_n = []
for k, p in enumerate(seam):
    q, n_, _, _ = SHEET.find_nearest(p)
    seam[k] = p + n_ * FOOT_LIFT
if OPT.get("collar-own", "1") == "1" and "NECK_PLANE" in globals():
    # the foot on its own numbers: each point moved to the neck oval at the plane's height for its angle (the trimmed
    # edge lies on both), then out to the jacket's outside + FOOT_LIFT where the cloth stands outside the oval
    # its radius one smooth function of the angle too (3 harmonics), set at the cloth's outer envelope + FOOT_LIFT so
    # it clears the leather everywhere (pushed out point by point, the foot waved and the leaning band folded over
    # itself 193 times)
    base_, rads_, need_, ths_ = [], [], [], []
    for k, p in enumerate(seam):
        th_k = theta_of(p)
        q = OB + OU1 * (OA * math.sin(th_k)) + OU2 * (OCV + OBR * math.cos(th_k)) + OAX * NECK_PLANE(th_k)
        rad_ = (q - OB) - OAX * (q - OB).dot(OAX)
        rad_.normalize()
        need = 0.0
        for dh in (-4 * MM, 0.0, 4 * MM, 8 * MM):          # the cloth just below and above the foot
            hit = SHEET.find_nearest(q + OAX * dh)
            if hit[0] is not None and hit[3] < 25 * MM:
                need = max(need, (hit[0] - q).dot(rad_))
        base_.append(q); rads_.append(rad_); need_.append(need + FOOT_LIFT); ths_.append(th_k)
    ths_, need_ = np.unwrap(np.array(ths_)), np.array(need_)
    MR_ = lambda th: np.stack([np.ones_like(th)] + [g(k * th) for k in range(1, 4) for g in (np.cos, np.sin)], 1)
    cr_ = np.linalg.lstsq(MR_(ths_), need_, rcond=None)[0]
    cr_[0] += max(0.0, float(np.max(need_ - MR_(ths_) @ cr_)))
    off_ = MR_(ths_) @ cr_
    own = [base_[k] + rads_[k] * float(off_[k]) for k in range(len(base_))]
    report["collar_foot_offset_mm"] = dict(min=round(float(off_.min()) / MM, 1), max=round(float(off_.max()) / MM, 1))
    _dz = [(own[k] - OB).dot(OAX) for k in range(len(own))]
    report["collar_foot_own"] = dict(height_range_mm=round((max(_dz) - min(_dz)) / MM, 1),
                                     moved_from_draped_p50_mm=round(float(np.median([(own[k] - seam[k]).length for k in range(len(own))])) / MM, 1))
    seam = own
at_, Ltot = ml.polyline(seam)
s_ = np.array([0.0] + list(np.cumsum([(seam[k + 1] - seam[k]).length for k in range(NC)])))
uu = s_ / Ltot
TH = np.array([theta_of(p) % math.tau for p in seam])
h = COLLAR_FRONT + (COLLAR_BACK - COLLAR_FRONT) * (1 - (2 * uu - 1) ** 2)
for k in range(NC + 1):                                    # the top corners rounded
    e_ = min(s_[k], Ltot - s_[k])
    if e_ < CORNER_R:
        h[k] -= CORNER_R - math.sqrt(max(CORNER_R ** 2 - (CORNER_R - e_) ** 2, 0.0))
sv_, sf_ = ml.world_mesh(bpy.data.objects["CW_SuitCollar"], True)
SUITC = BVHTree.FromPolygons([tuple(v) for v in sv_], sf_, all_triangles=True)
TOP_GAP = float(OPT.get("top-gap", 12)) * MM          # the band's top edge this far off the suit's collar [mine]


def top_at(k):
    """The band's top over column k: up the axis by about h, drawn in toward the axis (the band leans in) until TOP_GAP
    off the suit's collar, never out past the foot."""
    foot = seam[k]
    u_, v_, t_ = frame_of(foot)
    best = None
    for sc in np.linspace(1.0, 0.45, 56):
        r_in = math.hypot(u_, v_) * (1 - sc)
        hh = math.sqrt(max(h[k] ** 2 - r_in ** 2, (0.5 * h[k]) ** 2))
        q = OB + OU1 * (u_ * sc) + OU2 * (OCV + v_ * sc) + OAX * (t_ + hh)
        hit = SUITC.find_nearest(q)
        g_ = hit[3] if hit[0] is not None else 1.0
        if g_ < TOP_GAP:
            break
        best = q
    return best if best is not None else OB + OU1 * u_ + OU2 * (OCV + v_) + OAX * (t_ + h[k])


tops = [top_at(k) for k in range(NC + 1)]
# the top edge as one smooth line: its radius and height round the oval each a smooth function of the angle
_tf = np.array([frame_of(t_) for t_ in tops])
_ang = np.unwrap(np.arctan2(_tf[:, 0] / OA, _tf[:, 1] / OBR))
_rad = np.hypot(_tf[:, 0] / OA, _tf[:, 1] / OBR)
_rs = np.polyval(np.polyfit(uu, _rad, 6), uu)
_hs = np.polyval(np.polyfit(uu, _tf[:, 2], 4), uu)
report["collar_top_wave_mm"] = dict(radius=round(float(np.ptp((_rad - _rs) * min(OA, OBR))) / MM, 1),
                                    height=round(float(np.ptp(_tf[:, 2] - _hs)) / MM, 1))
tops = [OB + OU1 * (OA * _rs[k] * math.sin(_ang[k])) + OU2 * (OCV + OBR * _rs[k] * math.cos(_ang[k])) + OAX * _hs[k]
        for k in range(NC + 1)]
gaps_ = []
for k in range(0, NC + 1, 2):
    for f_ in (0.0, 0.25, 0.5, 0.75, 1.0):
        hit = SUITC.find_nearest(seam[k].lerp(tops[k], f_))
        gaps_.append(hit[3])
chosen, clear_rep = TOP_GAP / MM, dict(min_mm=round(min(gaps_) / MM, 1), p50_mm=round(float(np.median(gaps_)) / MM, 1))
fr = []
for k in range(NC + 1):
    T = (seam[min(k + 1, NC)] - seam[max(k - 1, 0)]).normalized()
    d = (tops[k] - seam[k]).normalized()
    o = T.cross(d).normalized()
    if o.dot(seam[k] - (OB + OAX * frame_of(seam[k])[2])) < 0:
        o = -o
    fr.append((seam[k], d, o, T))
# the band: per column a closed section (inside foot -> inside top -> rolled top -> outside top -> outside foot), the
# sections swept along the seam, both ends closed
NJ, NR = 8, 4
# the top edge as its own smooth line (the fresh-eyes review: "wavy, dipping at the centre between two humps": the
# neck seam's small waves carried up into it): its heights a quartic in u, fitted to the band's, the line in plan kept
sec = []
for k, (foot, d, o, T) in enumerate(fr):
    d = (tops[k] - foot).normalized()
    H = (tops[k] - foot).length
    ring = [foot + d * (H * j / NJ) for j in range(NJ + 1)]
    top = foot + d * H
    for r in range(1, NR):
        a = math.pi * r / NR
        ring.append(top + o * (COLLAR_T / 2 * (1 - math.cos(a))) + d * (COLLAR_T / 2 * math.sin(a)))
    ring += [foot + d * (H * j / NJ) + o * COLLAR_T for j in range(NJ, -1, -1)]
    sec.append(ring)
m = len(sec[0])
cp = ml.Part()
vs = [v for ring in sec for v in ring]
fs, tg = [], []
nin = NJ + 1
for k in range(NC):
    for j in range(m):
        j2 = (j + 1) % m
        fs.append((k * m + j, k * m + j2, (k + 1) * m + j2, (k + 1) * m + j))
        tg.append(106 if j < NJ else (107 if j < NJ + NR or j == m - 1 else 105))
for k_end in (0, NC):                                     # the ends: a fan from the section's middle
    c_ = sum(sec[k_end], Vector()) / m
    ci = len(vs)
    vs.append(c_)
    for j in range(m):
        fs.append((k_end * m + j, k_end * m + (j + 1) % m, ci) if k_end == 0 else (k_end * m + (j + 1) % m, k_end * m + j, ci))
        tg.append(107)
cp.add(vs, fs, tg)
cp = ml.outward(cp)
make("CW_JacketCollar", cp, sharp_tags=((105, 107), (106, 107)))
_tl = sum(((tops[k + 1] - tops[k]).length for k in range(NC)))
report["collar"] = dict(foot_mm=round(Ltot / MM, 1), top_mm=round(_tl / MM, 1), back_mm=COLLAR_BACK / MM, front_mm=COLLAR_FRONT / MM,
                        top_gap_mm=chosen, clearance_to_suit_collar=clear_rep,
                        top_cm=dict(centre_back=round((tops[NC // 2].z + H0) / CM, 1), left_corner=round((tops[0].z + H0) / CM, 1)),
                        stations_cm=ST["jacket_collar_top"])

# ---- hardware ---------------------------------------------------------------------------------------------------------
hw = ml.Part()
TREES = [JK_TREE]


def surface_path(p0, p1, n=24, lift=0.8 * MM, ray=None):
    """Stations from p0 to p1 laid on the jacket's outside, `lift` out: each point the nearest on the outer sheet, or with
    `ray` the sheet where a ray along it from 0.3 m before the point first meets it (the nearest point to a point in
    front of the bust lies on the bust's lower slope: the chest tabs came out 3 cm low)."""
    out = []
    for k in range(n + 1):
        p = p0.lerp(p1, k / n)
        if ray is not None:
            q, nrm, _, _ = SHEET.ray_cast(p - ray * 0.3, ray, 0.6)
            if nrm.dot(ray) > 0:
                nrm = -nrm
        else:
            q, nrm, _, _ = SHEET.find_nearest(p)
        out.append((q + nrm * lift, nrm))
    return out


def box_on(path, side, w, t, tag):
    """A strap of section w x t along a surface path, its underside on the path (lifted t/2)."""
    vs, fs = ml.box_strap([(c + nrm * (t / 2), nrm) for c, nrm in path], side, w, t)
    hw.add(vs, fs, [tag] * len(fs))


# zip: the front edges (painted), the slider and pull at the left hem
edges = mdlib.open_edges(sheet.faces)
fo = {}
for fi, f in enumerate(sheet.faces):
    for k in range(len(f)):
        fo[(f[k], f[(k + 1) % len(f)])] = piece_of[fi]
open_v = defaultdict(set)
for a_, b_ in edges:
    for v in (a_, b_):
        open_v[v].add(names[fo[(a_, b_)]])
zips = []
for sgn, front in ((1, "Front L"), (-1, "Front R")):
    cand = [v for v, nms in open_v.items()
            if any(nm in (front, front.replace("Front", "Facing")) or (nm == "Hem Band" and sgn * SV[v].x > 0) for nm in nms) and abs(SV[v].x) < 0.10]
    zs = [SV[v].z for v in cand]
    ids = []
    for zb in np.arange(min(zs), max(zs) + 1e-9, 4 * MM):
        inbin = [v for v in cand if zb <= SV[v].z < zb + 4 * MM]
        if inbin:
            ids.append(min(inbin, key=lambda v: sgn * SV[v].x))
    zips.append(ids)
zip_path = {}
for ids, side in zip(zips, ("L", "R")):
    pts = [Vector(SV[i]) for i in ids]
    for _ in range(20):
        pts = [pts[0]] + [(pts[k - 1] + 2 * pts[k] + pts[k + 1]) / 4 for k in range(1, len(pts) - 1)] + [pts[-1]]
    zip_path[side] = [[round(c_, 5) for c_ in p] for p in pts]
report["zip_path"] = zip_path
report["zip_edges"] = [dict(vertices=len(z), from_cm=round((SV[z[0]].z + H0) / CM, 1), to_cm=round((SV[z[-1]].z + H0) / CM, 1)) for z in zips]

# the slider at the left tape's foot, on its bottom stop: 12 x 20 x 5 mm along the front edge, its outer side on the
# edge (the fresh-eyes review: it stood about 4 cm in from the edge, where no chain runs); its pull 9 x 22 x 1.5 mm hung
# from the slider's foot, below the hem
zl = [Vector(p) for p in zip_path["L"]]
SLIDER_UP = float(OPT.get("slider-up", 30)) * MM      # parked up the tape where its edge runs straight [mine]
_at0, _L0 = ml.polyline(zl)
foot = Vector(_at0(min(SLIDER_UP, _L0 * 0.5))[0])
zl = [foot] + [q for q in zl if (q - zl[0]).length > SLIDER_UP + 1 * MM and q.z > foot.z]
down = Vector((0, 0, -1))
# the edge's own direction over the slider's 25 mm (the third fresh-eyes review: set from the first 4 points, it lay
# 45 degrees off a front edge that curves at its foot), and "across" toward the leather (the side the sheet is on)
_cum, _k = 0.0, 1
while _k < len(zl) - 1 and _cum + (zl[_k] - zl[_k - 1]).length < 0.025:
    _cum += (zl[_k] - zl[_k - 1]).length
    _k += 1
_at, _L = ml.polyline(zl)
Tz = (Vector(_at(min(0.060, _L))[0]) - Vector(_at(0.020)[0])).normalized()   # the straight edge above the corner's curl
_, n0, _, _ = SHEET.find_nearest(foot + Tz * 0.012)
across = Tz.cross(n0).normalized()
_m = foot + Tz * 0.012
if SHEET.find_nearest(_m + across * 0.008)[3] > SHEET.find_nearest(_m - across * 0.008)[3]:
    across = -across
sp = surface_path(foot + Tz * 0.024 + across * 0.006, foot + Tz * 0.003 + across * 0.006, n=8, lift=0.8 * MM)
q, nrm = sp[-1]
side_ = across
vs, fs = ml.box_strap([(c_ + n_ * 2.5 * MM, n_) for c_, n_ in sp], side_, 12 * MM, 5 * MM)
hw.add(vs, fs, [120] * len(fs))
pull_top = q + nrm * 3.0 * MM
vs, fs = ml.box_strap([(pull_top + down * 0.0005, nrm), (pull_top + down * 0.0205, nrm)], side_, 9 * MM, 1.5 * MM)
hw.add(vs, fs, [120] * len(fs))
report["zip_slider"] = dict(edge_angle_deg=round(math.degrees(Tz.angle(Vector((0, 0, 1)))), 1), at_cm=[round(q.x / CM, 1), round((q.z + H0) / CM, 1)], slider_mm=[12, 20, 5], pull_mm=[9, 22, 1.5])

# chest tabs: one strap 25 x 45 mm from the yoke line (150.5) down to 146, its lower end rounded and snapped, two metal
# bars across it; TAB_IN out from each front edge [mine], and kept TAB_CLEAR off the edge all along (the fresh-eyes
# review: "three separate stacked plates"; the right tab's end ran over the front edge)
TAB_IN, TAB_CLEAR, TAB_W, TAB_T = float(OPT.get("tab-in", 0.050)), 6 * MM, 25 * MM, 3 * MM
BAR_L, BAR_W, BAR_H = 21 * MM, 3.5 * MM, 2.5 * MM      # within the strap's width (at 30 mm they overhung it) [mine]
z_top, z_bot = Z(ST["chest_tabs"][1]), Z(ST["chest_tabs"][0])
tabs_rep = {}


def on_strap(c, nrm, dirs, reach):
    """How far out along nrm the strap's top face (0.8 mm lift + TAB_T over the leather) stands under the points
    c + dirs * reach: the base for a bar or a snap head laid on it."""
    hs = []
    for d_ in dirs:
        for f_ in (-1.0, -0.5, 0.0, 0.5, 1.0):
            q_, n_q, _, _ = SHEET.find_nearest(c + d_ * (reach * f_))
            hs.append((q_ + n_q * (0.8 * MM + TAB_T) - c).dot(nrm))
    return max(hs)


def rounded_strap(path, side, w, t, round_len):
    """A strap of section w x t along [(centre, normal)], its last round_len narrowing as a half disc; ends capped."""
    L = [0.0]
    for (a_, _), (b_, _) in zip(path, path[1:]):
        L.append(L[-1] + (b_ - a_).length)
    tot = L[-1]
    Vv, Ff = [], []
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for (c, nrm), l in zip(path, L):
        r_ = tot - l
        ww = w if r_ >= round_len else max(w * math.sqrt(max(1 - ((round_len - r_) / round_len) ** 2, 0.0)), 8 * MM)
        for sw, sn in corners:          # each edge laid on the leather too: it bends across the chest with it
            q_, n_q, _, _ = SHEET.find_nearest(c + side * (sw * ww / 2))
            Vv.append(q_ + n_q * (0.8 * MM + (t if sn > 0 else 0.0)))
    m_ = len(path)
    for s_ in range(m_ - 1):
        mid = (path[s_][0] + path[s_ + 1][0]) / 2
        for k in range(4):
            q_ = [4 * s_ + k, 4 * s_ + (k + 1) % 4, 4 * (s_ + 1) + (k + 1) % 4, 4 * (s_ + 1) + k]
            cen_ = sum((Vv[i] for i in q_), Vector()) / 4
            if ml.newell(Vv, q_).dot(cen_ - mid) < 0:
                q_.reverse()
            Ff.append(tuple(q_))
    for s_, o_ in ((0, 1), (m_ - 1, m_ - 2)):
        q_ = [4 * s_ + k for k in range(4)]
        if ml.newell(Vv, q_).dot(path[s_][0] - path[o_][0]) < 0:
            q_.reverse()
        Ff.append(tuple(q_))
    return Vv, Ff


for side, sgn in (("L", 1), ("R", -1)):
    zp = [Vector(p) for p in zip_path[side]]
    edge = min(zp, key=lambda p: abs(p.z - (z_top + z_bot) / 2))
    tin = TAB_IN
    while True:                                               # out from the edge 5 mm at a time until it clears
        x = edge.x + sgn * tin
        p0 = Vector((x, edge.y + 0.05, z_top))
        p1 = Vector((x, edge.y + 0.05, z_bot))
        path = surface_path(p0, p1, n=20, ray=Vector((0, -1, 0)))
        clear = min(min((c - Vector(zq)).length for zq in zp) for c, _ in path) - TAB_W / 2
        if clear >= TAB_CLEAR or tin > 0.09:
            break
        tin += 0.005
    along = (path[-1][0] - path[0][0]).normalized()
    sd_ = along.cross(path[10][1]).normalized()
    vs, fs = rounded_strap([(c + n_ * (TAB_T / 2), n_) for c, n_ in path], sd_, TAB_W, TAB_T, TAB_W / 2)
    hw.add(vs, fs, [113] * len(fs))
    for fr_ in (0.22, 0.45):                                  # the two bars across it, on its top face
        c, nrm = path[round(fr_ * 20)]
        sd = along.cross(nrm).normalized()
        c = c - nrm * 0.8 * MM                                # the leather under the path's station
        top = c + nrm * (on_strap(c, nrm, [sd, along], BAR_L / 2) + BAR_H / 2 + 0.1 * MM)
        vs, fs = ml.box_strap([(top - sd * BAR_L / 2, nrm), (top + sd * BAR_L / 2, nrm)], along, BAR_W, BAR_H)
        hw.add(vs, fs, [120] * len(fs))
    c, nrm = path[15]
    sd = along.cross(nrm).normalized()
    c = c - nrm * 0.8 * MM
    base = c + nrm * (on_strap(c, nrm, [sd, along], 4.5 * MM) + 0.1 * MM)
    sides = 20
    e1 = sd
    e2 = nrm.cross(e1)
    vs = [base + (e1 * math.cos(math.tau * k / sides) + e2 * math.sin(math.tau * k / sides)) * 4.5 * MM for k in range(sides)]
    for frac, hh in ((0.85, 1.2), (0.55, 1.9)):
        vs += [base + (e1 * math.cos(math.tau * k / sides) + e2 * math.sin(math.tau * k / sides)) * 4.5 * MM * frac + nrm * hh * MM for k in range(sides)]
    vs.append(base + nrm * 2.0 * MM)
    fs = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(2) for k in range(sides)]
    fs += [(2 * sides + k, 2 * sides + (k + 1) % sides, 3 * sides) for k in range(sides)]
    fs += [tuple(range(sides))[::-1]]
    if ml.newell(vs, list(fs[-2])).dot(nrm) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    hw.add(vs, fs, [120] * len(fs))
    tabs_rep[side] = dict(x_cm=round(x / CM, 1), in_from_edge_mm=round(tin / MM), front_edge_x_cm=round(edge.x / CM, 1), clear_of_edge_mm=round(clear / MM, 1),
                          top_cm=ST["chest_tabs"][1], bottom_cm=ST["chest_tabs"][0])
    assert clear >= TAB_CLEAR, (side, clear)
report["chest_tabs"] = tabs_rep

# hem rings: at each side seam (the back's lower corner), a keeper down the hem band and a D-ring below its edge
nb, vp = neighbours()
P = np.array([tuple(v) for v in SV])
rings_rep = {}
for side, sgn in (("L", 1), ("R", -1)):
    back = [i for i, ps in vp.items() if "Back" in ps and any(p.startswith("Front") for p in ps) and sgn * P[i][0] > 0]
    corner = min(back, key=lambda i: P[i][2])                 # the side seam's foot: back, front and band meet
    band_bottom = [i for i in open_v if "Hem Band" in open_v[i]]
    foot = min(band_bottom, key=lambda i: np.linalg.norm(P[i][:2] - P[corner][:2]) + 0.5 * abs(P[i][2] - P[corner][2] + 0.045))
    top = Vector(P[corner])
    bot = Vector(P[foot])
    path = surface_path(top + Vector((0, 0, -0.004)), bot + Vector((0, 0, 0.002)), n=16, lift=1.5 * MM)
    nrm = path[-1][1]
    along = (bot - top).normalized()
    sd = along.cross(nrm).normalized()
    # the keeper: a 12 mm strip of 1.2 mm leather, down the band from the seam, folded round the ring's straight bar
    # below the band's edge and back up under itself to the seam (the fresh-eyes review: it ended above the ring)
    KT, r_w_ = 1.2 * MM, 1.5 * MM
    R_ = r_w_ + 0.6 * MM + KT / 2                            # the fold's radius round the bar's centre
    c_last, n_last = path[-1]
    bar_c = c_last + down * 0.008 + n_last * (KT / 2 + R_)
    L_ = len(path)
    outer = [(c + n_ * (KT / 2 + (KT + 0.1 * MM) + (2 * R_ - KT - 0.1 * MM) * (k / (L_ - 1)) ** 2), n_) for k, (c, n_) in enumerate(path)]
    outer.append((bar_c + n_last * R_ + (outer[-1][0] - bar_c - n_last * R_).project(down) * 0.0, n_last))
    wrap = []
    for k in range(1, 8):
        a = math.pi * k / 8
        rad_ = n_last * math.cos(a) + down * math.sin(a)
        wrap.append((bar_c + rad_ * R_, rad_))
    inner = [(bar_c - n_last * R_, -n_last)] + [(c + n_ * (KT / 2), -n_) for c, n_ in reversed(path[L_ // 2:])]
    vs, fs = ml.box_strap(outer + wrap + inner, sd, 12 * MM, KT)
    hw.add(vs, fs, [112] * len(fs))
    # the D-ring: its straight bar (16 mm inside) across the keeper's end, its round below, flat against the hip
    r_w = 1.5 * MM
    half = 8 * MM + r_w
    bar_mid = bar_c
    hdir = sd
    vdir = (down - nrm * down.dot(nrm)).normalized()
    pts = []
    for k in range(6):
        pts.append(bar_mid + hdir * (-half + 2 * half * k / 6))
    depth = 22 * MM - 2 * r_w - 3 * MM
    for k in range(18):
        a = math.pi * k / 18
        pts.append(bar_mid + hdir * (half * math.cos(a)) + vdir * (depth * math.sin(a)))
    m = 8
    grid = []
    for k, p in enumerate(pts):
        tng = (pts[(k + 1) % len(pts)] - pts[k - 1]).normalized()
        u = nrm - tng * nrm.dot(tng)
        u.normalize()
        w = tng.cross(u)
        grid.append([tuple(p + (u * math.cos(math.tau * j / m) + w * math.sin(math.tau * j / m)) * r_w) for j in range(m)])
    ring = ml.outward(ml.ring_part(grid, 120))
    hw.extend(ring)
    ring_bottom = min(p.z for p in pts) - r_w
    rings_rep[side] = dict(seam_foot_cm=[round(top.x / CM, 1), round((top.z + H0) / CM, 1)],
                           band_edge_cm=round((bot.z + H0) / CM, 1), ring_bottom_cm=round((ring_bottom + H0) / CM, 1),
                           station_cm=ST["hem_rings_bottom"])
report["hem_rings"] = rings_rep
ob.weld(hw)
make("CW_JacketHardware", hw, sharp_angle=50)

# ---- checks -------------------------------------------------------------------------------------------------------
gapmm = ml.skin_offsets(SV, SKIN)
report["off_skin_mm"] = dict(p1=round(float(np.percentile(gapmm, 1)), 1), p5=round(float(np.percentile(gapmm, 5)), 1),
                             median=round(float(np.median(gapmm)), 1), max=round(float(gapmm.max()), 1))
report["sheet_x_body_triangle_pairs"] = mdlib.sheet_body_hits(sheet, SKIN)[1]
item = ["CW_Jacket", "CW_JacketCollar", "CW_JacketCuffs", "CW_JacketHardware"]
others = [nm for nm in UNDER_NAMES + ("HUM_F_NKD_Body_A_Mesh",) if nm in bpy.data.objects]
meshes = {nm: ml.world_mesh(bpy.data.objects[nm], True) for nm in item + others}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v and k in item}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items() if a in item or b in item}
report["tris"] = tris
report["seconds"] = round(time.time() - T0, 1)
(REVIEW / "stage3-jacket.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {json.dumps(v, default=str)[:600]}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
if OPT.get("diag") == "1":
    def where(a, b):
        A_ = bpy.data.objects[a]; B_ = bpy.data.objects[b]
        va, fa = ml.world_mesh(A_, True); vb, fb = ml.world_mesh(B_, True)
        ta = BVHTree.FromPolygons([tuple(v) for v in va], fa, all_triangles=True)
        tb = BVHTree.FromPolygons([tuple(v) for v in vb], fb, all_triangles=True)
        hits = ta.overlap(tb)
        me = A_.data
        tags = [p_ for p_ in me.attributes[TAG].data] if TAG in me.attributes else None
        if not hits:
            print("DIAG", a, b, 0); return
        cs = np.array([np.mean([va[i] for i in fa[x]], 0) for x, _ in hits])
        cb = np.array([np.mean([vb[i] for i in fb[y]], 0) for _, y in hits])
        print("DIAG", a, b, len(hits), "a z cm", np.round(np.percentile((cs[:, 2] + H0) / CM, [0, 50, 100]), 1),
              "x cm", np.round(np.percentile(cs[:, 0] / CM, [0, 50, 100]), 1), "b z", np.round(np.percentile((cb[:, 2] + H0) / CM, [0, 50, 100]), 1))
    where("CW_Jacket", "CW_JacketCuffs")
    where("CW_Jacket", "CW_JacketHardware")
    where("CW_Jacket", "CW_JacketCollar")
    where("CW_Jacket", "HUM_F_NKD_Body_A_Mesh")
