"""Kunoichi top, made to measure: the pieces in Marvelous Designer (after tools/kunoichi_md_pattern.py wrote them).

  python tools/kunoichi_md_made.py build      clear MD's pieces, build the seven from outlines.json and sew them
  python tools/kunoichi_md_made.py import     clear MD's pieces and import the seven (MD's tracer needs trued outlines)
  python tools/kunoichi_md_made.py lines      the traced lines of each piece, named by where they run on the form
  python tools/kunoichi_md_made.py sew        name the pieces and sew them (darts, band to panel, hem bands, nape)
  python tools/kunoichi_md_made.py place [dry=1] [tag=a] [pd=6] [steps=100,300,600]
                                              put it on: body + pieces imported where drafted, seams sewn as runs of
                                              traced lines, satin, her left side over her right, simulated, saved
  python tools/kunoichi_md_made.py measure [tag=a]   each piece at each saved frame: stretch against the pattern,
                                              gap to the skin, how far it moved from where it was drafted

MD (2025.2) must be open with the md-mcp listener on (port 7421); the pieces imported in this order:
0 panel_l, 1 panel_r, 2 band_r, 3 band_l, 4 hem_l, 5 hem_r, 6 back_l (`import` below).
"""
import json
import socket
import sys
import uuid
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "reference/game/kunoichi/md-made"
ORDER = ["panel_l", "panel_r", "band_r", "band_l", "hem_l", "hem_r", "back_l"]


def md(code, timeout=600):
    s = socket.create_connection(("127.0.0.1", 7421), timeout=timeout)
    s.sendall((json.dumps({"id": uuid.uuid4().hex, "method": "execute_python", "params": {"code": code}}) + "\n").encode())
    buf = b""
    while not buf.endswith(b"\n"):
        c = s.recv(1 << 20)
        if not c:
            break
        buf += c
    r = json.loads(buf)
    return r.get("result", r)


LINES = """
import pattern_api, json
out = []
for p in range(pattern_api.GetPatternCount()):
    d = json.loads(pattern_api.GetPatternInputInformation(p))["Pattern InputInformation"][0]
    pts = [(q["Point positionX"], q["Point positionY"]) for q in d["PointList"][1:]]
    lens = [q["Line length"] for q in d["LineList"][1:]]
    out.append(dict(pts=pts, lens=lens))
result = out
"""


IMPORT = """
import pattern_api, import_api, ApiTypes, json
while pattern_api.GetPatternCount() > 0:
    pattern_api.DeletePatternPiece(pattern_api.GetPatternCount() - 1)
for n in ORDER:
    o = ApiTypes.ImportExportOption()
    o.ImportObjectType = 2; o.scale = 1000.0; o.axisX = 0; o.axisY = 1; o.axisZ = 2; o.bTrace2DPatternsUVMap = True; o.bAdd = True
    import_api.ImportOBJ(D + "/" + n + ".obj", o)
out = []
for p in range(pattern_api.GetPatternCount()):
    d = json.loads(pattern_api.GetPatternInputInformation(p))["Pattern InputInformation"][0]
    out.append([round(q["Line length"], 1) for q in d["LineList"][1:]])
result = out
"""


def read_obj(name):
    V, T = [], []
    for line in open(D / f"{name}.obj"):
        if line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("vt "):
            T.append([float(t) for t in line.split()[1:3]])
    return np.array(V)[:, [0, 2, 1]], np.array(T) * 1000          # back to Blender axes (m); UV in mm


def lines_3d(info):
    """Each piece's lines as (index, length mm, 3D start, 3D end), matching MD's 2D points to the piece's UVs (MD keeps
    their orientation; the box moved to its origin). The Symmetry copy has no file: the mirror of its source."""
    out = {}
    for name, d in zip(ORDER, info):
        V, T = read_obj(name)
        pts = np.array(d["pts"])
        TT = T - T.mean(0)
        best = None
        for deg in np.arange(-20, 20.01, .25):           # MD may turn a long piece a little as it traces it
            c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg))
            P2 = (pts - pts.mean(0)) @ np.array([[c, -s_], [s_, c]]).T
            for _ in range(3):                           # the corners' centre is not the piece's: shift to the fit
                near = TT[[int(np.argmin(np.linalg.norm(TT - q, axis=1))) for q in P2]]
                P2 = P2 + (near - P2).mean(0)
            e = float(np.mean([np.min(np.linalg.norm(TT - q, axis=1)) for q in P2]))
            if best is None or e < best[0]:
                best = (e, P2, deg)
        e, P2, deg = best
        at = [V[np.argmin(np.linalg.norm(TT - q, axis=1))] for q in P2]
        n = len(P2)
        out[name] = [(i, d["lens"][i], at[i], at[(i + 1) % n]) for i in range(n)]
        print(f"{name}: {n} lines, 2D points matched within {e:.1f} mm (turned {deg:+.2f} deg)")
    return out


