"""Kunoichi Outfit: shared builders for cords, bows and tassels (stage 3). Blender only.

Used by tools/create_kunoichi_skirt.py and tools/create_kunoichi_top.py. Built from meshlib's parts; candidates for
meshlib once a third outfit uses them (references/modelling.md, "When code is copied a second time").
"""
import math
import sys
from pathlib import Path

import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

SOLE = .0068                                             # pack heights are above the sole; the body's sole is 6.8 mm under world z 0
TASSEL = dict(loop=.006, head=.005, skirt_len=.032, skirt_r=(.0045, .0065))      # [mine; pack: 5-6 cm below each point]


def frames(path, outs):
    """Stations {c, out, side, along} along a path, `out` made square to the path."""
    sts = []
    for i, c in enumerate(path):
        along = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        out = outs[i] - along * outs[i].dot(along)
        out.normalize()
        sts.append(dict(c=c, out=out, side=along.cross(out), along=along))
    return sts


def radial(p):
    return Vector((p.x, p.y, 0)).normalized()


def cord(path, r, sides=8, tag=0, outs=None, tip=.5):
    """An open round cord along `path`, its frame turned by `outs` (default: away from the body's axis)."""
    outs = outs or [radial(q) for q in path]
    V, F = ml.tube(frames(path, outs), r, sides, tip=tip)
    p = ml.Part()
    p.add(V, F, [tag] * len(F))
    return p


def ring_cord(path, r, sides=10, tag=0):
    """A closed round cord along a closed path."""
    n = len(path)
    V, F = [], []
    for i, c in enumerate(path):
        along = (path[(i + 1) % n] - path[i - 1]).normalized()
        out = radial(c)
        out = (out - along * out.dot(along)).normalized()
        sd = along.cross(out)
        V += [c + (out * math.cos(math.tau * k / sides) + sd * math.sin(math.tau * k / sides)) * r for k in range(sides)]
    F = []
    for i in range(n):
        for k in range(sides):
            f = (i * sides + k, ((i + 1) % n) * sides + k, ((i + 1) % n) * sides + (k + 1) % sides, i * sides + (k + 1) % sides)
            # outward from the cord's own axis (oriented away from the body's axis, the half facing the body was wound
            # inward: 720 edges between faces facing opposite ways, check_garment --construction, 2026-12-05)
            F.append(ml.orient(V, f, sum((V[j] for j in f), Vector()) / 4 - (path[i] + path[(i + 1) % n]) / 2))
    p = ml.Part()
    p.add(V, F, [tag] * len(F))
    return p


def tassel(top, out, scale=1.0, tag=3, down=None, threaded=False):
    """Hangs from `top` along `down` (default plumb; along the surface where it lies on a slope): a small cord loop, a
    round head just under it, and a skirt of threads flaring a little.
    threaded: the cord itself is the tassel's core, as on a real cord end: no loop; the head is threaded on the cord's
    end (the end, at `top`, lies inside it) and the skirt grows out of the head. The plain form's loop, head and skirt
    were three solids with 1-2 mm gaps between them, held by nothing (Kunoichi top audit, 2026-12-04)."""
    p = ml.Part()
    d = Vector(down).normalized() if down is not None else Vector((0, 0, -1))
    up = -d
    out = (out - d * out.dot(d)).normalized()
    head = TASSEL["head"] * scale
    r0, r1 = (r * scale for r in TASSEL["skirt_r"])
    L = TASSEL["skirt_len"] * scale
    if threaded:
        hc = top + d * (head * .35)
        p.extend(ml.sphere(hc, head, n=12, m=8, tag=tag, axis=tuple(up)))
        # the skirt starts inside the head (its first ring hidden there) and leaves it through the head's lower half
        rings = [(head * .3, 0), (r0 * .75, -head * .55), (r0, -head * .55 - .004 * scale),
                 (r0 + (r1 - r0) * .5, -head * .55 - L * .5), (r1, -head * .55 - L * .92), (r1 * .7, -head * .55 - L),
                 (0, -head * .55 - L)]
        V, F = ml.lathe(hc, up, rings, 12)
        p.add(V, F, [tag] * len(F))
        return p
    lp = TASSEL["loop"] * scale
    p.extend(ml.torus(top + d * (lp / 2), out.cross(up), up, lp / 2, .0010 * scale, n=16, m=6, tag=tag))
    hc = top + d * (lp + .0012 * scale + head * 1.06)
    p.extend(ml.sphere(hc, head, n=12, m=8, tag=tag, axis=tuple(up)))
    rings = [(r0 * .35, 0), (r0, -.004 * scale), (r0 + (r1 - r0) * .5, -L * .5), (r1, -L * .92), (r1 * .7, -L), (0, -L)]
    V, F = ml.lathe(hc + d * (head * 1.03), up, rings, 12)
    p.add(V, F, [tag] * len(F))
    return p


