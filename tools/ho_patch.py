"""An embroidered patch with its artwork's own outline, laid on a surface (Hello Owlie's mascot).

The outline is the artwork's alpha, read as a smooth field and cut cell by cell (each cell clipped where the field
crosses a half), so the edge is the drawing's edge and not a staircase. The patch is seen square-on along `ray`: a
grid in the plane across it is cast onto the surface, and every point stands `thick` proud of it, with a rim down to
the surface. Run inside Blender (the image is read with bpy).
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import meshlib as ml

MM = 0.001


def read_alpha(path, cells=160):
    img = bpy.data.images.load(str(path))
    iw, ih = img.size
    alpha = np.array(img.pixels[:], dtype=np.float32).reshape(ih, iw, 4)[::-1, :, 3]      # row 0 at the top
    ys, xs = np.where(alpha > 0.5)
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    alpha = alpha[box[1]:box[3], box[0]:box[2]]
    k = max(1, alpha.shape[1] // cells)
    small = alpha[:alpha.shape[0] // k * k, :alpha.shape[1] // k * k].reshape(alpha.shape[0] // k, k, alpha.shape[1] // k, k).mean((1, 3))
    # The alpha is nearly on or off, and a cut through such a field lands half way along every cell edge: a staircase.
    # Blurred over about three cells it becomes a slope, and the half-level line through it is the outline.
    for _ in range(10):
        pad = np.pad(small, 1, mode="constant")
        small = (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:] + pad[1:-1, 1:-1] * 2) / 6
    return small, box


def patch(art, bvh, centre, right, up, out, width_mm, thick_mm, tag=50, rim_tag=51, cell_mm=2.5, reach=0.6):
    """The patch as a Part. centre: a point in front of the surface; right, up: the picture's axes (unit vectors); the
    surface is found from `reach` metres along `out` (toward the viewer), looking back. In the mirror-handed workbench
    a picture seen from the front has right = +x and out = +y.
    Returns (part, height_mm, crop box of the artwork in pixels)."""
    alpha, box = read_alpha(art)
    height_mm = width_mm * alpha.shape[0] / alpha.shape[1]

    def inside(u, v):
        if not (0 <= u <= 1 and 0 <= v <= 1):
            return -0.5
        fx, fy = u * (alpha.shape[1] - 1), v * (alpha.shape[0] - 1)
        x0, y0 = min(int(fx), alpha.shape[1] - 2), min(int(fy), alpha.shape[0] - 2)
        ax, ay = fx - x0, fy - y0
        a = alpha[y0, x0] * (1 - ax) * (1 - ay) + alpha[y0, x0 + 1] * ax * (1 - ay) + alpha[y0 + 1, x0] * (1 - ax) * ay + alpha[y0 + 1, x0 + 1] * ax * ay
        return float(a) - 0.5

    nx, nz = int(math.ceil(width_mm / cell_mm)) + 2, int(math.ceil(height_mm / cell_mm)) + 2
    gx = [-width_mm / 2 - cell_mm + i * (width_mm + 2 * cell_mm) / nx for i in range(nx + 1)]       # mm across
    gz = [height_mm / 2 + cell_mm - j * (height_mm + 2 * cell_mm) / nz for j in range(nz + 1)]     # mm up
    val = [[inside(gx[i] / width_mm + 0.5, 0.5 - gz[j] / height_mm) for i in range(nx + 1)] for j in range(nz + 1)]

    def on_surface(a, b):
        hit = bvh.ray_cast(centre + right * (a * MM) + up * (b * MM) + out * reach, -out, 2 * reach)
        return hit[0], hit[1]

    pts, polys = {}, []

    def pv(a, b):
        k = (round(a, 4), round(b, 4))
        pts.setdefault(k, (a, b))
        return k

    for j in range(nz):
        for i in range(nx):
            cellc = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            vals = [val[b][a] for a, b in cellc]
            if max(vals) < 0:
                continue
            poly = []
            for k in range(4):
                (a0, b0), (a1, b1) = cellc[k], cellc[(k + 1) % 4]
                s0, s1 = vals[k], vals[(k + 1) % 4]
                if s0 >= 0:
                    poly.append(pv(gx[a0], gz[b0]))
                if (s0 >= 0) != (s1 >= 0):
                    t = s0 / (s0 - s1)
                    poly.append(pv(gx[a0] + (gx[a1] - gx[a0]) * t, gz[b0] + (gz[b1] - gz[b0]) * t))
            poly = [q for n, q in enumerate(poly) if q != poly[n - 1]]
            if len(poly) >= 3:
                polys.append(poly)
    part = ml.Part()
    topi, boti, base = {}, {}, {}
    for k, (a, b) in pts.items():
        p0, n0 = on_surface(a, b)
        if n0.dot(out) < 0:
            n0 = -n0
        base[k] = (p0, n0)
        topi[k] = len(part.verts)
        part.verts.append(p0 + n0 * (thick_mm * MM))
    edges = {}
    for poly in polys:
        ids = [topi[k] for k in poly]
        pa, pb, pc = (part.verts[v] for v in ids[:3])
        if (pb - pa).cross(pc - pa).dot(out) < 0:
            ids, poly = ids[::-1], poly[::-1]
        for piece in ([ids] if len(ids) <= 4 else [ids[:4]] + [[ids[0], ids[m], ids[m + 1]] for m in range(3, len(ids) - 1)]):
            part.faces.append(tuple(piece))
            part.tags.append(tag)
        for a, b in zip(poly, poly[1:] + poly[:1]):
            edges[(a, b)] = 1
    for (a, b) in list(edges):
        if (b, a) in edges:
            continue
        for k in (a, b):
            if k not in boti:
                p0, n0 = base[k]
                boti[k] = len(part.verts)
                part.verts.append(p0 + n0 * (0.25 * MM))
        part.faces.append((topi[b], topi[a], boti[a], boti[b]))
        part.tags.append(rim_tag)
    return part, height_mm, box