def show(L):
    for name, ls in L.items():
        for i, n, a, b in ls:
            print(f"  {name} line {i:2d} {n:6.0f} mm  from ({100*a[0]:6.1f} {100*a[1]:6.1f} {100*a[2]+.68:6.1f})"
                  f"  to ({100*b[0]:6.1f} {100*b[1]:6.1f} {100*b[2]+.68:6.1f})  [x y pack-z cm]")


def lines_of(L, name, test):
    return [l for l in L[name] if test(l)]


def zc(q):
    return 100 * q[2] + 0.68                          # pack cm


def partner(L, line, name, used=()):
    """The line of `name` whose ends lie nearest this line's ends (either way round), and whether it runs the same way."""
    _, n, a, b = line
    best = None
    for l in L[name]:
        if l[0] in used:
            continue
        _, m, c, d = l
        same = np.linalg.norm(a - c) + np.linalg.norm(b - d)
        opp = np.linalg.norm(a - d) + np.linalg.norm(b - c)
        e = min(same, opp)
        if best is None or e < best[0]:
            best = (e, l, same <= opp)
    return best


def seams(L):
    """Whole-line seams (MD 2025.2 sews whole lines only), each partner found by where its ends lie on the form."""
    S = []
    for side in ("l", "r"):
        pl, bd, hm = f"panel_{side}", f"band_{side}", f"hem_{side}"
        inner = max(L[pl], key=lambda l: l[1])
        S.append((f"{side}: band to the panel's inner edge", pl, inner, bd))
        dart = lines_of(L, pl, lambda l: abs(zc(l[2]) - zc(l[3])) < .4 and l[1] > 80 and zc(l[2]) > 134)
        assert len(dart) == 2, dart
        S.append((f"{side}: side dart", pl, dart[0], pl, dart[1]))
        hem = max(lines_of(L, pl, lambda l: zc(l[2]) < 131.5 and zc(l[3]) < 131.5), key=lambda l: l[1])
        S.append((f"{side}: panel hem to the hem band", pl, hem, hm))
        bend = min(lines_of(L, bd, lambda l: zc(l[2]) < 131.5 and zc(l[3]) < 131.5 and 20 < l[1] < 50), key=lambda l: -l[1])
        S.append((f"{side}: band end to the hem band", bd, bend, hm))
    for l in lines_of(L, "panel_l", lambda l: abs(l[2][0]) < .004 and abs(l[3][0]) < .004 and l[2][1] < -.05 and l[1] < 15):
        S.append(("strap ends at the nape", "panel_l", l, "panel_r"))
    out = []
    for s_ in S:
        if len(s_) == 5:
            what, a, la, b, lb = s_
            same = np.linalg.norm(la[2] - lb[2]) < np.linalg.norm(la[2] - lb[3])
            out.append((what, a, la, b, lb, bool(same), 0.0))
        else:
            what, a, la, b = s_
            e, lb, same = partner(L, la, b)
            out.append((what, a, la, b, lb, bool(same), float(e)))
    return out


SEW = """
import pattern_api
res = []
for a, la, b, lb, same in PAIRS:
    res.append(pattern_api.AddSeamlinePairGroup(a, la, b, lb, True, same))
for i, n in enumerate(NAMES):
    pattern_api.SetPatternPieceName(i, n)
result = dict(sewn=res, groups=pattern_api.GetSeamlinePairGroupCount())
"""


# --- built from the outlines (MD's UV tracer split edges at points of its own, and differently left and right) ---------
BUILD_ORDER = ["panel_l", "panel_r", "band_l", "band_r", "hem_l", "hem_r", "back_l"]
NAMES = {"panel_l": "Panel L", "panel_r": "Panel R", "band_l": "Band and collar L", "band_r": "Band and collar R",
         "hem_l": "Hem band L", "hem_r": "Hem band R", "back_l": "Back band"}
