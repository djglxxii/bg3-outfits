"""A drafted garment in Marvelous Designer: build, sew, put on, measure (stage 2b, 2026-12-04, the Kunoichi top). Plain
Python + numpy, run outside MD: it talks to MD's md-mcp listener over its socket, so it needs neither Blender nor MD's
Python. `mdlib` (Blender) brings the finished drape into the workbench.

    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import mdsew

The method is references/marvelous-designer.md §8; the MD 2025.2 quirks behind each step are in docs/drape-tools.md.
`tools/kunoichi_md_made.py` is the worked example: it keeps only the top's own pieces, names, seams and settings.

- `md`: run Python inside MD through the md-mcp listener (port 7421) and return its reply.
- Build from points (`build_plan` + `BUILD`): each piece from its outline (patternlib.md_outline: type 0 at the
  corners, type 2 every 4 mm between), so MD makes exactly one line per edge, numbered from the first point; each seam
  named by its corners (`line_of`) and sewn whole (MD 2025.2 sews whole lines only).
- Put on (`PLACE`, then `sew_by_position`, then `SIMULATE`): MD 2025.2 has no call that sets a piece's 3D place and an
  avatar cut above the hips gets no arrangement points, so each piece is imported where it was drafted (OBJ on the
  form with the flat pattern as its UVs, traced). The tracer keeps the draft's 2D frame but makes a piece about 0.7%
  smaller and splits edges at points of its own; each drafted seam is sewn as the runs of traced lines along it, paired
  by where they lie (0..1 along the seam). A piece the tracer split badly is replaced by MD's mirror of its partner.
- Measure (`measure_drape`, `measure_lines`): each piece at each saved frame: stretch against its pattern, gap to the
  skin, how far it moved from where it was placed, its height span, and how deep it goes inside the body's convex hull
  at its height (`hull_depth`: loose cloth lies on the tape line, not in the hollows).

Units: MD's 2D board and its OBJ exports are mm; its OBJs are +Y up, +Z front. The workbench is metres, +Z up, +Y front.
"""
import json
import os
import socket
import tempfile
import uuid
from pathlib import Path

import numpy as np

PORT = 7421


def md(code, timeout=600, port=PORT, watch=True):
    """Run `code` in Marvelous Designer through the md-mcp listener; what the code leaves in `result` comes back as
    reply["result"], an exception as reply["error"]. A timeout does not cancel the run in MD.

    While it runs, `md_dialog_watch` closes any pop-up MD opens (the UV tracer's "Could not recognize UV borderline" and
    the like hold the bridge until someone clicks OK; the user, 2026-12-07: "I might be away and fear you'll be stuck").
    What it closed comes back as reply["dialogs"], each with a picture in MD_DIALOG_LOG (default: <temp>/md-dialogs)."""
    w = None
    if watch:
        try:
            import md_dialog_watch
            w = md_dialog_watch.Watch(os.environ.get("MD_DIALOG_LOG") or Path(tempfile.gettempdir()) / "md-dialogs")
        except Exception:                   # not on Windows: run without it
            w = None
    if w:
        w.__enter__()
    try:
        s = socket.create_connection(("127.0.0.1", port), timeout=timeout)
        s.sendall((json.dumps({"id": uuid.uuid4().hex, "method": "execute_python", "params": {"code": code}}) + "\n").encode())
        buf = b""
        while not buf.endswith(b"\n"):
            c = s.recv(1 << 20)
            if not c:
                break
            buf += c
    finally:
        if w:
            w.__exit__(None, None, None)
    r = json.loads(buf)
    r = r.get("result", r)
    if w and w.closed and isinstance(r, dict):
        r["dialogs"] = w.closed
    return r


def md_vars(**names):
    """Python assignments to put before one of the code blocks below: md(md_vars(A=1, B="x") + BLOCK)."""
    return "; ".join(f"{k} = {v!r}" for k, v in names.items()) + "\n"


# ------------------------------------------------------------------------------------------------- MD-side code

READ_LINES = """
import pattern_api, json
out = []
for p in range(pattern_api.GetPatternCount()):
    d = json.loads(pattern_api.GetPatternInputInformation(p))["Pattern InputInformation"][0]
    pts = [(q["Point positionX"], q["Point positionY"]) for q in d["PointList"][1:]]
    lens = [q["Line length"] for q in d["LineList"][1:]]
    out.append(dict(pts=pts, lens=lens))
result = out
"""
"""Each piece's points (line starts, mm on the 2D board) and line lengths, in MD's piece order."""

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
"""Clear MD's pieces, create each of PIECES [(name, label, points, board position)] and sew PAIRS (`build_plan`)."""

