"""Flat patterns drafted from the body's measurements (stage 2b, 2026-12-04). Plain Python + numpy: runs under the
system Python and inside Blender.

    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import patternlib as pl

references/pattern-drafting.md is the method. A cloth garment is made as a real one is: measure the body, draft flat
pieces from the numbers, sew, put on, adjust the numbers. This module holds the flat side of that:

- `girth`, `girths`, `measurements`: a tape measure round the body at a height. A tape spans hollows, so a girth is
  the perimeter of the convex hull of the body's slice at that height (the slice of a closed mesh by a plane).
- `Piece`: one flat pattern piece, its outline in mm (x right, y up, counter-clockwise), its edges named by the
  outline points they run between, its grain. Corners lie at every edge's ends: MD 2025.2 sews whole lines only
  and splits an outline into lines only at corners (marvelous-designer.md §8).
- `Seam`: two named edges sewn together, and which way round. `Pattern.check` reports each seam's two lengths: a
  longer side is ease, eased or gathered in, and is reported, never silently allowed.
- Blocks with adjustable numbers: `band` (a waistband, a binding strip, a collar stand), `skirt_panel` (straight to
  flared, from waist, hip and length). More are added as outfits need them, each with its source numbers.
- `sheet`: the pattern sheet the user reviews (SVG at real size, each seam's two edges in one colour, lengths, grain).
- `to_json` / `from_json`: the pattern as data, read by the MD script that builds and sews the pieces.
- Moulage (2026-12-04, the Kunoichi top; references/pattern-drafting.md §4, "By moulage"): a piece drawn on the dress
  form as a mesh, taken off flat. `flatten` (Blender only: it imports bpy when called) cuts its `Dart`s, unwraps it
  by minimum stretch, scales and turns it to its grain and trues its outline (`true_outline`: corners kept, the rest
  smoothed, so MD's tracer breaks lines only at corners). `md_outline` writes the outline for MD's
  `CreatePatternWithPoints` (mdsew.py), `mirror_outline` gives the other side's, `strain_table` shows where the flat
  piece fights the form, `boundary_loop` and `dart_slits` read a flattened piece's outline.

Lengths are in mm throughout, except the moulage functions: the form and the pieces drawn on it are in metres (the
workbench's units), and so is the flat piece `flatten` returns; `md_outline` writes mm. Design numbers (ease, depth,
flare) are the caller's, labelled as theirs in the sheet.
"""
import json
import math
from dataclasses import dataclass, field

import numpy as np

# ---------------------------------------------------------------------------------------------------- measuring


def slice_points(verts, faces, z, axis=2):
    """Points where a triangle mesh crosses the plane coordinate[axis] == z. verts (n,3), faces (m,3) of indices.
    Returns (k, 2) points in the other two coordinates, in the mesh's units."""
    V = np.asarray(verts, float)
    F = np.asarray(faces, int)
    other = [a for a in range(3) if a != axis]
    h = V[:, axis] - z
    out = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        ha, hb = h[F[:, a]], h[F[:, b]]
        m = (ha * hb) < 0
        if not m.any():
            continue
        t = ha[m] / (ha[m] - hb[m])
        pa, pb = V[F[m, a]][:, other], V[F[m, b]][:, other]
        out.append(pa + (pb - pa) * t[:, None])
    return np.concatenate(out) if out else np.zeros((0, 2))


def hull(points):
    """Convex hull of 2D points, counter-clockwise (Andrew's monotone chain)."""
    P = sorted(set(map(tuple, np.round(np.asarray(points, float), 9))))
    if len(P) < 3:
        return np.array(P)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in P:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(P):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return np.array(lower[:-1] + upper[:-1])


def perimeter(poly):
    poly = np.asarray(poly, float)
    return float(np.linalg.norm(np.roll(poly, -1, 0) - poly, axis=1).sum())


def girth(verts, faces, z, axis=2, keep=None):
    """Tape-measure girth at height z: the convex hull's perimeter of the slice. `keep(points) -> mask` drops parts
    the tape doesn't go round (the arms beside the bust, the other leg)."""
    pts = slice_points(verts, faces, z, axis)
    if keep is not None and len(pts):
        pts = pts[keep(pts)]
    if len(pts) < 3:
        return 0.0
    return perimeter(hull(pts))