LAYOUT = {"panel_l": (30, 0), "panel_r": (-300, 0), "band_l": (60, 560), "band_r": (-560, 560),
          "hem_l": (30, -90), "hem_r": (-300, -90), "back_l": (-120, -170)}          # 2D board, mm [mine]


def seam_spec():
    """(piece A, corner, corner, piece B, corner, corner): A's first corner sews to B's first, the second to the second."""
    S = []
    for s_ in ("l", "r"):
        S += [(f"panel_{s_}", "hem_in", "notch", f"band_{s_}", "hem_seam", "nape_seam"),     # band to the inner edge
              (f"panel_{s_}", "dart_lo", "dart_tip", f"panel_{s_}", "dart_hi", "dart_tip"),  # the side dart
              (f"panel_{s_}", "hem_in", "hem_side", f"hem_{s_}", "notch", "side_top"),        # hem band to the hem
              (f"band_{s_}", "hem_seam", "hem_free", f"hem_{s_}", "notch", "in_top")]         # hem band to the band's end
    S.append(("panel_l", "strap_in", "strap_out", "panel_r", "strap_in", "strap_out"))      # the straps' ends (the knot)
    return S


def line_of(corners, c1, c2):
    n = len(corners)
    for i in range(n):
        if corners[i] == c1 and corners[(i + 1) % n] == c2:
            return i, True
        if corners[i] == c2 and corners[(i + 1) % n] == c1:
            return i, False
    raise KeyError((c1, c2, corners))


BUILD = """
import pattern_api, json
while pattern_api.GetPatternCount() > 0:
    pattern_api.DeletePatternPiece(pattern_api.GetPatternCount() - 1)
out = []
for name, label, pts, pos in PIECES:
    i = pattern_api.CreatePatternWithPoints([tuple(p) for p in pts])
    i = pattern_api.GetPatternCount() - 1
    pattern_api.SetPatternPieceName(i, label)
    pattern_api.SetPatternPiecePos(i, pos[0], pos[1])
    d = json.loads(pattern_api.GetPatternInputInformation(i))["Pattern InputInformation"][0]
    out.append([round(q["Line length"], 1) for q in d["LineList"][1:]])
sewn = [pattern_api.AddSeamlinePairGroup(a, la, b, lb, True, same) for a, la, b, lb, same in PAIRS]
result = dict(lines=out, sewn=sewn, groups=pattern_api.GetSeamlinePairGroupCount())
"""


def build():
    O = json.loads((D / "outlines.json").read_text())
    pieces = [(n, NAMES[n], [[round(x, 3), round(y, 3), t] for x, y, t in O[n]["points"]], LAYOUT[n]) for n in BUILD_ORDER]
    pairs = []
    for a, a1, a2, b, b1, b2 in seam_spec():
        la, fa = line_of(O[a]["corners"], a1, a2)
        lb, fb = line_of(O[b]["corners"], b1, b2)
        pairs.append((BUILD_ORDER.index(a), la, BUILD_ORDER.index(b), lb, fa == fb))
    r = md(f"PIECES = {pieces!r}; PAIRS = {pairs!r}" + chr(10) + BUILD)
    if r.get("error"):
        raise SystemExit(r["error"])
    res = r["result"]
    for n, lens in zip(BUILD_ORDER, res["lines"]):
        cn = O[n]["corners"]
        print(f"{n}: {len(lens)} lines for {len(cn)} corners: " + ", ".join(
            f"{cn[i]}>{cn[(i + 1) % len(cn)]} {l:.0f}" for i, l in enumerate(lens)))
    for (a, a1, a2, b, b1, b2), (ia, la, ib, lb, same), ok in zip(seam_spec(), pairs, res["sewn"]):
        print(f"sew {a} {a1}>{a2} ({res['lines'][ia][la]:.0f} mm) to {b} {b1}>{b2} ({res['lines'][ib][lb]:.0f} mm): {ok}")
    print("seam groups", res["groups"])