PLACE = """
import pattern_api, import_api, ApiTypes, utility_api, json
log = {}
if CLEAN:
    o = ApiTypes.ImportZPRJOption(); o.bAppend = False             # a clean scene: no body, no pieces left over
    log["reload"] = import_api.ImportZprj(CLEAN, o)
while pattern_api.GetPatternCount() > 0:
    pattern_api.DeletePatternPiece(pattern_api.GetPatternCount() - 1)
o = ApiTypes.ImportExportOption()
o.ImportObjectType = 0; o.scale = 1000.0; o.axisX = 0; o.axisY = 1; o.axisZ = 2; o.bAddArrangementPoints = False; o.bAdd = True
log["avatar"] = import_api.ImportOBJ(AVATAR, o)
for path in OBJS:
    o = ApiTypes.ImportExportOption()
    o.ImportObjectType = 2; o.scale = 1000.0; o.axisX = 0; o.axisY = 1; o.axisZ = 2; o.bTrace2DPatternsUVMap = True; o.bAdd = True
    import_api.ImportOBJ(path, o)
names_now = list(ORDER)
for gone, src in MIRRORS:
    pattern_api.DeletePatternPiece(names_now.index(gone)); names_now.remove(gone)
for gone, src in MIRRORS:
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
"""Put the pieces on: CLEAN (a .zprj to reload first, or ""), AVATAR (OBJ, metres, +Z up), OBJS (each piece on the form
with its flat pattern as UVs, in ORDER), MIRRORS [(piece to drop, piece whose mirror replaces it)], NAMES (labels in
MD's order afterwards: ORDER without the dropped pieces, then the mirrors; `placed_order`). The tracer's pieces come
back as READ_LINES gives them."""

SIMULATE = """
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
try:
    SHRINK
except NameError:
    SHRINK = []
for p, w in enumerate(SHRINK):
    if abs(w - 100) > .05:
        pattern_api.SetWidthShrinkagePercentage(p, w); pattern_api.SetHeightShrinkagePercentage(p, w)
log["shrink"] = SHRINK
try:
    COLL
except NameError:
    COLL = []
for p, c in enumerate(COLL):                     # additional collision thickness, mm: lapped layers come out stacked
    if c:
        pattern_api.SetAddlThicknessCollision(p, c)
log["collision_mm"] = COLL
utility_api.SetSimulationQuality(0, 0)
def export(name):
    e = ApiTypes.ImportExportOption()
    e.bExportGarment = True; e.bExportAvatar = False; e.bThin = True; e.bSingleObject = False
    e.scale = 1.0; e.axisX = 0; e.axisY = 1; e.axisZ = 2
    export_api.ExportOBJ(DRAPE + name + ".obj", e)
export("start")
done = 0
for n in STEPS:
    t = time.time(); utility_api.Simulate(n - done); log["sim_" + str(n) + "_s"] = round(time.time() - t, 1)
    done = n
    export(str(n))
export_api.ExportZPrjW(ZPRJ, False)
result = log
"""
"""Sew PAIRS, give every piece FABRIC (a .zfab path), particle distance PD (mm) and its LAYER, freeze FROZEN, set
SHRINK (optional, % per piece: `shrinkage`) and COLL (optional, additional collision thickness in mm per piece), then
simulate on the CPU solver to each frame count in STEPS, writing the thin drape as DRAPE + "start" / + str(n) + ".obj",
and save ZPRJ."""


# ------------------------------------------------------------------------------------------------- build from points


def line_of(corners, c1, c2):
    """MD's line index for the edge between two named corners of a piece built from its outline (one line per edge,
    numbered from the first point), and whether it runs c1 -> c2."""
    n = len(corners)
    for i in range(n):
        if corners[i] == c1 and corners[(i + 1) % n] == c2:
            return i, True
        if corners[i] == c2 and corners[(i + 1) % n] == c1:
            return i, False
    raise KeyError((c1, c2, corners))


def build_plan(outlines, order, labels, layout, seams):
    """PIECES and PAIRS for BUILD. outlines: {piece: patternlib.md_outline}; order: the pieces in build order; labels:
    {piece: MD name}; layout: {piece: (x, y) on the 2D board, mm}; seams: [(piece A, corner, corner, piece B, corner,
    corner)], A's first corner sewn to B's first and the second to the second."""
    pieces = [(n, labels[n], [[round(x, 3), round(y, 3), t] for x, y, t in outlines[n]["points"]], layout[n])
              for n in order]
    pairs = []
    for a, a1, a2, b, b1, b2 in seams:
        la, fa = line_of(outlines[a]["corners"], a1, a2)
        lb, fb = line_of(outlines[b]["corners"], b1, b2)
        pairs.append((order.index(a), la, order.index(b), lb, fa == fb))
    return pieces, pairs


# ------------------------------------------------------------------------------------------------- sew by position


def placed_order(order, mirrors):
    """MD's piece order after PLACE: the imported pieces less the dropped ones, then the mirror copies."""
    gone = [g for g, _ in mirrors]
    return [n for n in order if n not in gone] + gone