def loop_tube(pts, r, sides=8, tag=0, outs=None):
    """A closed round cord through the points (a bow's loop), its frame turned by `outs` (default: away from the axis)."""
    n = len(pts)
    outs = outs or [radial(q) for q in pts]
    V = []
    for i, c in enumerate(pts):
        along = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        out = (outs[i] - along * outs[i].dot(along)).normalized()
        sd = along.cross(out)
        V += [c + (out * math.cos(math.tau * k / sides) + sd * math.sin(math.tau * k / sides)) * r for k in range(sides)]
    F = []
    for i in range(n):
        mid = (pts[i] + pts[(i + 1) % n]) / 2
        for k in range(sides):
            q = [i * sides + k, ((i + 1) % n) * sides + k, ((i + 1) % n) * sides + (k + 1) % sides, i * sides + (k + 1) % sides]
            cen = sum((V[j] for j in q), Vector()) / 4
            F.append(ml.orient(V, q, cen - mid))
    p = ml.Part()
    p.add(V, F, [tag] * len(F))
    return p


def ladder(L, R, base_l, base_r, tol=.0015):
    """Faces between two neighbouring columns (each top to bottom), level rows paired as quads, the rest as triangles."""
    F, i, j = [], 0, 0
    while i < len(L) - 1 or j < len(R) - 1:
        if i < len(L) - 1 and j < len(R) - 1 and abs(L[i + 1].z - R[j + 1].z) < tol:
            F.append((base_l + i, base_l + i + 1, base_r + j + 1, base_r + j))
            i, j = i + 1, j + 1
        elif j >= len(R) - 1 or (i < len(L) - 1 and L[i + 1].z >= R[j + 1].z):
            F.append((base_l + i, base_l + i + 1, base_r + j))
            i += 1
        else:
            F.append((base_l + i, base_r + j + 1, base_r + j))
            j += 1
    return F


def inside_dropped(part, c, rad):
    """`part` without the faces wholly inside the ball (c, rad), its vertices compacted. A bow's loop pinches where it
    turns into the knot: there the turn is tighter than the cord, the tube's inside collapses to a point, the point gets
    no tangent, and Divine refuses the GLB (the Kunoichi nape bow, 2026-12-04). Hidden in the knot's ball, it goes."""
    keep = [k for k, f in enumerate(part.faces) if max((part.verts[i] - c).length for i in f) > rad]
    used = sorted({i for k in keep for i in part.faces[k]})
    remap = {o: j for j, o in enumerate(used)}
    q = ml.Part()
    q.verts = [part.verts[i] for i in used]
    q.faces = [tuple(remap[i] for i in part.faces[k]) for k in keep]
    q.tags = [part.tags[k] for k in keep]
    return q