# --- put on: the pieces imported where they were drafted on the form, sewn by where their lines run ------------------
# MD 2025.2 can't set a piece's place in 3D, and the workbench body (above the hips) takes no arrangement points. The
# tracer's import places each piece as drafted and keeps its outline, but splits the edges at points of its own; each
# drafted seam is sewn here as the runs of traced lines along it, paired by where they lie (0..1 along the seam).
AVATAR = ROOT / "reference/game/kunoichi/md-top/avatar.obj"       # the body above the hips, the necks' field, a head
FABRIC = "C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/V2_Woven_Satin_1.zfab"

PLACE = """
import pattern_api, import_api, ApiTypes, utility_api, json
log = {}
o = ApiTypes.ImportZPRJOption(); o.bAppend = False                 # a clean scene: the drafted pieces, no body
log["reload"] = import_api.ImportZprj(D + "/kunoichi-top-made-to-measure.zprj", o)
while pattern_api.GetPatternCount() > 0:
    pattern_api.DeletePatternPiece(pattern_api.GetPatternCount() - 1)
o = ApiTypes.ImportExportOption()
o.ImportObjectType = 0; o.scale = 1000.0; o.axisX = 0; o.axisY = 1; o.axisZ = 2; o.bAddArrangementPoints = False; o.bAdd = True
log["avatar"] = import_api.ImportOBJ(AVATAR, o)
for n in ORDER:
    o = ApiTypes.ImportExportOption()
    o.ImportObjectType = 2; o.scale = 1000.0; o.axisX = 0; o.axisY = 1; o.axisZ = 2; o.bTrace2DPatternsUVMap = True; o.bAdd = True
    import_api.ImportOBJ(D + "/" + n + ".obj", o)
# the tracer split the right panel's inner edge 18.5 mm above the hem (the left one's splits sit at the corners): the right
# panel is MD's mirror copy of the left, which lands where the right panel was drafted (same 3D bounds, mirrored);
# and the left band's seam came out 494 mm (the right band's 501, as drafted): the left band is the right one's mirror
names_now = list(ORDER)
for gone, src in (("panel_r", "panel_l"), ("band_l", "band_r")):
    pattern_api.DeletePatternPiece(names_now.index(gone)); names_now.remove(gone)
for gone, src in (("panel_r", "panel_l"), ("band_l", "band_r")):
    pattern_api.SymmetryPatternPiece(names_now.index(src), False); names_now.append(gone)
out = []
for p in range(pattern_api.GetPatternCount()):
    pattern_api.SetPatternPieceName(p, NAMES[p])
    d = json.loads(pattern_api.GetPatternInputInformation(p))["Pattern InputInformation"][0]
    out.append(dict(pts=[(q["Point positionX"], q["Point positionY"]) for q in d["PointList"][1:]],
                    lens=[q["Line length"] for q in d["LineList"][1:]]))
log["pieces"] = out
result = log
"""


