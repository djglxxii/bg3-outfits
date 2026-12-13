"""Measure a boot as an object: ring tables by height, side and front silhouettes, the top line along the foot, sole
and heel numbers. Pure numpy on (vertices, edges) arrays in the workbench frame (metres, +z up, she faces +y, x > 0 her
left). Used by tools/study_tangerine_tide_phan_boots.py (the example, measured) and tools/create_tangerine_tide_boots_v2.py
(ours, measured the same way, for the comparison).

A section is taken by cutting every edge with a plane, so a coarse mesh is measured as finely as a dense one.
"""
import math

import numpy as np


def cut(V, E, axis, value):
    """Points where edges cross the plane coordinate[axis] = value."""
    a, b = V[E[:, 0]], V[E[:, 1]]
    da, db = a[:, axis] - value, b[:, axis] - value
    m = (da * db < 0)
    t = da[m] / (da[m] - db[m])
    return a[m] + (b[m] - a[m]) * t[:, None]


def hull2d(P):
    """Convex hull of 2D points, counter-clockwise (monotone chain)."""
    P = np.unique(np.round(np.asarray(P, float), 7), axis=0)
    if len(P) < 3:
        return P
    P = P[np.lexsort((P[:, 1], P[:, 0]))]

    def half(pts):
        out = []
        for p in pts:
            while len(out) >= 2 and np.cross(out[-1] - out[-2], p - out[-2]) <= 0:
                out.pop()
            out.append(p)
        return out
    lo, hi = half(P), half(P[::-1])
    return np.array(lo[:-1] + hi[:-1])


def ray_hull(H, c, ang):
    """Distance from c to the hull H's boundary along the direction ang (radians, 0 = +y, pi/2 = +x)."""
    d = np.array([math.sin(ang), math.cos(ang)])
    best = None
    for p, q in zip(H, np.roll(H, -1, 0)):
        e = q - p
        den = d[0] * e[1] - d[1] * e[0]
        if abs(den) < 1e-12:
            continue
        w = p - c
        t = (w[0] * e[1] - w[1] * e[0]) / den
        u = (w[0] * d[1] - w[1] * d[0]) / den
        if t > 0 and -1e-9 <= u <= 1 + 1e-9:
            best = t if best is None else min(best, t)
    return best


ANGLES = list(range(0, 360, 15))                     # degrees, 0 the front, 90 her left boot's outer side


def ring(V, E, z, centre=None):
    """The section at height z as a taut ring: width, depth, centre, the pass-3 generator's keys (cm) and radii by angle
    (mm) about `centre` (x, y) or the section's own box centre."""
    P = cut(V, E, 2, z)
    if len(P) < 6:
        return None
    H = hull2d(P[:, :2])
    x0, x1, y0, y1 = H[:, 0].min(), H[:, 0].max(), H[:, 1].min(), H[:, 1].max()
    c = np.array(centre if centre is not None else ((x0 + x1) / 2, (y0 + y1) / 2))
    # where it is widest: the y of the extreme x points
    wide = float((H[np.argmin(H[:, 0]), 1] + H[np.argmax(H[:, 0]), 1]) / 2)
    radii = {a: ray_hull(H, c, math.radians(a)) for a in ANGLES}
    return dict(z_cm=round(z * 100, 1), width_mm=round((x1 - x0) * 1000, 1), depth_mm=round((y1 - y0) * 1000, 1),
                centre_cm=[round(float(c[0]) * 100, 2), round(float(c[1]) * 100, 2)],
                half_cm=round((x1 - x0) / 2 * 100, 2), cx_cm=round((x0 + x1) / 2 * 100, 2), front_cm=round(y1 * 100, 2),
                back_cm=round(y0 * 100, 2), wide_cm=round(wide * 100, 2),
                radii_mm={str(a): (round(r * 1000, 1) if r is not None else None) for a, r in radii.items()},
                girth_mm=round(float(np.sum(np.linalg.norm(H - np.roll(H, -1, 0), axis=1))) * 1000, 1))


def side_silhouette(V, E, zs, ys):
    """The outline seen from the side: per height the back and front y; per station along the foot the top z (all mm)."""
    rows = []
    for z in zs:
        P = cut(V, E, 2, z)
        if len(P):
            rows.append([round(z * 1000, 1), round(float(P[:, 1].min()) * 1000, 1), round(float(P[:, 1].max()) * 1000, 1)])
    top = []
    for y in ys:
        P = cut(V, E, 1, y)
        if len(P):
            top.append([round(y * 1000, 1), round(float(P[:, 2].max()) * 1000, 1), round(float(P[:, 2].min()) * 1000, 1)])
    return dict(by_height_z_yback_yfront=rows, by_y_ztop_zbottom=top)


def front_silhouette(V, E, zs, xs):
    rows = []
    for z in zs:
        P = cut(V, E, 2, z)
        if len(P):
            rows.append([round(z * 1000, 1), round(float(P[:, 0].min()) * 1000, 1), round(float(P[:, 0].max()) * 1000, 1)])
    top = []
    for x in xs:
        P = cut(V, E, 0, x)
        if len(P):
            top.append([round(x * 1000, 1), round(float(P[:, 2].max()) * 1000, 1)])
    return dict(by_height_z_xin_xout=rows, by_x_ztop=top)


def outline_polygon(sil_rows, top_rows):
    """A closed outline for drawing (mm): up the back, across the top line, down the front (side view)."""
    back = [(r[1], r[0]) for r in sil_rows]
    front = [(r[2], r[0]) for r in sil_rows][::-1]
    return back + [(t[0], t[1]) for t in top_rows] + front


def compare_tables(a, b, key):
    """Row-by-row difference (b - a) of a key in two ring tables matched by height."""
    ad = {r["z_cm"]: r for r in a if r}
    out = []
    for r in b:
        if r and r["z_cm"] in ad and ad[r["z_cm"]].get(key) is not None and r.get(key) is not None:
            out.append((r["z_cm"], r[key] - ad[r["z_cm"]][key]))
    if not out:
        return None
    d = np.array([v for _, v in out])
    return dict(max_abs=round(float(np.abs(d).max()), 1), mean=round(float(d.mean()), 1), mean_abs=round(float(np.abs(d).mean()), 1),
                at=[[z, round(float(v), 1)] for z, v in out])


def mesh_arrays(obj, world=True, select=None):
    """(V, E) numpy arrays of a Blender mesh object (world space); select(V) -> bool mask of vertices to keep."""
    me = obj.data
    V = np.array([tuple(v.co) for v in me.vertices], float)
    if world:
        M = np.array(obj.matrix_world)
        V = V @ M[:3, :3].T + M[:3, 3]
    E = np.array([tuple(e.vertices) for e in me.edges], int).reshape(-1, 2)
    if select is not None:                                  # keep only the selected vertices, renumbered
        keep = select(V)
        E = E[keep[E[:, 0]] & keep[E[:, 1]]]
        idx = np.full(len(V), -1)
        idx[keep] = np.arange(int(keep.sum()))
        V, E = V[keep], idx[E]
    return V, E