def bow(knot, out, side, r, loop=(.030, .014), rise=.1, lift=.0, tails=(), tail_r=None, tassel_scale=.8, tag=0, sides=10,
        place=None, tassel_down=None, open_in_knot=False, ends_in_knot=False):
    """A tied bow: a knot (a ball), two flat loops either side along `side` (rising `rise` x width at their far ends; below
    0 they droop), lifted `lift` off the surface they lie on (out), and tails: each a list of points from the knot down,
    ending in a tassel when tassel_scale > 0. `place(q, lift)` puts a loop point on a curved surface (default: the plane).
    open_in_knot: the loops' faces wholly inside the knot's ball are dropped (inside_dropped).
    ends_in_knot: built as the cord it is. Each loop is a length of cord folded back, both ends inside the knot's ball,
    capped; placed on the surface, then smoothed along its length (pushed out again where smoothing sank it), so it
    follows the surface's envelope, not each of its facets. Each tail starts inside the ball. Each tassel is threaded on
    its tail's end. The plain form's loops were closed rings cut open by the ball, and their cut ends stood out of it;
    its tails began outside the ball; placed point by point, the loops kinked over facets (Kunoichi top audit,
    2026-12-04)."""
    p = ml.Part()
    out, side = out.normalized(), side.normalized()
    up = out.cross(side).normalized()
    if up.z < 0:
        up = -up
    rk = r * 1.9
    p.extend(ml.sphere(knot, rk, n=14, m=10, tag=tag, axis=tuple(out)))
    W, H = loop

    def put(q, lf):
        return place(q, lf) if place else (q + out * lf, out)

    for s in (1, -1):
        if ends_in_knot:
            t0 = min(.9 * rk / max(H, 1e-6), .6)             # the planar loop is about .45 x the ball's radius from its centre
            ts = np.linspace(t0, 2 * math.pi - t0, 44)
        else:
            ts = np.linspace(0, 2 * math.pi, 40, endpoint=False)
        qs, lfs = [], []
        for t in ts:
            u = s * W * (1 - math.cos(t)) / 2
            v = H / 2 * math.sin(t) + rise * W * (1 - math.cos(t)) / 2
            qs.append(knot + side * u + up * v)
            lfs.append(lift * math.sin(t / 2))
        placed = [put(q, lf) for q, lf in zip(qs, lfs)]
        pts, outs = [q for q, _ in placed], [o for _, o in placed]
        if ends_in_knot:
            for _ in range(4):                               # smooth along the cord, then out again where it sank
                sm = [pts[0]] + [(pts[i - 1] + pts[i] * 2 + pts[i + 1]) / 4 for i in range(1, len(pts) - 1)] + [pts[-1]]
                for _ in range(2):
                    sm = [sm[0]] + [(sm[i - 1] + sm[i] * 2 + sm[i + 1]) / 4 for i in range(1, len(sm) - 1)] + [sm[-1]]
                pts = []
                for i, q in enumerate(sm):
                    if 0 < i < len(sm) - 1:
                        e, o = put(q, lfs[i])
                        if (q - e).dot(o) < 0:
                            q = e
                    pts.append(q)
            pts[0] = knot + (pts[0] - knot) * .5                # both ends well inside the ball
            pts[-1] = knot + (pts[-1] - knot) * .5
            p.extend(cord(pts, r * .9, sides, tag, outs=outs, tip=.5))
            continue
        lt = loop_tube(pts, r * .9, sides, tag, outs)
        p.extend(inside_dropped(lt, knot, rk * .97) if open_in_knot else lt)
    for k, tl in enumerate(tails):
        if ends_in_knot:
            tl = [knot + (tl[0] - knot) * .3] + list(tl)
        p.extend(cord(tl, tail_r or r * .9, sides, tag, outs=[out] * len(tl)))
        if tassel_scale:
            q = tl[-1]
            dn = tassel_down[k] if tassel_down else (tl[-1] - tl[-3]).normalized()
            if ends_in_knot:
                p.extend(tassel(q, out, scale=tassel_scale, tag=tag, down=dn, threaded=True))
            else:
                p.extend(tassel(q + dn * .002, out, scale=tassel_scale, tag=tag, down=dn))
    p.tags = [tag] * len(p.faces)
    return p


def on_surface(tree, q, axis_pt, off):
    """`q` moved onto the surface in `tree` along the ray from `axis_pt` (a point inside, at q's height) and out `off`."""
    d = Vector((q.x - axis_pt.x, q.y - axis_pt.y, 0))
    if d.length < 1e-6:
        return q
    d.normalize()
    hit = tree.ray_cast(Vector((axis_pt.x, axis_pt.y, q.z)) + d * .4, -d, .4)
    return (hit[0] + d * off) if hit[0] is not None else q