def edge_params(O, name):
    """The drafted outline as a closed polyline: points, cumulative length, and each corner's position along it."""
    pts = np.array([p[:2] for p in O[name]["points"]], float)
    ring = np.vstack([pts, pts[:1]])
    seg = np.linalg.norm(np.diff(ring, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    corner_at = [cum[i] for i, p in enumerate(O[name]["points"]) if p[2] == 0]
    return ring, cum, dict(zip(O[name]["corners"], corner_at))


def project(ring, cum, q):
    best = None
    for i in range(len(ring) - 1):
        a, b = ring[i], ring[i + 1]
        ab = b - a
        t = float(np.clip(np.dot(q - a, ab) / max(np.dot(ab, ab), 1e-12), 0, 1))
        d = np.linalg.norm(a + ab * t - q)
        if best is None or d < best[0]:
            best = (d, cum[i] + t * np.linalg.norm(ab))
    return best


def traced_on_outline(O, name, piece):
    """Each traced line as (index, length, s_start, s_end) along the drafted outline. The tracer keeps the draft's frame
    (mm) but makes a piece about 0.7% smaller, and a mirror copy sits elsewhere on the board: MD's points are fitted to
    the draft's corners by a scale and a shift on each axis (from the boxes), then projected."""
    ring, cum, _ = edge_params(O, name)
    C = np.array([p[:2] for p in O[name]["points"] if p[2] == 0], float)
    P = np.array(piece["pts"], float)
    scale = (C.max(0) - C.min(0)) / (P.max(0) - P.min(0))
    Q = (P - P.min(0)) * scale + C.min(0)
    pr = [project(ring, cum, q) for q in Q]
    n = len(Q)
    return [(i, piece["lens"][i], pr[i][1], pr[(i + 1) % n][1]) for i in range(n)], max(d for d, _ in pr), scale, cum[-1]


def seam_runs(lines, total, corners, c1, c2):
    """The traced lines lying along the drafted edge c1 -> c2, each as (index, length, t0, t1) with t from 0 at c1 to 1 at
    c2, in the line's own direction."""
    a, b = corners[c1], corners[c2]
    fwd = (b - a) % total                     # the edge's length going forward from c1
    if fwd > total / 2:                       # c1 -> c2 runs backward round the outline
        L, sign = (a - b) % total, -1
    else:
        L, sign = fwd, 1

    def t_of(s):
        d = ((s - a) * sign) % total
        if d > total - 5:                     # a point a hair before c1 (the fit's error), not most of the way round
            d -= total
        return d / L
    out = []
    for i, n, s0, s1 in lines:
        t0, t1 = t_of(s0), t_of(s1)
        if -1e-3 <= min(t0, t1) and max(t0, t1) <= 1 + 4 / L and abs(abs(t1 - t0) * L - n) < max(3.0, .05 * n):
            out.append((i, n, t0, t1))
    return out, L


def pair_runs(A, B):
    """One-to-one pairs of A's and B's lines by the share of the seam they cover together."""
    cand = []
    for a in A:
        for b in B:
            lo, hi = max(min(a[2], a[3]), min(b[2], b[3])), min(max(a[2], a[3]), max(b[2], b[3]))
            ov = hi - lo
            if ov > 0:
                cand.append((ov / max(abs(a[3] - a[2]), abs(b[3] - b[2])), a, b))
    used_a, used_b, pairs = set(), set(), []
    for share, a, b in sorted(cand, key=lambda c: -c[0]):
        if a[0] in used_a or b[0] in used_b or share < .5:
            continue
        used_a.add(a[0]); used_b.add(b[0])
        pairs.append((a, b, share))
    left = [a for a in A if a[0] not in used_a], [b for b in B if b[0] not in used_b]
    return pairs, left


SIM_MADE = """
import pattern_api, fabric_api, utility_api, export_api, ApiTypes, time
log = {}
log["sewn"] = [pattern_api.AddSeamlinePairGroup(a, la, b, lb, True, same) for a, la, b, lb, same in PAIRS]
names = [fabric_api.GetFabricName(i) for i in range(fabric_api.GetFabricCount(False))]
stem = FABRIC.split("/")[-1][:-5]
if stem in names:
    fi = names.index(stem)
else:
    fabric_api.AddFabric(FABRIC); fi = fabric_api.GetFabricCount(False) - 1
log["fabric"] = fabric_api.GetFabricName(fi)
for p in range(pattern_api.GetPatternCount()):
    fabric_api.AssignFabricToPattern(fi, p, 1)
    pattern_api.SetParticleDistanceOfPattern(p, PD)
    pattern_api.SetPatternLayer(p, LAYER[p])
utility_api.SetSimulationLayerBasedCollisionDetection(True)
for p in FROZEN:
    pattern_api.SetPatternFreeze(p, True)
utility_api.SetSimulationQuality(0, 0)
def export(name):
    e = ApiTypes.ImportExportOption()
    e.bExportGarment = True; e.bExportAvatar = False; e.bThin = True; e.bSingleObject = False
    e.scale = 1.0; e.axisX = 0; e.axisY = 1; e.axisZ = 2
    export_api.ExportOBJ(D + "/drape-" + TAG + "-" + name + ".obj", e)
export("start")
done = 0
for n in STEPS:
    t = time.time(); utility_api.Simulate(n - done); log["sim_" + str(n) + "_s"] = round(time.time() - t, 1)
    done = n
    export(str(n))
export_api.ExportZPrjW(D + "/kunoichi-top-made-on-body-" + TAG + ".zprj", False)
result = log
"""


MD_ORDER = [n for n in BUILD_ORDER if n not in ("panel_r", "band_l")] + ["panel_r", "band_l"]   # after the mirror copies


def place(opts):
    O = json.loads((D / "outlines.json").read_text())
    names = [NAMES[n] for n in MD_ORDER]
    if opts.get("reuse") == "1":                 # the pieces are already in MD: read them again
        pieces = md(LINES)["result"]
    else:
        r = md(f"D = {D.as_posix()!r}; ORDER = {BUILD_ORDER!r}; NAMES = {names!r}; AVATAR = {AVATAR.as_posix()!r}"
               + chr(10) + PLACE, 900)
        if r.get("error"):
            raise SystemExit(r["error"])
        pieces = r["result"]["pieces"]
    T = {}
    for n, pc in zip(MD_ORDER, pieces):
        lines, e, sc, total = traced_on_outline(O, n, pc)
        T[n] = (lines, total)
        print(f"{n}: {len(lines)} traced lines; MD's piece is {100 * (1 / sc[0] - 1):+.2f}% across, "
              f"{100 * (1 / sc[1] - 1):+.2f}% up against the draft; its points within {e:.1f} mm of the draft's outline")
    pairs, report, used = [], [], set()
    for a, a1, a2, b, b1, b2 in seam_spec():
        A, La = seam_runs(T[a][0], T[a][1], edge_params(O, a)[2], a1, a2)
        B, Lb = seam_runs(T[b][0], T[b][1], edge_params(O, b)[2], b1, b2)
        pp, (la, lb) = pair_runs(A, B)
        for x, y, _ in pp:                    # no line in two seams
            for key in ((a, x[0]), (b, y[0])):
                assert key not in used, f"line {key} in two seams"
                used.add(key)
        for x, y, share in pp:
            same = (x[3] > x[2]) == (y[3] > y[2])
            pairs.append((MD_ORDER.index(a), x[0], MD_ORDER.index(b), y[0], bool(same)))
        cover_a = sum(x[1] for x, _, _ in pp) / La
        cover_b = sum(y[1] for _, y, _ in pp) / Lb
        report.append(f"{a} {a1}>{a2} ({La:.0f} mm) to {b} {b1}>{b2} ({Lb:.0f} mm): {len(pp)} line pairs "
                      f"[{', '.join(f'{x[1]:.0f}/{y[1]:.0f}' for x, y, _ in pp)}], sewn {100 * cover_a:.0f}% / "
                      f"{100 * cover_b:.0f}%; left: {[round(x[1], 1) for x in la]} / {[round(y[1], 1) for y in lb]}")
    print("\n".join(report))
    if opts.get("dry") == "1":
        return
    layer = [1 if n.endswith("_l") and n != "back_l" else 0 for n in MD_ORDER]
    frozen = [MD_ORDER.index(n) for n in ("hem_l", "hem_r", "back_l")]
    head = (f"D = {D.as_posix()!r}; TAG = {opts.get('tag', 'a')!r}; FABRIC = {FABRIC!r}; PAIRS = {pairs!r}; "
            f"LAYER = {layer!r}; FROZEN = {frozen!r}; PD = {float(opts.get('pd', 6))}; "
            f"STEPS = [{opts.get('steps', '100,300,600')}]")
    r = md(head + chr(10) + SIM_MADE, 3000)
    print("MD", r.get("error") or r["result"])


def read_drape(path):
    """MD's thin OBJ export (mm, y up) as {object: (V xyz mm z-up, UV, faces as (vertex, uv) index lists)}."""
    V, T, objs, cur = [], [], {}, None
    for line in open(path):
        if line.startswith(("o ", "g ")):
            cur = line.split(None, 1)[1].strip()
            objs.setdefault(cur, [])
        elif line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("vt "):
            T.append([float(t) for t in line.split()[1:3]])
        elif line.startswith("f ") and cur:
            objs[cur].append([tuple(int(x) - 1 for x in t.split("/")[:2]) for t in line.split()[1:]])
    V = np.array(V)[:, [0, 2, 1]]                               # MD's y up, z front -> x, y front, z up (as the body)
    return V, np.array(T), objs


def body_points():
    V, F = [], []
    for line in open(AVATAR):
        if line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("f "):
            F.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
    V = np.array(V)[:, [0, 2, 1]] * 1000                        # the avatar file is y up, metres
    N = np.zeros_like(V)
    for f in F:
        a, b, c = V[f[0]], V[f[1]], V[f[2]]
        n = np.cross(c - a, b - a)                              # the avatar's faces are written reversed (write_obj)
        for i in f:
            N[i] += n
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return V, N


def clearance(P, B, BN):
    out = np.empty(len(P))
    for i in range(0, len(P), 2000):
        q = P[i:i + 2000]
        d2 = ((q[:, None, :] - B[None, :, :]) ** 2).sum(-1)
        j = d2.argmin(1)
        out[i:i + 2000] = ((q - B[j]) * BN[j]).sum(1)
    return out


def measure(opts):
    tag = opts.get("tag", "a")
    frames = ["start"] + opts.get("steps", "100,300,600").split(",")
    B, BN = body_points()
    D0 = read_drape(D / f"drape-{tag}-start.obj")
    sign = np.sign(np.median(clearance(D0[0][::25], B, BN)))   # the normals' sense, from the placed pieces (outside)
    BN = BN * (sign if sign else 1)
    rows = []
    for fr in frames:
        V, T, objs = read_drape(D / f"drape-{tag}-{fr}.obj")
        for name, F in objs.items():
            vi = sorted({v for f in F for v, _ in f})
            E = {}
            for f in F:
                for k in range(len(f)):
                    a, b = f[k], f[(k + 1) % len(f)]
                    E[tuple(sorted((a, b)))] = 1
            E = np.array(list(E))
            if fr == "start":                                   # the UV scale on each axis, from the piece as placed
                d3 = np.linalg.norm(V[E[:, 0, 0]] - V[E[:, 1, 0]], axis=1)
                du = T[E[:, 0, 1]] - T[E[:, 1, 1]]
                A = du ** 2
                sx2, sy2 = np.linalg.lstsq(A, d3 ** 2, rcond=None)[0]
                rows.append(("scale", name, np.sqrt(max(sx2, 1e-12)), np.sqrt(max(sy2, 1e-12))))
            sc = next(r for r in rows if r[0] == "scale" and r[1] == name)
            d3 = np.linalg.norm(V[E[:, 0, 0]] - V[E[:, 1, 0]], axis=1)
            d2 = np.linalg.norm((T[E[:, 0, 1]] - T[E[:, 1, 1]]) * [sc[2], sc[3]], axis=1)
            st = 100 * (d3 / np.maximum(d2, 1e-9) - 1)
            cl = clearance(V[vi], B, BN)
            mv = np.linalg.norm(V[vi] - D0[0][vi], axis=1)
            rows.append((fr, name, np.percentile(st, [5, 50, 95]), cl, mv, V[vi]))
    for fr in frames:
        print(f"--- frame {fr}")
        for r in rows:
            if r[0] != fr:
                continue
            _, name, st, cl, mv, P = r
            print(f"  {name:20s} stretch vs pattern p5/p50/p95 {st[0]:+5.1f} {st[1]:+5.1f} {st[2]:+5.1f}%  "
                  f"skin gap p5/p50/p95 {np.percentile(cl, 5):5.1f} {np.percentile(cl, 50):5.1f} {np.percentile(cl, 95):5.1f} mm "
                  f"(inside {100 * np.mean(cl < 0):4.1f}%)  moved p50/p95/max {np.percentile(mv, 50):5.1f} "
                  f"{np.percentile(mv, 95):5.1f} {mv.max():5.1f} mm  z {P[:, 2].min() / 10 + .68:5.1f}-{P[:, 2].max() / 10 + .68:5.1f} cm")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd == "import":
        print(md(f"D = {D.as_posix()!r}; ORDER = {ORDER!r}" + chr(10) + IMPORT))
    elif cmd == "lines":
        show(lines_3d(md(LINES)["result"]))
    elif cmd in ("sew", "plan"):
        L = lines_3d(md(LINES)["result"])
        pairs = []
        for what, a, la, b, lb, same, e in seams(L):
            print(f"{what}: {a} line {la[0]} ({la[1]:.0f} mm) to {b} line {lb[0]} ({lb[1]:.0f} mm, "
                  f"{100 * (la[1] / lb[1] - 1):+.1f}%), {'same' if same else 'opposite'} way; ends {1000 * e:.0f} mm apart")
            pairs.append((ORDER.index(a), la[0], ORDER.index(b), lb[0], same))
        if cmd == "sew":
            names = ["Panel L", "Panel R", "Band R", "Band L", "Hem band L", "Hem band R", "Back band"]
            print("MD", md(f"PAIRS = {pairs!r}; NAMES = {names!r}" + chr(10) + SEW))
    elif cmd == "measure":
        measure(dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a))
    elif cmd == "place":
        place(dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a))
    else:
        raise SystemExit(__doc__)