def edge_params(outline):
    """A drafted outline (patternlib.md_outline) as a closed polyline: points, cumulative length, and each corner's
    position along it."""
    pts = np.array([p[:2] for p in outline["points"]], float)
    ring = np.vstack([pts, pts[:1]])
    seg = np.linalg.norm(np.diff(ring, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    corner_at = [cum[i] for i, p in enumerate(outline["points"]) if p[2] == 0]
    return ring, cum, dict(zip(outline["corners"], corner_at))


def project(ring, cum, q):
    """(distance, position along the outline) of the nearest point to q on a closed polyline."""
    best = None
    for i in range(len(ring) - 1):
        a, b = ring[i], ring[i + 1]
        ab = b - a
        t = float(np.clip(np.dot(q - a, ab) / max(np.dot(ab, ab), 1e-12), 0, 1))
        d = np.linalg.norm(a + ab * t - q)
        if best is None or d < best[0]:
            best = (d, cum[i] + t * np.linalg.norm(ab))
    return best


def traced_on_outline(outline, piece):
    """Each traced line of a placed piece (READ_LINES) as (index, length, s_start, s_end) along its drafted outline.
    MD's points are fitted to the draft's corners by a scale and a shift on each axis (from the boxes: the tracer keeps
    the frame but shrinks the piece, and a mirror copy sits elsewhere on the board), then projected. Returns (lines,
    the worst point's distance from the outline in mm, the scale on each axis, the outline's length)."""
    ring, cum, _ = edge_params(outline)
    C = np.array([p[:2] for p in outline["points"] if p[2] == 0], float)
    P = np.array(piece["pts"], float)
    scale = (C.max(0) - C.min(0)) / (P.max(0) - P.min(0))
    Q = (P - P.min(0)) * scale + C.min(0)
    pr = [project(ring, cum, q) for q in Q]
    n = len(Q)
    return [(i, piece["lens"][i], pr[i][1], pr[(i + 1) % n][1]) for i in range(n)], max(d for d, _ in pr), scale, cum[-1]


def uv_winding(obj_path):
    """+1 or -1: which way round a piece OBJ's faces run in its UVs (the median over its faces). MD's tracer lists the
    piece's lines the same way round as this: the Hello Owlie jacket's fronts (+1) read forwards against their drafted
    outlines and its sleeves (-1) backwards (2026-12-07). `sew_by_position(..., prefer=...)` takes it per piece for
    the pieces that read the same either way (a cuff, a band, a back that is its own mirror)."""
    VT, F = [], []
    for line in open(obj_path, encoding="utf-8", errors="replace"):
        if line.startswith("vt "):
            VT.append([float(t) for t in line.split()[1:3]])
        elif line.startswith("f "):
            F.append([int(t.split("/")[1]) - 1 for t in line.split()[1:]])
    VT = np.array(VT)
    s = [np.sign((VT[f[1]][0] - VT[f[0]][0]) * (VT[f[2]][1] - VT[f[0]][1]) -
                 (VT[f[2]][0] - VT[f[0]][0]) * (VT[f[1]][1] - VT[f[0]][1])) for f in F]
    return int(np.sign(np.median(s)) or 1)


def traced_by_arc(outline, piece, tol=4.0, prefer=0):
    """`traced_on_outline` without the 2D fit: each MD line placed along the drafted outline by distance alone. MD's
    piece is the draft scaled evenly (the tracer keeps the shape, `shrinkage`), so its points' distances round the
    outline, scaled to the draft's length, line up with the draft's corners whatever way MD turned or mirrored the piece
    on its board. The direction and starting place are the ones that put the most MD points on draft corners (within
    `tol` mm). For pieces the box fit misplaces (the Hello Owlie jacket's fronts, 16 mm off, 2026-12-07)."""
    ring, cum, cpos = edge_params(outline)
    T = cum[-1]
    lens = np.array(piece["lens"], float)
    k = T / lens.sum()
    u = np.concatenate([[0], np.cumsum(lens * k)])[:-1]
    C = np.array(sorted(cpos.values()))

    def circ(d):
        return np.abs((d + T / 2) % T - T / 2)
    best = None
    for sgn in (1, -1):
        p = sgn * u
        for o in {float((c - q) % T) for c in C for q in p}:
            r = circ((p + o)[:, None] - C[None, :]).min(axis=0)      # each draft corner's nearest MD point
            score = (int((r < tol).sum()), int(sgn == prefer), -float(np.sort(r)[:len(C)].sum()))
            if best is None or score > best[0]:
                best = (score, sgn, o, r)
    _, sgn, o, r = best
    piece["_arc_sign"] = sgn
    s = (sgn * u + o) % T
    n = len(s)
    lines = [(i, piece["lens"][i], float(s[i]), float(s[(i + 1) % n])) for i in range(n)]
    return lines, float(r.max()), np.array([k, k]), T


def seam_runs(lines, total, corners, c1, c2, slack=4.0):
    """The traced lines lying along the drafted edge c1 -> c2, each as (index, length, t0, t1) with t from 0 at c1 to 1
    at c2, in the line's own direction; and the edge's length."""
    a, b = corners[c1], corners[c2]
    fwd = (b - a) % total                     # the edge's length going forward from c1
    # which way round: by the corners' numbers when they are neighbours (an edge longer than half the outline, the
    # Crosswind back facing's seam to the back, 2026-12-17, went the short way round the other three edges), else the
    # shorter way
    n_c = len(corners)
    i1 = int(c1[1:]) if c1[1:].isdigit() else None
    i2 = int(c2[1:]) if c2[1:].isdigit() else None
    if i1 is not None and i2 is not None and n_c > 2 and (i1 + 1) % n_c == i2:
        backward = False
    elif i1 is not None and i2 is not None and n_c > 2 and (i2 + 1) % n_c == i1:
        backward = True
    else:
        backward = fwd > total / 2
    if backward:                              # c1 -> c2 runs backward round the outline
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
        if -slack / L + 4 / L - 1e-3 <= min(t0, t1) and max(t0, t1) <= 1 + slack / L and abs(abs(t1 - t0) * L - n) < max(3.0, .05 * n):
            out.append((i, n, t0, t1))
    return out, L


def pair_runs(A, B):
    """One-to-one pairs of A's and B's lines by the share of the seam they cover together (at least half); and the
    lines left unpaired on each side."""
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
        used_a.add(a[0])
        used_b.add(b[0])
        pairs.append((a, b, share))
    left = [a for a in A if a[0] not in used_a], [b for b in B if b[0] not in used_b]
    return pairs, left


def shrinkage(fit, order):
    """Per piece, the shrinkage (%) that brings the simulated cloth back to its drafted size after the traced import
    rescaled it (`sew_by_position`'s fit): 100 x draft / MD. A piece that can't be placed at its cut area without
    entering the body (a half-skirt whose cut hangs inside the hips' width until it settles) comes in bigger; shrinkage
    simulates it at its cut size (the Kunoichi skirt, 2026-12-05)."""
    return [round(100 * float(np.mean(fit[n]["scale"])), 2) for n in order]


def sew_by_position(outlines, placed, order, seams, by="box", slack=4.0, prefer=None):
    """PAIRS for SIMULATE from the traced pieces. placed: READ_LINES's pieces in MD's `order` (`placed_order`); seams as
    for `build_plan`. Returns (pairs, fit, report): fit has each piece's lines, worst point distance (mm), scale and
    outline length; report one line per seam with how much of each side was sewn and the lines left (the 2-5 mm bits
    at corners stay unsewn). No traced line goes into two seams."""
    fit = {}
    prefer = prefer or {}
    for n, pc in zip(order, placed):
        if by == "arc":
            # a piece that reads the same mirrored (a cuff: a symmetric trapezoid) ties both ways round: prefer[n] (its
            # OBJ's `uv_winding`) says which (two identical cuffs were read opposite ways and one was sewn on turned,
            # 2026-12-07)
            lines, e, sc, total = traced_by_arc(outlines[n], pc, prefer=prefer.get(n, 0))
            pc.pop("_arc_sign", None)
        else:
            lines, e, sc, total = traced_on_outline(outlines[n], pc)
        # the importer scales a piece to the area it was placed at (`shrinkage` undoes it in the simulation); compare
        # its lines with the draft's at the draft's scale
        k = float(np.mean(sc))
        lines = [(i, ln * k, s0, s1) for i, ln, s0, s1 in lines]
        fit[n] = dict(lines=lines, worst=e, scale=sc, total=total)
    pairs, report, used = [], [], set()
    for a, a1, a2, b, b1, b2 in seams:
        # slack: how far (mm) a traced line may run past the seam's ends (a notch's short lines shift MD's line ends
        # 7-8 mm, so the jacket's lines ran past them, 2026-12-07)
        A, La = seam_runs(fit[a]["lines"], fit[a]["total"], edge_params(outlines[a])[2], a1, a2, slack)
        B, Lb = seam_runs(fit[b]["lines"], fit[b]["total"], edge_params(outlines[b])[2], b1, b2, slack)
        pp, (la, lb) = pair_runs(A, B)
        for x, y, _ in pp:
            for key in ((a, x[0]), (b, y[0])):
                assert key not in used, f"line {key} in two seams"
                used.add(key)
        for x, y, share in pp:
            same = (x[3] > x[2]) == (y[3] > y[2])
            pairs.append((order.index(a), x[0], order.index(b), y[0], bool(same)))
        cover_a = sum(x[1] for x, _, _ in pp) / La
        cover_b = sum(y[1] for _, y, _ in pp) / Lb
        report.append(f"{a} {a1}>{a2} ({La:.0f} mm) to {b} {b1}>{b2} ({Lb:.0f} mm): {len(pp)} line pairs "
                      f"[{', '.join(f'{x[1]:.0f}/{y[1]:.0f}' for x, y, _ in pp)}], sewn {100 * cover_a:.0f}% / "
                      f"{100 * cover_b:.0f}%; left: {[round(x[1], 1) for x in la]} / {[round(y[1], 1) for y in lb]}")
    return pairs, fit, report


# ------------------------------------------------------------------------------------------------- measure


def read_drape(path):
    """MD's thin OBJ export (mm, y up) as (V xyz mm z-up, UV, {object: faces as (vertex, uv) index lists})."""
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


def read_avatar(path):
    """The avatar OBJ given to MD (metres, y up) as points in mm, z up, and vertex normals (their sense is set by
    `measure_drape` from the placed pieces)."""
    V, F = [], []
    for line in open(path):
        if line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("f "):
            F.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
    V = np.array(V)[:, [0, 2, 1]] * 1000
    N = np.zeros_like(V)
    for f in F:
        a, b, c = V[f[0]], V[f[1]], V[f[2]]
        n = np.cross(c - a, b - a)
        for i in f:
            N[i] += n
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return V, N


def clearance(P, B, BN):
    """Each point's signed gap to the nearest body vertex along its normal (mm)."""
    out = np.empty(len(P))
    for i in range(0, len(P), 2000):
        q = P[i:i + 2000]
        d2 = ((q[:, None, :] - B[None, :, :]) ** 2).sum(-1)
        j = d2.argmin(1)
        out[i:i + 2000] = ((q - B[j]) * BN[j]).sum(1)
    return out


def convex_hull_2d(P):
    """The convex hull of 2D points, counter-clockwise (monotone chain)."""
    P = sorted(set(map(tuple, np.round(P, 3))))
    if len(P) < 3:
        return np.array(P)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(P):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], q) <= 0:
            hi.pop()
        hi.append(q)
    return np.array(lo[:-1] + hi[:-1])