def measurements(verts, faces, heights, scale=1000.0, axis=2, keep=None):
    """{name: girth in mm} for {name: height in the mesh's units}; `keep` as in `girth`, or {name: keep}. The
    heights themselves come from the body's landmarks (bust apex, natural waist, widest hip), stated with their
    source in measurements.json."""
    out = {}
    for name, z in heights.items():
        k = keep.get(name) if isinstance(keep, dict) else keep
        out[name] = round(girth(verts, faces, z, axis, k) * scale, 1)
    return out


# ---------------------------------------------------------------------------------------------------- pieces


@dataclass
class Piece:
    name: str
    points: list                      # outline in mm, counter-clockwise, not closed (last != first)
    edges: dict                       # edge name -> (start index, end index) along the outline, counter-clockwise
    grain: tuple = (0.0, 1.0)         # warp direction in the piece's plane
    notes: dict = field(default_factory=dict)   # design numbers and where each came from

    def __post_init__(self):
        self.points = [tuple(map(float, p)) for p in self.points]
        if signed_area(self.points) < 0:
            raise ValueError(f"{self.name}: outline must run counter-clockwise")

    def edge_points(self, name):
        i, j = self.edges[name]
        n = len(self.points)
        idx = [i]
        while idx[-1] != j:
            idx.append((idx[-1] + 1) % n)
        return [self.points[k] for k in idx]

    def edge_length(self, name):
        return perimeter_open(self.edge_points(name))

    def corners(self):
        """Indices where an edge starts or ends: MD must see a corner at each."""
        return sorted({i for e in self.edges.values() for i in e})

    def check(self):
        """Problems with the piece on its own: a crossing outline (it blocks MD's bridge), edges that overlap."""
        problems = []
        if outline_crosses(self.points):
            problems.append(f"{self.name}: outline crosses itself")
        n = len(self.points)
        used = {}
        for name, (i, j) in self.edges.items():
            k = i
            while k != j:
                seg = (k, (k + 1) % n)
                if seg in used:
                    problems.append(f"{self.name}: edges {used[seg]} and {name} overlap")
                used[seg] = name
                k = (k + 1) % n
        return problems


