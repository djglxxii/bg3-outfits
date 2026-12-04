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

Lengths are in mm throughout. Design numbers (ease, depth, flare) are the caller's, labelled as theirs in the sheet.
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