def hull_depth(P, B, dz=10.0):
    """How far each point lies inside the body's convex hull at its height (mm; negative outside): the hull is the
    tape-measure line round the body's section in a slab dz thick. Loose cloth falls off the body and is taut across
    hollows: anything that hangs, or is pulled round the body (a drawstring, a waistband), lies on or outside this line.
    A hanging piece deep inside it follows a contour it should bridge (references/marvelous-designer.md §6; the
    Kunoichi skirt's channel, drape c: 26 mm into the hollow above the cleft). Give an avatar without the arms, or the
    hull spans the gap between arm and body."""
    out = np.full(len(P), -1e9)
    for z0 in np.arange(np.floor(P[:, 2].min() / dz) * dz, P[:, 2].max() + dz, dz):
        m = (P[:, 2] >= z0) & (P[:, 2] < z0 + dz)
        if not m.any():
            continue
        sl = B[(B[:, 2] >= z0 - dz / 2) & (B[:, 2] < z0 + 1.5 * dz)][:, :2]
        if len(sl) < 3:
            continue
        H = convex_hull_2d(sl)
        A, Bq = H, np.roll(H, -1, axis=0)
        e = Bq - A
        L = np.maximum(np.linalg.norm(e, axis=1), 1e-9)
        q = P[m][:, :2]
        d = (e[None, :, 0] * (q[:, None, 1] - A[None, :, 1]) - e[None, :, 1] * (q[:, None, 0] - A[None, :, 0])) / L
        out[m] = d.min(1)                       # inside a CCW hull every edge's distance is positive: the nearest edge
    return out