def signed_area(pts):
    P = np.asarray(pts, float)
    x, y = P[:, 0], P[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def perimeter_open(pts):
    P = np.asarray(pts, float)
    return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


def _seg_cross(p, q, r, s):
    def orient(a, b, c):
        return np.sign((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    return orient(p, q, r) * orient(p, q, s) < 0 and orient(r, s, p) * orient(r, s, q) < 0


def outline_crosses(pts):
    n = len(pts)
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            if _seg_cross(pts[i], pts[(i + 1) % n], pts[j], pts[(j + 1) % n]):
                return True
    return False


@dataclass
class Seam:
    a: tuple                          # (piece name, edge name)
    b: tuple
    reverse: bool = True              # edges run opposite ways round their outlines (the usual for a sewn seam)
    name: str = ""


@dataclass
class Pattern:
    name: str
    pieces: list
    seams: list
    notes: dict = field(default_factory=dict)

    def piece(self, name):
        return next(p for p in self.pieces if p.name == name)

    def check(self, tolerance=2.0):
        """(problems, seam table). Each seam row: names, both lengths, the difference in mm. A difference beyond
        `tolerance` mm is a problem unless the seam's name says it is eased or gathered."""
        problems = [m for p in self.pieces for m in p.check()]
        rows = []
        for s in self.seams:
            la = self.piece(s.a[0]).edge_length(s.a[1])
            lb = self.piece(s.b[0]).edge_length(s.b[1])
            rows.append({"seam": s.name or f"{s.a[0]}.{s.a[1]}-{s.b[0]}.{s.b[1]}",
                         "a": round(la, 1), "b": round(lb, 1), "diff": round(la - lb, 1)})
            if abs(la - lb) > tolerance and not any(w in (s.name or "") for w in ("ease", "gather")):
                problems.append(f"seam {rows[-1]['seam']}: {la:.1f} vs {lb:.1f} mm")
        return problems, rows


def to_json(pattern, path=None):
    data = {"name": pattern.name, "notes": pattern.notes,
            "pieces": [{"name": p.name, "points": [list(q) for q in p.points],
                        "edges": {k: list(v) for k, v in p.edges.items()},
                        "grain": list(p.grain), "notes": p.notes} for p in pattern.pieces],
            "seams": [{"a": list(s.a), "b": list(s.b), "reverse": s.reverse, "name": s.name}
                      for s in pattern.seams]}
    text = json.dumps(data, indent=1)
    if path:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text + "\n")
    return data


def from_json(path_or_data):
    data = path_or_data
    if not isinstance(data, dict):
        with open(path_or_data, encoding="utf-8") as f:
            data = json.load(f)
    pieces = [Piece(p["name"], p["points"], {k: tuple(v) for k, v in p["edges"].items()},
                    tuple(p.get("grain", (0, 1))), p.get("notes", {})) for p in data["pieces"]]
    seams = [Seam(tuple(s["a"]), tuple(s["b"]), s.get("reverse", True), s.get("name", "")) for s in data["seams"]]
    return Pattern(data["name"], pieces, seams, data.get("notes", {}))


# ---------------------------------------------------------------------------------------------------- blocks


def band(name, length, width, notes=None):
    """A straight band: a waistband, a binding strip, a collar stand. Edges: bottom, right, top, left."""
    pts = [(0, 0), (length, 0), (length, width), (0, width)]
    return Piece(name, pts, {"bottom": (0, 1), "right": (1, 2), "top": (2, 3), "left": (3, 0)},
                 grain=(1.0, 0.0), notes=notes or {"length": length, "width": width})


def skirt_panel(name, waist, hip, length, hip_depth=200.0, flare=0.0, ease_hip=0.0, steps=8, notes=None):
    """One panel of a skirt cut in `panels` equal parts round the body: pass waist and hip already divided by the
    panel count (a quarter for a four-panel skirt). Curved out from waist to hip line, then a straight line to the hem
    with `flare` mm added on each side, the curve running into it without a corner. `ease_hip` mm added across the hip, per panel. The waist curve dips
    nothing here: a dipped waist is a design number to add when one is needed. Edges: hem, right, waist, left."""
    hw = (hip + ease_hip) / 2.0
    ww = waist / 2.0
    left, right = [], []
    drop = max(length - hip_depth, 1e-6)
    # waist to hip line: a cubic whose end tangent runs on into the flare line, so the side has no corner there
    d = np.array([flare, -drop]); d /= np.linalg.norm(d)
    P0, P3 = np.array([ww, length]), np.array([hw, length - hip_depth])
    P1 = P0 + np.array([(hw - ww) * 0.6, -hip_depth / 3])
    P2 = P3 - d * hip_depth / 3
    for k in range(steps + 1):
        s = k / steps
        x, y = (1 - s) ** 3 * P0 + 3 * (1 - s) ** 2 * s * P1 + 3 * (1 - s) * s ** 2 * P2 + s ** 3 * P3
        right.append((x, y))
        left.append((-x, y))
    right.append((hw + flare, 0.0))
    left.append((-(hw + flare), 0.0))
    # counter-clockwise from the hem's left end: hem, right side up, waist right-to-left, left side down
    pts = [left[-1], right[-1]] + right[-2::-1][:-1] + [right[0], left[0]] + left[1:-1]
    n = len(pts)
    i_right_top = 2 + len(right) - 2               # index of right[0]
    edges = {"hem": (0, 1), "right": (1, i_right_top), "waist": (i_right_top, i_right_top + 1),
             "left": (i_right_top + 1, 0)}
    return Piece(name, pts, edges, notes=notes or {"waist": waist, "hip": hip, "length": length,
                                                   "hip_depth": hip_depth, "flare": flare, "ease_hip": ease_hip,
                                                   "hem_to_hip": drop})


# ---------------------------------------------------------------------------------------------------- sheet

COLOURS = ["#d62728", "#1f77b4", "#2ca02c", "#9467bd", "#ff7f0e", "#17becf", "#e377c2", "#8c564b", "#bcbd22"]


def sheet(pattern, path, gap=40.0, title=None):
    """The pattern sheet: every piece at real size (1 SVG unit = 1 mm, drawn 1 px per mm), laid out in a row, each seam's two edges in
    one colour with its number and both lengths, unsewn edges grey, a grain arrow, a 100 mm scale bar, and the
    pattern's design numbers. Returns the SVG text."""
    problems, rows = pattern.check()
    colour = {}
    label = {}
    for k, s in enumerate(pattern.seams):
        for end in (s.a, s.b):
            colour[end] = COLOURS[k % len(COLOURS)]
            label[end] = k + 1
    parts, x0, top, bottom = [], 0.0, 0.0, 0.0
    for p in pattern.pieces:
        P = np.asarray(p.points)
        mn, mx = P.min(0), P.max(0)
        def T(q, mn=mn, mx=mx, x0=x0):              # SVG y runs down: flip, and lay pieces in a row
            return (q[0] - mn[0] + x0, mx[1] - q[1])
        poly = " ".join(f"{T(q)[0]:.1f},{T(q)[1]:.1f}" for q in p.points)
        parts.append(f'<polygon points="{poly}" fill="#f7f3ea" stroke="none"/>')
        for ename in p.edges:
            key = (p.name, ename)
            c = colour.get(key, "#999")
            pts = " ".join(f"{T(q)[0]:.1f},{T(q)[1]:.1f}" for q in p.edge_points(ename))
            parts.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{3 if key in colour else 1.5}"/>')
            mid = p.edge_points(ename)[len(p.edge_points(ename)) // 2]
            mx_, my_ = T(mid)
            tag = f"{label[key]}: " if key in label else ""
            parts.append(f'<text x="{mx_:.1f}" y="{my_:.1f}" font-size="9" fill="{c}">{tag}{ename} '
                         f'{p.edge_length(ename):.0f}</text>')
        cx, cy = T(P.mean(0))
        g = np.asarray(p.grain, float)
        g = g / (np.linalg.norm(g) or 1) * 40
        parts.append(f'<line x1="{cx - g[0]:.1f}" y1="{cy + g[1]:.1f}" x2="{cx + g[0]:.1f}" y2="{cy - g[1]:.1f}" '
                     f'stroke="#444" stroke-width="1" marker-end="url(#arrow)"/>')
        parts.append(f'<text x="{cx:.1f}" y="{cy + 14:.1f}" font-size="12" text-anchor="middle">{p.name}</text>')
        bottom = max(bottom, mx[1] - mn[1])
        x0 += (mx[0] - mn[0]) + gap
    y = bottom + 30
    parts.append(f'<line x1="0" y1="{y}" x2="100" y2="{y}" stroke="#000" stroke-width="2"/>'
                 f'<text x="0" y="{y + 14}" font-size="10">100 mm</text>')
    lines = [title or pattern.name]
    lines += [f"{k + 1}. {r['seam']}: {r['a']} / {r['b']} mm (diff {r['diff']})" for k, r in enumerate(rows)]
    lines += [f"{k}: {v}" for k, v in pattern.notes.items()]
    lines += [f"PROBLEM: {m}" for m in problems]
    for k, s in enumerate(lines):
        parts.append(f'<text x="0" y="{y + 34 + 13 * k}" font-size="10">{_esc(s)}</text>')
    w, h = x0, y + 50 + 13 * len(lines)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 10:.0f}" height="{h + 10:.0f}" '
           f'viewBox="-10 -10 {w + 10:.0f} {h + 10:.0f}" font-family="sans-serif">'
           '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">'
           '<path d="M0,0 L6,3 L0,6 z" fill="#444"/></marker></defs>'
           '<rect x="-10" y="-10" width="100%" height="100%" fill="white"/>' + "".join(parts) + "</svg>")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    return svg


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------------------------------------------- moulage


@dataclass
class Dart:
    """A dart cut into a piece on the form before it is flattened: the faces near the plane coordinate[axis] == value
    are split along it, and the new edges where keep(point, tol) holds are opened. The Kunoichi side dart: axis "z" at
    the apex's height, keep where x is past the apex + 1.5 cm (the dart stops short of the apex)."""
    name: str
    axis: str                         # "x", "y" or "z"
    value: float
    keep: object                      # keep(point, tol) -> bool


def boundary_loop(faces, n=None):
    """The open edges of a disc of faces (lists of vertex indices) as one loop of vertex indices. `n` is unused (kept
    for callers that pass the vertex count)."""
    cnt = {}
    for f in faces:
        for a, b in zip(f, list(f[1:]) + list(f[:1])):
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
    nb = {}
    for (a, b), c in cnt.items():
        if c == 1:
            nb.setdefault(a, []).append(b)
            nb.setdefault(b, []).append(a)
    start = next(iter(nb))
    loop, prev = [start], None
    while True:
        cur = loop[-1]
        nxt = [q for q in nb[cur] if q != prev]
        if not nxt or nxt[0] == start:
            break
        prev = cur
        loop.append(nxt[0])
    return loop


def _twins(P, loop):
    """Positions on the loop that occur twice (a dart's slit: its two cut sides share their 3D points)."""
    Q = np.asarray(P, float)[loop]
    n = len(loop)
    return [k for k in range(n) if int((np.linalg.norm(Q - Q[k], axis=1) < 1e-7).sum()) > 1]


def dart_slits(P, loop):
    """Each dart on a flattened piece's outline, as loop positions (indices into `loop`): dict(tip, inner, mouth, run).
    The slit's points occur twice on the outline (both cut sides); its tip once, between them. `mouth` is the pair at
    the piece's edge, `inner` the pair beside the tip, `run` every position on the slit, tip included."""
    n = len(loop)
    twin = set(_twins(P, loop))
    out = []
    for k in range(n):
        if k in twin or (k - 1) % n not in twin or (k + 1) % n not in twin:
            continue
        run, ends = [k], []
        for step in (-1, 1):
            j = (k + step) % n
            while j in twin and (j + step) % n in twin:
                run.append(j)
                j = (j + step) % n
            run.append(j)
            ends.append(j)
        out.append(dict(tip=k, inner=[(k - 1) % n, (k + 1) % n], mouth=ends, run=sorted(set(run))))
    return out


def true_outline(UV, P, faces, corners=(), notches=(), notch=.0008, rounds=40, max_move=.001, ease_rounds=60):
    """The pattern's outline trued: corners kept where the piece has them (the outline points nearest `corners`, 3D
    points on the form; both sides of each dart at its mouth, beside its tip, and the tip), every other outline point
    smoothed (Taubin, so curves keep their size), so Marvelous Designer's tracer breaks lines only at corners (MD 2025.2
    sews whole lines only). The move is capped at `max_move` along the outline and eased into the piece behind it. A
    notch (3D points) is pushed `notch` into the piece: a deliberate line break on a straight edge where the seam
    changes partner. Returns (UV, info): info has the corners kept, the largest move and the six largest with their
    3D points."""
    P = np.asarray(P, float)
    loop = boundary_loop(faces)
    n = len(loop)
    fixed = set()
    for c in corners:
        c = np.array(c[:])
        d = np.linalg.norm(P[loop] - c, axis=1)
        fixed |= {k for k in range(n) if d[k] < d.min() + 1e-4}
    for s in dart_slits(P, loop):
        fixed |= set(s["mouth"]) | set(s["inner"]) | {s["tip"]}
    U = UV.copy()
    for _ in range(rounds):
        for lam in (.5, -.53):
            Q = U.copy()
            for k in range(n):
                if k in fixed:
                    continue
                a, b, c = loop[k - 1], loop[k], loop[(k + 1) % n]
                Q[b] = U[b] + lam * ((U[a] + U[c]) / 2 - U[b])
            U = Q
    Dp = U - UV
    ln = np.linalg.norm(Dp, axis=1, keepdims=True)
    Dp = Dp * np.minimum(1.0, max_move / np.maximum(ln, 1e-12))
    onb = np.zeros(len(UV), bool)
    onb[loop] = True
    nb = [[] for _ in range(len(UV))]
    for f in faces:
        f = list(f)
        for i_, j_ in zip(f, f[1:] + f[:1]):
            nb[i_].append(j_)
            nb[j_].append(i_)
    for _ in range(ease_rounds):
        Dn = Dp.copy()
        for v in range(len(UV)):
            if not onb[v] and nb[v]:
                Dn[v] = Dp[nb[v]].mean(0)
        Dp = Dn
    U = UV + Dp
    mv = np.linalg.norm(U - UV, axis=1)
    worst = [(float(mv[k]), P[k].tolist()) for k in np.argsort(-mv)[:6]]
    for c in notches:
        c = np.array(c[:])
        k = int(np.argmin(np.linalg.norm(P[loop] - c, axis=1)))
        a, b, cc = loop[k - 1], loop[k], loop[(k + 1) % n]
        t = U[cc] - U[a]
        nrm = np.array([-t[1], t[0]]) / max(np.linalg.norm(t), 1e-12)
        inside = U.mean(0) - U[b]
        U[b] = U[b] + nrm * notch * (1 if nrm @ inside > 0 else -1)
    return U, dict(corners_kept=len(fixed), moved=float(mv.max()), worst=worst, notches=len(notches))


def flatten(name, V, F, darts=(), grain="z", iterations=400, corners=(), notches=(), height_offset=0.0, log=print,
            hold=()):
    """Take a piece off the dress form flat (moulage). V: its points on the form (metres), F: faces. Blender only.

    The piece's `Dart`s are cut first; then Blender's minimum-stretch unwrap at `iterations` (it stops at 10 by default,
    and a pattern then reads +/-6.5% with blobs), scaled so the median edge keeps its length on the form, turned so 3D z
    runs along +v (grain "z", +u along 3D x) or the piece's length does (grain "len"), moved to the origin and trued
    (`true_outline`, with `corners` and `notches`). Returns (UV in metres, the 3D points, faces, each edge's strain:
    flat length / length on the form - 1). `log` takes its report; heights in it are z + `height_offset`, in cm."""
    import bmesh
    import bpy
    bm = bmesh.new()
    vs = [bm.verts.new(q) for q in V]
    for f in F:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    for dart in darts:
        what, ax, val, keep = dart.name, dart.axis, dart.value, dart.keep
        k_ = "xyz".index(ax)
        no = [0, 0, 0]
        no[k_] = 1
        co = [0, 0, 0]
        co[k_] = val
        geom = [f for f in bm.faces if abs(f.calc_center_median()[k_] - val) < .02 and keep(f.calc_center_median(), .006)]
        g = list({v for f in geom for v in f.verts}) + list({e for f in geom for e in f.edges}) + geom
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no)
        bmesh.ops.dissolve_degenerate(bm, dist=4e-4, edges=bm.edges[:])      # the cut's slivers
        # the slivers' dissolve merges a cut point into a neighbour up to 0.4 mm off the plane, and the slit then
        # stops there: a vertical dart on the Dojo front (2026-12-16) broke into a slit and two holes MD can't mesh.
        # Points that near the plane, inside the dart, go back onto it
        for v in bm.verts:
            if abs(v.co[k_] - val) < 5e-4 and keep(v.co, 1e-6):
                v.co[k_] = val
        on = [e for e in bm.edges if all(abs(v.co[k_] - val) < 1e-6 and keep(v.co, 1e-6) for v in e.verts)
              and len(e.link_faces) == 2]
        bmesh.ops.split_edges(bm, edges=on)
        log(f"OUT {name}: {what} dart, {len(on)} edges cut")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    me.uv_layers.new(name="pattern")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", margin=0.0, iterations=int(iterations), fill_holes=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if hold:
        _hold_edges(me, hold, iterations, log, name)
    P = np.array([v.co[:] for v in me.vertices])
    UV = np.zeros((len(P), 2))
    for lp in me.loops:
        UV[lp.vertex_index] = me.uv_layers["pattern"].data[lp.index].uv
    E = [tuple(e.vertices) for e in me.edges]
    d3 = np.array([np.linalg.norm(P[a] - P[b]) for a, b in E])
    d2 = np.array([np.linalg.norm(UV[a] - UV[b]) for a, b in E])
    UV *= float(np.median(d3 / np.maximum(d2, 1e-12)))
    if grain == "z":
        gz = np.linalg.lstsq(np.c_[UV, np.ones(len(UV))], P[:, 2], rcond=None)[0][:2]
        ang = math.atan2(gz[0], gz[1])
    else:
        c0 = UV - UV.mean(0)
        w_, vv = np.linalg.eigh(c0.T @ c0)
        ax = vv[:, -1]
        ang = math.atan2(ax[0], ax[1]) - math.pi / 2
    R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    UV = UV @ R.T
    gx = np.linalg.lstsq(np.c_[UV, np.ones(len(UV))], P[:, 0], rcond=None)[0][:2]
    if grain == "z" and gx[0] < 0:
        UV[:, 0] *= -1
    UV -= UV.min(0)
    F2 = [list(p.vertices) for p in me.polygons]
    UV, info = true_outline(UV, P, F2, corners, notches)
    for mv, q in info["worst"]:
        if mv > .0008:
            log(f"   moved {1000 * mv:.2f} mm at x {100 * q[0]:.1f} y {100 * q[1]:.1f} height {100 * (q[2] + height_offset):.1f}")
    log(f"OUT {name}: outline trued, {info['corners_kept']} corners kept, points moved up to {1000 * info['moved']:.2f} mm"
        + (f", {info['notches']} notch" if info["notches"] else ""))
    d2 = np.array([np.linalg.norm(UV[a] - UV[b]) for a, b in E])
    strain = d2 / np.maximum(d3, 1e-12) - 1
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    log(f"OUT {name}: {100 * UV[:, 0].max():.1f} x {100 * UV[:, 1].max():.1f} cm flat; edge length off the form "
        f"p5 {100 * np.percentile(strain, 5):+.1f}% p95 {100 * np.percentile(strain, 95):+.1f}% "
        f"worst {100 * strain[np.argmax(np.abs(strain))]:+.1f}%")
    return UV, P, F2, strain


