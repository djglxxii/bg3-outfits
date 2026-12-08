"""Hello Owlie MD jacket on Body Type 2 (stage D, 2026-12-08): Body Type 1's texture layout given to Body Type 2's jacket
through the pattern, so one set of maps serves both bodies.

Body Type 2's jacket is the same pattern draped again (tools/hello_owlie_md_jacket.py body=m), so its triangles are new
(MD meshes each piece at its graded size) and the UV stage's own unwrap and pack would make a new atlas. But every point
of either jacket has a place on its pattern piece: MD writes it with the drape (one texture vertex per vertex, the
piece's flat pattern). So:
- each loop of each jacket gets its pattern point: the closest point on its own MD piece in its own drape OBJ (the game
  mesh was lifted, thickened and lined after the drape; the lining lies about 5 mm under its piece), interpolated;
- Body Type 2's pattern points are brought into Body Type 1's frame per piece: MD imported each piece at the area it was
  placed at, so the two drapes' pattern coordinates differ by a scale and an offset (fitted on the pieces' own
  triangles: area and centroid), the grade undone;
- a Body Type 2 face of the outside (100) or the lining (101) takes the affine map (pattern -> UV) of the Body Type 1
  face of the same piece and layer that holds its centre in the pattern, and applies it to each of its corners. Body
  Type 1's islands are whole pattern pieces, so the map is the same across an island and each face lands inside it;
- a rim face (102: the cut edge's thickness) takes the UVs of the nearest Body Type 1 rim face of the same piece, corner
  by corner (pattern point and depth): the rim is a narrow strip whose pattern triangle is flat;
- the mascot patch is the same art at the same size on the same grid: its UVs are copied vertex for vertex when the two
  patches have the same topology.

Then Body Type 1's jacket objects leave the workbench's HO_Jacket collection (kept hidden as bt1_HO_*), and HOM_* become
HO_*, so the outfit's own stages (skin, export) run on them unchanged.

  blender.cmd --background reference/game/workbench/hello-owlie-m.blend --python-exit-code 1
      --python tools/hello_owlie_jacket_uv_transfer.py -- --bt1-obj=reference/game/hello-owlie/md-jacket/drape-xd-600.obj
      --bt2-obj=reference/game/hello-owlie/md-jacket-m/drape-m1-600.obj [--save]
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import mdlib  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
BT1_OBJ = ROOT / OPT.get("bt1-obj", "reference/game/hello-owlie/md-jacket/drape-xd-600.obj")
BT2_OBJ = ROOT / OPT.get("bt2-obj", "reference/game/hello-owlie/md-jacket-m/drape-m1-600.obj")
REPORT = ROOT / "projects/hello-owlie-jacket/review/body-type-m/uv-transfer.json"
report = {}


def pattern_field(path):
    """Per MD piece name: (BVH of its 3D triangles, triangles, pattern UV per vertex)."""
    V, pieces, UV = mdlib.read_obj(path, uv=True)
    out = {}
    for name, faces in pieces:
        tris = [(f[0], f[k], f[k + 1]) for f in faces for k in range(1, len(f) - 1)]
        bvh = BVHTree.FromPolygons([Vector(p) for p in V], tris, all_triangles=True)
        out[name] = (bvh, np.array(tris), V, UV)
    return out


SIZE = {}


def pattern_point(field, name, p, ref=None):
    """The pattern point under p on piece `name`, and how far p is from the piece. With ref (a pattern point): the
    nearest triangle among those within 20 mm of the nearest whose pattern centre lies within a quarter of the piece's
    size of ref. A sleeve or cuff is sewn to itself along its underarm: a face on that seam has corners whose nearest
    point lies on either edge of the flat piece, and read so, its pattern triangle spans the whole sleeve (259 faces
    turned over in the first transfer, 2026-12-08)."""
    bvh, tris, V, UV = field[name]
    loc, _, i, d = bvh.find_nearest(Vector(p))
    if ref is not None:
        cen = lambda k: UV[tris[k]].mean(0)
        if np.linalg.norm(cen(i) - ref) > 0.25 * SIZE[id(field), name]:
            near = [h for h in bvh.find_nearest_range(Vector(p), d + 0.02)
                    if np.linalg.norm(cen(h[2]) - ref) <= 0.25 * SIZE[id(field), name]]
            if near:
                loc, _, i, d = min(near, key=lambda h: h[3])
    a, b, c = (V[j] for j in tris[i])
    loc = np.array(loc)
    v0, v1, v2 = b - a, c - a, loc - a
    d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
    den = d00 * d11 - d01 * d01
    w1 = (d11 * d20 - d01 * d21) / den
    w2 = (d00 * d21 - d01 * d20) / den
    w0 = 1 - w1 - w2
    ua, ub, uc = (UV[j] for j in tris[i])
    return w0 * ua + w1 * ub + w2 * uc, d


def piece_frame(field, name):
    """Area and area-weighted centroid of a piece in pattern space."""
    _, tris, _, UV = field[name]
    a, b, c = UV[tris[:, 0]], UV[tris[:, 1]], UV[tris[:, 2]]
    ar = 0.5 * np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    return ar.sum(), ((a + b + c) / 3 * ar[:, None]).sum(0) / ar.sum()


def loops_of(o, field, names, map_to=None):
    """Per face: (piece name, tag, [(pattern point, depth)] per corner, [loop indices])."""
    me = o.data
    mw = np.array(o.matrix_world)
    co = np.array([v.co[:] for v in me.vertices]) @ mw[:3, :3].T + mw[:3, 3]
    piece = me.attributes["HO_MDPiece"].data
    tag = me.attributes["HO_Region"].data
    out = []
    for f in me.polygons:
        nm = names[piece[f.index].value]
        if (id(field), nm) not in SIZE:
            SIZE[id(field), nm] = float(np.sqrt(piece_frame(field, nm)[0]))
        ref, _ = pattern_point(field, nm, co[[me.loops[li].vertex_index for li in f.loop_indices]].mean(0))
        pts = []
        for li in f.loop_indices:
            q, d = pattern_point(field, nm, co[me.loops[li].vertex_index], ref)
            if map_to is not None:
                q = map_to[nm](q)
            pts.append((q, d))
        out.append((nm, tag[f.index].value, pts, list(f.loop_indices)))
    return out


F1, F2 = pattern_field(BT1_OBJ), pattern_field(BT2_OBJ)
src = bpy.data.objects["HO_Jacket"]
dst = bpy.data.objects["HOM_Jacket"]
assert src.get("md_source") == BT1_OBJ.name, (src.get("md_source"), BT1_OBJ.name)
assert dst.get("md_source") == BT2_OBJ.name, (dst.get("md_source"), BT2_OBJ.name)
n1, n2 = json.loads(src["md_pieces"]), json.loads(dst["md_pieces"])
# Body Type 1's jacket was welded by an older reader that kept the group name's last word ("Band" for "Hem Band")
n1 = [nm if nm in F1 else next(k for k in F1 if k.split()[-1] == nm) for nm in n1]
assert n1 == n2, (n1, n2)

# Body Type 2's pattern frame -> Body Type 1's, per piece: a scale (the import's area) and an offset
to1, frames = {}, {}
for nm in n2:
    a1, c1 = piece_frame(F1, nm)
    a2, c2 = piece_frame(F2, nm)
    s = float(np.sqrt(a1 / a2))
    to1[nm] = (lambda q, s=s, c1=c1, c2=c2: c1 + (q - c2) * s)
    # the fit's check: Body Type 2's pattern vertices, brought over, against Body Type 1's piece (distance to its
    # nearest pattern vertex, in pattern units relative to the piece's size)
    _, tris2, _, UV2 = F2[nm]
    _, tris1, _, UV1 = F1[nm]
    used2 = UV2[np.unique(tris2)]
    used1 = UV1[np.unique(tris1)]
    moved = c1 + (used2 - c2) * s
    dmin = np.array([np.min(np.linalg.norm(used1 - q, axis=1)) for q in moved])
    size = np.sqrt(a1)
    frames[nm] = dict(scale=round(s, 4), offset_vs_size=round(float(np.linalg.norm(c1 - c2) / size), 3),
                      nearest_vertex_p95=round(float(np.percentile(dmin, 95) / size), 4),
                      nearest_vertex_max=round(float(dmin.max() / size), 4))
report["pattern_frames"] = frames

L1 = loops_of(src, F1, n1)
uv1 = src.data.uv_layers.active
report["uv_layer"] = uv1.name
U1 = np.array([d.uv[:] for d in uv1.data])


def cut_lines(o, L, U, tag=100):
    """Body Type 1's cuts inside a piece's outside: edges between two faces of the same piece and tag whose UVs differ
    at a shared vertex (the UV stage's slits, opened so a piece lies flat), as segments in the pattern, per piece."""
    me = o.data
    at = {}                                      # (face, vertex) -> (pattern point, uv)
    for fi, (nm, t, pts, lis) in enumerate(L):
        for (q, _), li in zip(pts, lis):
            at[fi, me.loops[li].vertex_index] = (q, U[li])
    faces_of = {}
    for f in me.polygons:
        for k in range(len(f.vertices)):
            a, b = f.vertices[k], f.vertices[(k + 1) % len(f.vertices)]
            faces_of.setdefault((min(a, b), max(a, b)), []).append(f.index)
    segs = {}
    for (a, b), fs in faces_of.items():
        if len(fs) != 2:
            continue
        f, g = fs
        if L[f][1] != tag or L[g][1] != tag or L[f][0] != L[g][0]:
            continue
        if max(np.linalg.norm(at[f, v][1] - at[g, v][1]) for v in (a, b)) > 1e-5:
            segs.setdefault(L[f][0], []).append((at[f, a][0], at[f, b][0]))
    return segs


def seg_cross(p1, p2, q1, q2):
    """Where segment p1-p2 crosses q1-q2: t along p (0..1), or None."""
    d1, d2 = p2 - p1, q2 - q1
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-14:
        return None
    w = q1 - p1
    t = (w[0] * d2[1] - w[1] * d2[0]) / den
    u = (w[0] * d1[1] - w[1] * d1[0]) / den
    return t if (0 < t < 1 and 0 <= u <= 1) else None


def knife(o, L, segs, tag=100):
    """Cut the outside of Body Type 2's jacket along Body Type 1's slits, so no face lies across one (a face over a
    slit takes one side's map and its far corners fall in the gap: the back's hearts clipped along it, 2026-12-08). Each
    edge of an outside face that crosses a slit in the pattern is split where it crosses; a face with two such points
    is split between them."""
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    cut = {}                                     # edge index -> (t from its first vertex)
    for fi, (nm, t, pts, lis) in enumerate(L):
        if t != tag or nm not in segs:
            continue
        f = bm.faces[fi]
        P = {lp.vert.index: q for lp, (q, _) in zip(f.loops, pts)}
        S = segs[nm]
        for e in f.edges:
            if e.index in cut:
                continue
            a, b = e.verts
            pa, pb = P[a.index], P[b.index]
            lo, hi = np.minimum(pa, pb), np.maximum(pa, pb)
            for q1, q2 in S:
                if (np.minimum(q1, q2) > hi).any() or (np.maximum(q1, q2) < lo).any():
                    continue
                tt = seg_cross(pa, pb, q1, q2)
                if tt is not None and 0.02 < tt < 0.98:
                    cut[e.index] = (a.index, tt)
                    break
    new_of_face = {}
    edges = [bm.edges[i] for i in cut]
    made = 0
    for e in edges:
        a_i, tt = cut[e.index]
        a = e.verts[0] if e.verts[0].index == a_i else e.verts[1]
        faces = list(e.link_faces)
        ne, nv = bmesh.utils.edge_split(e, a, tt)
        made += 1
        for f in faces:
            new_of_face.setdefault(f, []).append(nv)
    split = 0
    for f, vs in new_of_face.items():
        if len(vs) == 2 and f.is_valid:
            try:
                bmesh.utils.face_split(f, vs[0], vs[1])
                split += 1
            except ValueError:
                pass
    bm.to_mesh(me)
    bm.free()
    me.update()
    return dict(edges_cut=made, faces_split=split, slit_segments={k: len(v) for k, v in segs.items()})


SEGS = cut_lines(src, L1, U1)
L2 = loops_of(dst, F2, n2, map_to=to1)
report["knife"] = knife(dst, L2, SEGS)
L2 = loops_of(dst, F2, n2, map_to=to1)
for l_ in list(dst.data.uv_layers):
    dst.data.uv_layers.remove(l_)
uv2 = dst.data.uv_layers.new(name=uv1.name)
U2 = np.zeros((len(dst.data.loops), 2))

# Body Type 1's faces per (piece, tag): centres, and an affine map pattern -> UV each (least squares on its corners)
groups = {}
for fi, (nm, t, pts, lis) in enumerate(L1):
    P = np.array([q for q, _ in pts])
    U = U1[lis]
    A = np.c_[P, np.ones(len(P))]
    M, *_ = np.linalg.lstsq(A, U, rcond=None)
    g = groups.setdefault((nm, t), dict(c=[], M=[], P=[], D=[], U=[]))
    g["c"].append(P.mean(0))
    g["M"].append(M)
    g["P"].append(P)
    g["D"].append(np.array([d for _, d in pts]))
    g["U"].append(U)
for g in groups.values():
    g["c"] = np.array(g["c"])


def inside(P, q):
    """Is q inside polygon P (2D, any winding)? Even-odd."""
    x, y = q
    c = False
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


CUT_UV = 8.0 / 4096        # [mine] a corner this far (8 texels) from its face's own map lies across a cut
CUT_NEAR = 60.0 / 4096     # [mine] faces on the same side of the cut: their UV centre within 60 texels of the face's


def closest_in_polygon(P, q):
    """The point of polygon P (2D) nearest q: q itself when inside, else the nearest point of its edges."""
    if inside(P, q):
        return q
    best = None
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        t = np.clip((q - a) @ (b - a) / max((b - a) @ (b - a), 1e-30), 0, 1)
        r = a + t * (b - a)
        if best is None or np.linalg.norm(r - q) < np.linalg.norm(best - q):
            best = r
    return best


stats = dict(faces=len(L2), held=0, nearest=0, rim=0, missing_group=0)
METHOD = {}
for fi2, (nm, t, pts, lis) in enumerate(L2):
    g = groups.get((nm, t))
    if g is None:
        stats["missing_group"] += 1
        continue
    P = np.array([q for q, _ in pts])
    if t == 102:
        # the rim: the nearest Body Type 1 rim face, corner by corner (pattern point, then depth off the piece)
        # read in the rim's own two directions: along the cut edge (the corners' main direction in the pattern) and
        # depth off the piece; an affine map (along, depth) -> UV from the Body Type 1 face, applied to each corner.
        # Copying corner to corner by nearest point turned 54 of the hem band's rim triangles over (2026-12-08)
        j = int(np.argmin(np.linalg.norm(g["c"] - P.mean(0), axis=1)))
        Pj, Dj, Uj = g["P"][j], g["D"][j], g["U"][j]
        c0 = Pj.mean(0)
        _, _, vt = np.linalg.svd(Pj - c0)
        e = vt[0]
        A = np.c_[(Pj - c0) @ e, Dj, np.ones(len(Pj))]
        if np.linalg.matrix_rank(A) == 3:
            M, *_ = np.linalg.lstsq(A, Uj, rcond=None)
            sd = (P - c0) @ e
            uv_ = np.c_[sd, [d for _, d in pts], np.ones(len(P))] @ M
            # the face runs the other way along the edge from Body Type 1's (its corners in the opposite order round
            # it): read along the edge the other way, so its UVs keep the face's winding
            area = 0.5 * sum(uv_[k - 1][0] * uv_[k][1] - uv_[k][0] * uv_[k - 1][1] for k in range(len(uv_)))
            if area < 0:
                uv_ = np.c_[-sd, [d for _, d in pts], np.ones(len(P))] @ M
                stats["rim_reversed"] = stats.get("rim_reversed", 0) + 1
            U2[lis] = uv_
        else:
            size = max(1e-9, float(np.ptp(Pj, axis=0).max()))
            for li, (q, d) in zip(lis, pts):
                cost = np.linalg.norm(Pj - q, axis=1) / size + np.abs(Dj - d) / 0.002
                U2[li] = Uj[int(np.argmin(cost))]
        stats["rim"] += 1
        METHOD[fi2] = "rim"
        continue
    qc = P.mean(0)
    order = np.argsort(np.linalg.norm(g["c"] - qc, axis=1))[:12]
    j = next((int(k) for k in order if inside(g["P"][k], qc)), None)
    if j is None:
        j = int(order[0])
        stats["nearest"] += 1
        METHOD[fi2] = "nearest"
    else:
        stats["held"] += 1
        METHOD[fi2] = "held"
    U2[lis] = np.c_[P, np.ones(len(P))] @ g["M"][j]
    # A corner across a cut: Body Type 1's islands have cuts inside a piece (the back's outside a slit opened so it
    # lies flat, the lining many), and a Body Type 2 face over one takes one side's map, so its corners across the cut
    # land in the gap between the sides and sample the map's margin (white flecks along the back's slit, 2026-12-08).
    # Each corner is read by the Body Type 1 face holding its own pattern point; where that puts it far from the face's
    # own map (CUT_UV), the corner is held at the edge of the face's side instead: its pattern point brought to the
    # nearest point of a Body Type 1 face on that side (UV centre within CUT_NEAR of the face's), that face's map.
    side_uv = U2[lis].mean(0)
    for k, (li, q) in enumerate(zip(lis, P)):
        near_k = np.argsort(np.linalg.norm(g["c"] - q, axis=1))[:12]
        jk = next((int(m) for m in near_k if inside(g["P"][m], q)), None)
        if jk is None or jk == j:
            continue
        own = np.r_[q, 1.0] @ g["M"][jk]
        if np.linalg.norm(own - U2[li]) <= CUT_UV:
            continue
        stats["across_cut"] = stats.get("across_cut", 0) + 1
        ck = f"across_cut {t} {nm}"
        stats[ck] = stats.get(ck, 0) + 1
        cand = [int(m) for m in np.argsort(np.linalg.norm(g["c"] - q, axis=1))[:40]
                if np.linalg.norm(g["U"][m].mean(0) - side_uv) < CUT_NEAR]
        best = None
        for m in cand:
            qq = closest_in_polygon(g["P"][m], q)
            dd = np.linalg.norm(qq - q)
            if best is None or dd < best[0]:
                best = (dd, m, qq)
        if best is not None:
            U2[li] = np.r_[best[2], 1.0] @ g["M"][best[1]]
# one UV per corner where the faces round a vertex agree: each face took its own Body Type 1 face's map, so faces
# meeting at a vertex inside an island differ by a fraction of a texel, and the export would split the mesh at every
# such corner. Per vertex, the loops' UVs within WELD_UV of each other become their mean; an island's edge stays split
WELD_UV = 4.0 / 4096     # [mine] four texels of the 4K map; Body Type 1's islands lie 24 px apart at least (the pack's margin)
by_vert = {}
for li, lp in enumerate(dst.data.loops):
    by_vert.setdefault(lp.vertex_index, []).append(li)
welded = 0
for v, ls in by_vert.items():
    left = list(ls)
    while left:
        a = left[0]
        grp = [l_ for l_ in left if np.linalg.norm(U2[l_] - U2[a]) < WELD_UV]
        if len(grp) > 1:
            U2[grp] = U2[grp].mean(0)
            welded += len(grp)
        left = [l_ for l_ in left if l_ not in grp]


# unfold (stage E, 2026-12-08): the export refuses triangles folded in UV space (23 after triangulation). Body Type 1 has
# none, so every triangle wound against its island is a fold. They are slivers and corners the weld left apart (one
# face's corner a few texels off its neighbours'), at the self-sewn seams, the knife's slits and the hem band's and
# collar's rims. Their corners already agree with their neighbours': the fold is the triangle's own (a corner across
# the far edge). Per folded face, each corner's UV in that island (the loops of its vertex sharing that UV) moves to the
# mean of its island neighbours' UVs (the other corners of the faces round it there); rounds until none is folded.
# (Moving only vertices with one UV left 28 of 31: the folded faces' vertices all lie on split UVs; snapping corners to
# their neighbours moved 3.)


def signed_uv_tris(o, U):
    me = o.data
    me.calc_loop_triangles()
    return [(tr, ((U[tr.loops[1]] - U[tr.loops[0]])[0] * (U[tr.loops[2]] - U[tr.loops[0]])[1]
                  - (U[tr.loops[1]] - U[tr.loops[0]])[1] * (U[tr.loops[2]] - U[tr.loops[0]])[0])) for tr in me.loop_triangles]


face_of_loop = np.zeros(len(dst.data.loops), dtype=int)
for poly in dst.data.polygons:
    face_of_loop[poly.loop_start:poly.loop_start + poly.loop_total] = poly.index
unfold = dict(rounds=0, moved=0, before=sum(1 for _, s_ in signed_uv_tris(dst, U2) if s_ < 0))
for r_ in range(10):
    bad_faces = {tr.polygon_index for tr, s_ in signed_uv_tris(dst, U2) if s_ < 0}
    if not bad_faces:
        break
    unfold["rounds"] = r_ + 1
    for f_ in bad_faces:
        poly = dst.data.polygons[f_]
        for li in range(poly.loop_start, poly.loop_start + poly.loop_total):
            v_ = dst.data.loops[li].vertex_index
            grp = [l_ for l_ in by_vert[v_] if np.abs(U2[l_] - U2[li]).max() < 1e-7]
            ring = []
            for l_ in grp:
                pf = dst.data.polygons[face_of_loop[l_]]
                ring += [U2[m_] for m_ in range(pf.loop_start, pf.loop_start + pf.loop_total)
                         if dst.data.loops[m_].vertex_index != v_]
            U2[grp] = np.mean(ring, axis=0)
            unfold["moved"] += 1
# what is left (folds the smoothing cannot open, 19 of 31 in drape m1 D5) is given its own tiny UV triangle at its
# centroid, wound the right way, its corners split from the neighbours': it shows the one texel's colour there
left_ = {tr.polygon_index for tr, s_ in signed_uv_tris(dst, U2) if s_ < 1e-9}     # and those flat to a hair's width: the export reads their sign
# and n-gons concave in UV space: the export splits them its own way, which can fold one (1 left in D5u)
for poly in dst.data.polygons:
    if poly.loop_total > 3:
        q_ = U2[poly.loop_start:poly.loop_start + poly.loop_total]
        e_ = np.roll(q_, -1, axis=0) - q_
        if (e_[:, 0] * np.roll(e_, -1, axis=0)[:, 1] - e_[:, 1] * np.roll(e_, -1, axis=0)[:, 0] < 0).any():
            left_.add(poly.index)
for f_ in left_:
    poly = dst.data.polygons[f_]
    ls_ = list(range(poly.loop_start, poly.loop_start + poly.loop_total))
    c_ = U2[ls_].mean(0)
    for k_, li in enumerate(ls_):
        ang = 2 * np.pi * k_ / len(ls_)
        U2[li] = c_ + (1.0 / 4096) * np.array([np.cos(ang), np.sin(ang)])
unfold["collapsed_faces"] = len(left_)
unfold["after"] = sum(1 for _, s_ in signed_uv_tris(dst, U2) if s_ < 0)
report["uv_unfold"] = unfold


def uv_vertices(o, U):
    """Distinct (vertex, UV) pairs: the vertices the export makes."""
    return len({(lp.vertex_index, round(U[li][0], 6), round(U[li][1], 6)) for li, lp in enumerate(o.data.loops)})


report["export_vertices"] = dict(bt1=uv_vertices(src, U1), bt1_mesh=len(src.data.vertices),
                                 bt2=uv_vertices(dst, U2), bt2_mesh=len(dst.data.vertices), loops_welded=welded)
uv2.data.foreach_set("uv", U2.ravel())
report["faces"] = stats


def density(o, U):
    """Per face: UV area / 3D area (texels per m^2 up to the map size)."""
    me = o.data
    me.calc_loop_triangles()
    mw = np.array(o.matrix_world)
    co = np.array([v.co[:] for v in me.vertices]) @ mw[:3, :3].T + mw[:3, 3]
    r, flipped = [], 0
    tag = me.attributes["HO_Region"].data
    global FLIP_BY
    FLIP_BY = {}
    for tr in me.loop_triangles:
        a, b, c = (co[i] for i in tr.vertices)
        A3 = np.linalg.norm(np.cross(b - a, c - a)) / 2
        ua, ub, uc = (U[i] for i in tr.loops)
        s = ((ub - ua)[0] * (uc - ua)[1] - (ub - ua)[1] * (uc - ua)[0]) / 2
        r.append(abs(s) / max(A3, 1e-12))
        flipped += s < 0
        if s < 0:
            k = (tag[tr.polygon_index].value, METHOD.get(tr.polygon_index, "?") if o == dst else "bt1", L2[tr.polygon_index][0] if o == dst else "")
            FLIP_BY[str(k)] = FLIP_BY.get(str(k), 0) + 1
    r = np.array(r)
    return r, flipped


d1, f1 = density(src, U1)
d2, f2 = density(dst, U2)
report["flipped_by_tag_method"] = FLIP_BY
med = float(np.median(d1))
report["density_vs_bt1_median"] = dict(bt1=[round(float(np.percentile(d1 / med, k)), 3) for k in (1, 5, 50, 95, 99)],
                                       bt2=[round(float(np.percentile(d2 / med, k)), 3) for k in (1, 5, 50, 95, 99)],
                                       note="UV area per 3D area, as a share of Body Type 1's median; percentiles 1/5/50/95/99")
report["uv_winding_flipped_tris"] = dict(bt1=int(f1), bt2=int(f2), of=[len(d1), len(d2)])
report["uv_outside_0_1"] = int(((U2 < 0) | (U2 > 1)).any(1).sum())

# the mascot patch: the same art on the same grid, scaled on Body Type 2 to cover the maps' silhouette under it
# (create_hello_owlie_jacket_mdtest.py --mascot-w): each face matched to Body Type 1's by its place on the patch (x and z
# over the patch's own width and height, its tag: face or rim), each corner to that face's corner at the same place
ms, md_ = bpy.data.objects["HO_JacketMascot"], bpy.data.objects["HOM_JacketMascot"]


def patch_frame(o, cloth):
    me = o.data
    mw = np.array(o.matrix_world)
    co = np.array([v.co[:] for v in me.vertices]) @ mw[:3, :3].T + mw[:3, 3]
    lo, hi = co.min(0), co.max(0)
    n = (co - (lo + hi) / 2) / np.maximum(hi - lo, 1e-9)
    # across (x) and up (z) over the patch's size; the third coordinate its height off the jacket's cloth (0 at its foot,
    # 1.8 mm at its face), weighted small: the back's curve (tens of mm in y) must not count
    cv = np.array([v.co[:] for v in cloth.data.vertices]) @ np.array(cloth.matrix_world)[:3, :3].T + np.array(cloth.matrix_world)[:3, 3]
    ct = BVHTree.FromPolygons([Vector(q) for q in cv], [tuple(f.vertices) for f in cloth.data.polygons])
    n[:, 1] = [0.02 * ct.find_nearest(Vector(q))[3] / 0.0018 for q in co]
    tg = me.attributes["HO_Region"].data
    return n, [(tg[f.index].value, n[list(f.vertices)].mean(0), list(f.loop_indices), list(f.vertices)) for f in me.polygons]


n1_, faces1 = patch_frame(ms, src)
n2_, faces2 = patch_frame(md_, dst)
same = len(faces1) == len(faces2)
report["mascot_faces"] = [len(faces1), len(faces2)]
mu1 = np.array([d.uv[:] for d in ms.data.uv_layers.active.data])
c1 = {t: (np.array([f[1] for f in faces1 if f[0] == t]), [f for f in faces1 if f[0] == t]) for t in {f[0] for f in faces1}}
mU = np.zeros((len(md_.data.loops), 2))
worst = 0.0
for t, c, lis, vs in faces2:
    cs, fl = c1[t]
    k = int(np.argmin(np.linalg.norm(cs - c, axis=1)))
    worst = max(worst, float(np.linalg.norm(cs[k] - c)))
    _, _, lis1, vs1 = fl[k]
    for li, v in zip(lis, vs):
        m = int(np.argmin(np.linalg.norm(n1_[vs1] - n2_[v], axis=1)))
        mU[li] = mu1[lis1[m]]
report["mascot_match_worst"] = round(worst, 4)
for l_ in list(md_.data.uv_layers):
    md_.data.uv_layers.remove(l_)
mu = md_.data.uv_layers.new(name=ms.data.uv_layers.active.name)
mu.data.foreach_set("uv", mU.ravel())

# quads the knife left with three corners in a line (8 in D5u): Blender's own split of them makes a zero-area triangle,
# which the export refuses. Each is split here along the diagonal whose smaller triangle is larger (stage E, 2026-12-08)
import bmesh  # noqa: E402
bm_ = bmesh.new()
bm_.from_mesh(dst.data)
split_ = 0
for f_ in list(bm_.faces):
    if len(f_.verts) != 4:
        continue
    v_ = [v.co.copy() for v in f_.verts]
    tri = lambda a, b, c: ((b - a).cross(c - a)).length / 2
    d02 = min(tri(v_[0], v_[1], v_[2]), tri(v_[0], v_[2], v_[3]))
    d13 = min(tri(v_[1], v_[2], v_[3]), tri(v_[1], v_[3], v_[0]))
    if min(d02, d13) >= 1e-9:
        continue
    a_, b_ = (f_.verts[0], f_.verts[2]) if d02 >= d13 else (f_.verts[1], f_.verts[3])
    bmesh.utils.face_split(f_, a_, b_)
    split_ += 1
loose_ = [v for v in bm_.verts if not v.link_faces]       # the knife's leftovers (2,314 in D5u): no face, no use
report["loose_vertices_removed"] = len(loose_)
bmesh.ops.delete(bm_, geom=loose_, context="VERTS")
bm_.to_mesh(dst.data)
bm_.free()
report["quads_split_by_diagonal"] = split_
# faces whose UVs lie in a line (the slivers' own corners; the patch's rim, 8) get the 1-texel triangle too: the export
# refuses a face under 1e-9 of UV area
thin_ = 0
for poly, uvl_ in [(p_, o_.data.uv_layers[0].data) for o_ in (dst, md_) for p_ in o_.data.polygons]:
    q_ = np.array([uvl_[li].uv[:] for li in range(poly.loop_start, poly.loop_start + poly.loop_total)])
    area_ = 0.5 * abs(np.dot(q_[:, 0], np.roll(q_[:, 1], -1)) - np.dot(q_[:, 1], np.roll(q_[:, 0], -1)))
    if area_ < 2e-9:
        c_ = q_.mean(0)
        for k_, li in enumerate(range(poly.loop_start, poly.loop_start + poly.loop_total)):
            ang = 2 * np.pi * k_ / poly.loop_total
            uvl_[li].uv = tuple(c_ + (1.0 / 4096) * np.array([np.cos(ang), np.sin(ang)]))
        thin_ += 1
report["uv_thin_faces_opened"] = thin_

# swap: Body Type 1's jacket out (hidden, kept), Body Type 2's in under the outfit's names
coll = bpy.data.collections["HO_Jacket"]
keep = bpy.data.collections.get("bt1_HO_Jacket") or bpy.data.collections.new("bt1_HO_Jacket")
if keep.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(keep)
for o in list(coll.objects):
    coll.objects.unlink(o)
    keep.objects.link(o)
    o.name = "bt1_" + o.name
keep.hide_render = True
bpy.context.view_layer.layer_collection.children["bt1_HO_Jacket"].exclude = True
for o in (dst, md_):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)
    o.name = "HO_" + o.name[len("HOM_"):]
    o.data.name = o.name
    o.data.materials.clear()
    o.data.materials.append(bpy.data.materials["HO_Jacket"])
old = bpy.data.collections.get("HOM_Jacket")
if old is not None and not old.objects:
    bpy.data.collections.remove(old)
report["objects"] = [o.name for o in coll.objects]
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {json.dumps(v)[:600]}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