def measure_drape(frames, avatar):
    """frames: [(label, drape OBJ path)], the first as placed (SIMULATE's "start"). Each piece's UV scale is fitted on
    each axis from the piece as placed; then at every frame its stretch against that pattern (p5/p50/p95 %), its gap to
    the skin, how far each vertex moved from where it was placed, and its points. Returns rows (frame, piece, stretch
    percentiles, gaps, moves, points)."""
    B, BN = read_avatar(avatar)
    D0 = read_drape(frames[0][1])
    sign = np.sign(np.median(clearance(D0[0][::25], B, BN)))   # the normals' sense, from the placed pieces (outside)
    BN = BN * (sign if sign else 1)
    rows = []
    for fr, path in frames:
        V, T, objs = read_drape(path)
        for name, F in objs.items():
            vi = sorted({v for f in F for v, _ in f})
            E = {}
            for f in F:
                for k in range(len(f)):
                    a, b = f[k], f[(k + 1) % len(f)]
                    E[tuple(sorted((a, b)))] = 1
            E = np.array(list(E))
            if fr == frames[0][0]:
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
            rows.append((fr, name, np.percentile(st, [5, 50, 95]), cl, mv, V[vi], hull_depth(V[vi], B)))
    return rows


def measure_lines(rows, frames, height_offset_cm=0.0):
    """`measure_drape`'s rows as text, a block per frame; heights are z + height_offset_cm, in cm."""
    out = []
    for fr in [f for f, _ in frames]:
        out.append(f"--- frame {fr}")
        for r in rows:
            if r[0] != fr:
                continue
            _, name, st, cl, mv, P, hd = r
            out.append(f"  {name:20s} stretch vs pattern p5/p50/p95 {st[0]:+5.1f} {st[1]:+5.1f} {st[2]:+5.1f}%  "
                       f"skin gap p5/p50/p95 {np.percentile(cl, 5):5.1f} {np.percentile(cl, 50):5.1f} "
                       f"{np.percentile(cl, 95):5.1f} mm (inside {100 * np.mean(cl < 0):4.1f}%)  moved p50/p95/max "
                       f"{np.percentile(mv, 50):5.1f} {np.percentile(mv, 95):5.1f} {mv.max():5.1f} mm  "
                       f"z {P[:, 2].min() / 10 + height_offset_cm:5.1f}-{P[:, 2].max() / 10 + height_offset_cm:5.1f} cm")
            k = int(np.argmax(hd))
            out.append(f"  {'':20s} inside the body's hull (tape line) p95/max {max(np.percentile(hd, 95), 0):5.1f} "
                       f"{max(hd[k], 0):5.1f} mm, deepest at z {P[k, 2] / 10 + height_offset_cm:5.1f} cm x {P[k, 0] / 10:+5.1f}")
    return out