def _hold_edges(me, hold, iterations, log, name):
    """A seam trued: each hold is (a, b, length): two 3D points naming a stretch of the piece's edge (the boundary path
    between the vertices nearest them, the shorter way round) and the length it must have flat (metres; None: its
    length on the form). A seam sewn to edges of different lengths gathers the longer (the Dojo mock wrap's under front
    289 mm into 252-270, a roll under the V, 2026-12-16). The edge is laid out again at that length (each step keeps its
    flat direction, from its first point), and the rest of the flat piece follows it: every point keeps its offset from
    the mean of its neighbours (Laplacian coordinates, least squares), so the difference spreads through the piece.
    (Re-unwrapping with the edge pinned failed: minimum stretch did not solve, 2026-12-16.)"""
    P = np.array([v.co[:] for v in me.vertices])
    uvl = me.uv_layers["pattern"].data
    UV = np.zeros((len(P), 2))
    for lp in me.loops:
        UV[lp.vertex_index] = uvl[lp.index].uv
    E = [tuple(e.vertices) for e in me.edges]
    d3 = np.array([np.linalg.norm(P[a] - P[b]) for a, b in E])
    d2 = np.array([np.linalg.norm(UV[a] - UV[b]) for a, b in E])
    sc = float(np.median(d2 / np.maximum(d3, 1e-12)))                  # flat units per metre on the form
    loop = boundary_loop([list(p.vertices) for p in me.polygons])
    n = len(loop)
    new = {}
    for a3, b3, target in hold:
        ia = int(np.argmin([np.linalg.norm(P[v] - np.asarray(a3)) for v in loop]))
        ib = int(np.argmin([np.linalg.norm(P[v] - np.asarray(b3)) for v in loop]))
        fwd = (ib - ia) % n
        path = [loop[(ia + k) % n] for k in range(fwd + 1)] if fwd <= n - fwd else [loop[(ia - k) % n] for k in range(n - fwd + 1)]
        seg = [UV[path[k + 1]] - UV[path[k]] for k in range(len(path) - 1)]
        L2 = sum(np.linalg.norm(d) for d in seg) / sc
        L3 = sum(np.linalg.norm(P[path[k + 1]] - P[path[k]]) for k in range(len(path) - 1))
        f = (target if target else L3) / L2
        q = UV[path[0]].copy()
        new[path[0]] = q.copy()
        for k, d in enumerate(seg):
            q = q + d * f
            new[path[k + 1]] = q.copy()
        log(f"OUT {name}: edge held at {1000 * L2 * f:.1f} mm flat (it was {1000 * L2:.1f}; on the form {1000 * L3:.1f})")
    nb = [[] for _ in range(len(P))]
    for a_, b_ in E:
        nb[a_].append(b_)
        nb[b_].append(a_)
    N = len(P)
    Lm = np.eye(N)
    for i, ns in enumerate(nb):
        for j in ns:
            Lm[i, j] -= 1.0 / len(ns)
    delta = Lm @ UV
    W = 10.0
    fixed = list(new)
    C = np.zeros((len(fixed), N))
    for r, v in enumerate(fixed):
        C[r, v] = W
    A = np.vstack([Lm, C])
    rhs = np.vstack([delta, W * np.array([new[v] for v in fixed])])
    UVn = np.linalg.lstsq(A, rhs, rcond=None)[0]
    for lp in me.loops:
        uvl[lp.index].uv = tuple(UVn[lp.vertex_index])


def md_outline(UV, P, faces, corners=(), notches=(), step=.004, dart_across="z"):
    """A flattened piece's outline for Marvelous Designer's CreatePatternWithPoints: points [x mm, y mm, type] from the
    first named corner round the piece; type 0 at the corners, 2 (a spline point) between them every `step` (metres).
    corners: (name, 3D point) pairs; each notch is a corner named "notch"; each dart's mouth is named "dart_lo" and
    "dart_hi" (whether its cut side runs off below or above it along `dart_across`, the axis across the slit) and its
    tip "dart_tip" (with several darts: "dart1_lo" and so on). MD then makes exactly one line per edge, numbered from
    the first point, so seams can be named by their corners (mdsew.line_of). Returns dict(points, corners, ccw)."""
    P = np.asarray(P, float)
    loop = boundary_loop(faces)
    n = len(loop)
    named = {}
    for nm, c in corners:
        named[int(np.argmin(np.linalg.norm(P[loop] - np.array(c[:]), axis=1)))] = nm
    for c in notches:
        named[int(np.argmin(np.linalg.norm(P[loop] - np.array(c[:]), axis=1)))] = "notch"
    slits = dart_slits(P, loop)
    a_ = "xyz".index(dart_across)
    for i, s in enumerate(slits):
        pre = "dart" if len(slits) == 1 else f"dart{i + 1}"
        for k in s["mouth"]:
            c0 = P[loop[k]][a_]
            far = max((P[loop[(k + s_) % n]][a_] for s_ in (-1, 1)), key=lambda c: abs(c - c0))
            named[k] = f"{pre}_lo" if far < c0 else f"{pre}_hi"
        named[s["tip"]] = f"{pre}_tip"
    ks = sorted(named)
    k0 = ks[0]
    order = [(k0 + j) % n for j in range(n)]
    pts, names, last = [], [], None
    for k in order:
        q = UV[loop[k]]
        if k in named:
            pts.append([1000 * q[0], 1000 * q[1], 0])
            names.append(named[k])
            last = q
        elif np.linalg.norm(q - last) >= step:
            nxt = min(((kk - k) % n for kk in ks if (kk - k) % n > 0), default=n)
            if np.linalg.norm(UV[loop[(k + nxt) % n]] - q) >= step * .6:
                pts.append([1000 * q[0], 1000 * q[1], 2])
                last = q
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2
    return dict(points=pts, corners=names, ccw=bool(area > 0))


def mirror_outline(o):
    """The other side's piece from an `md_outline`: x flipped, the points reversed so the outline runs the same way
    round and starts at the same corner."""
    mx = max(q[0] for q in o["points"])
    pts = [[mx - q[0], q[1], q[2]] for q in o["points"]]
    cn = o["corners"]
    return dict(points=[pts[0]] + pts[1:][::-1], corners=[cn[0]] + cn[1:][::-1], ccw=o["ccw"])


def strain_table(UV, P, faces, height_offset=0.0, dz_cm=2, dx_cm=3):
    """Where the flat piece fights the form: the median edge strain in % by 3D height (rows of dz_cm, height = z +
    height_offset) and x (columns of dx_cm). Returns the table as lines of text."""
    P = np.asarray(P, float)
    E = {(min(a, b), max(a, b)) for f in faces for a, b in zip(f, list(f[1:]) + list(f[:1]))}
    rows = {}
    for a, b in E:
        d3 = np.linalg.norm(P[a] - P[b])
        s = np.linalg.norm(UV[a] - UV[b]) / max(d3, 1e-12) - 1
        mid = (P[a] + P[b]) / 2
        key = (int((mid[2] + height_offset) * 100 // dz_cm * dz_cm), int(mid[0] * 100 // dx_cm * dx_cm))
        rows.setdefault(key, []).append(s)
    zs = sorted({k[0] for k in rows}, reverse=True)
    xs = sorted({k[1] for k in rows})
    out = ["z|x  " + " ".join(f"{x:>5d}" for x in xs)]
    for z in zs:
        out.append(f"{z:5d} " + " ".join(f"{100 * np.median(rows[(z, x)]):+5.0f}" if (z, x) in rows else "    ."
                                         for x in xs))
    return out
