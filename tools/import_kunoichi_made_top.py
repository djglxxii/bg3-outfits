"""Kunoichi top, made to measure (fourth start, 2026-12-04): the Marvelous Designer drape of the drafted pattern
(tools/kunoichi_md_pattern.py, kunoichi_md_made.py place) brought into the workbench with real thickness.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/import_kunoichi_made_top.py -- [obj=reference/game/kunoichi/md-made/drape-a-600.obj] [--save]
      [render=<folder>] [--tag-only  (only write KN_Piece and KN_Side on the workbench's KN_Top and KN_TopBands, keeping
      their weights: the build is deterministic, so the faces are the same, checked by count and position)]

- KN_Top: the two panels (tag 1), welded where MD sewed them (each side dart, the straps' ends at the nape), a sheet
  T_PANEL thick with a rounded lip on every edge (meshlib.thick_sheet).
- KN_TopBands: the two neckline bands with their collars, the two hem bands and the back band (tag 3), BAND_T thick
  with a rounded lip: a binding is cloth folded on itself, so twice the panel's thickness and more.
- The wrap: her left side lies over her right. Thickness goes outward from the drape (the drape is the inner face), so
  where a piece of her left side lies nearer the right side's outer face than CLEAR, it is lifted, fading out over its
  neighbours.
- The 1.0.0.2 top (KN_Top, KN_TopBands from the h92 drape) is kept hidden in collection v2_KN_Top. The cords and the
  bow (KN_TopCords, KN_TopBow) were fitted to it and stay as they are until they are rebuilt for this top.
The user, 2026-12-04, on the drape: "that actually looks pretty good. applying proper thickness will probably help a
lot." No texturing until the user and I have discussed it (the satin reads as leather to the user).

Numbers: T_PANEL 1.5 mm, BAND_T 3 mm [mine, within the well-made dresses' 1-4 mm between layers and straps of 3.0-3.8 mm,
docs/developer-handbook.md 2026-12-04]; CLEAR 0.5 mm [mine].
"""
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
OBJ = Path(OPT.get("obj", "reference/game/kunoichi/md-made/drape-a-600.obj"))
if not OBJ.is_absolute():
    OBJ = ROOT / OBJ
COLL, MAT = "KN_Clothes", "KN_Clothes"
T_PANEL, BAND_T, LIP, CLEAR = .0015, .003, 4, .0005

PANELS = ["Panel L", "Panel R"]
BANDS = ["Band and collar L", "Band and collar R", "Hem band L", "Hem band R", "Back band"]
OVER = {"Panel L", "Band and collar L", "Hem band L"}           # her left side over her right

rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])

V, pieces = mdlib.read_obj(OBJ)
by_name = dict(pieces)
assert set(by_name) == set(PANELS + BANDS), sorted(by_name)
print(f"OUT drape {OBJ.name}: " + ", ".join(f"{n} {len(f)} faces" for n, f in pieces), flush=True)


def neighbours(part):
    nb = defaultdict(set)
    for f in part.faces:
        for k in range(len(f)):
            nb[f[k]].add(f[(k + 1) % len(f)])
            nb[f[(k + 1) % len(f)]].add(f[k])
    return nb


def turn_out(part):
    """Each connected piece wound away from the body (area-weighted), as thick_sheet needs."""
    parent = list(range(len(part.verts)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for f in part.faces:
        for i in f[1:]:
            parent[root(i)] = root(f[0])
    score = defaultdict(float)
    for f in part.faces:
        a, b, c = (part.verts[i] for i in f[:3])
        q = BT.find_nearest((a + b + c) / 3)[0]
        score[root(f[0])] += (b - a).cross(c - a).dot((a + b + c) / 3 - q)
    part.faces = [tuple(reversed(f)) if score[root(f[0])] < 0 else f for f in part.faces]


# --- one sheet, welded where MD sewed: the darts, the straps' ends, each band to its panel and to its hem band ---------
SHEET, piece_ix, NAMES, _, SEAMS = mdlib.garment(V, pieces, BT)
PIECE = [NAMES[i] for i in piece_ix]


def cut_laps(reach=.006):
    """Each band's lapped end lies on the other side's hem band at the bottom edge, sewn along it (drape d): her left
    band over her right hem band, and her right band under her left hem band (under her left panel, out of sight). Of
    two pieces lying on each other only the outer one shows, so the one beneath loses the faces it has under the other:
    no doubled layer to thicken through. Welded and thickened together, the two crossed at 160 places; unwelded and
    lifted apart, the band's end stood 13 mm off and hung below the hem. A face is under the other piece when that piece
    is within `reach` [mine: the drape's layers lie 1-4 mm apart] straight out from it, not beside it."""
    # (beneath, on top). Her right hem band is hidden under her left band, her left hem band and her left panel's
    # corner: in the drape the hem band and the corner lie on it (0.2 and 0.6 mm, median), so it is cut from under all
    # three. Cut from under the band alone, the corner was lifted 6.5 mm over it and stood out through the band as a
    # fin at the band's seam corner (1.0.0.7, "crumpled up").
    laps = (("Hem band R", ("Band and collar L", "Hem band L", "Panel L")), ("Band and collar R", ("Hem band L",)))
    drop = set()
    for under, over in laps:
        tree = BVHTree.FromPolygons(SHEET.verts, [f for f, n in zip(SHEET.faces, PIECE) if n in over])
        for k, (f, n) in enumerate(zip(SHEET.faces, PIECE)):
            if n != under:
                continue
            c = sum((SHEET.verts[i] for i in f), Vector()) / len(f)
            hit = tree.find_nearest(c, reach)
            if hit[0] is None:
                continue
            gap = abs((hit[0] - c).dot(hit[1]))
            if max(hit[3] ** 2 - gap ** 2, 0) ** .5 < .0015:
                drop.add(k)
    # tidy: the test leaves scattered faces on the cut's ragged edge, each a UV island of its own; each piece beneath
    # keeps only its largest part, and a dropped patch of fewer than KEEP faces goes back
    KEEP = 12
    edge_faces = defaultdict(list)
    for k, f in enumerate(SHEET.faces):
        for j in range(len(f)):
            edge_faces[frozenset((f[j], f[(j + 1) % len(f)]))].append(k)

    def parts(faces):
        faces, seen, out = set(faces), set(), []
        for k0 in faces:
            if k0 in seen:
                continue
            stack, comp = [k0], []
            seen.add(k0)
            while stack:
                k = stack.pop()
                comp.append(k)
                f = SHEET.faces[k]
                for j in range(len(f)):
                    for m in edge_faces[frozenset((f[j], f[(j + 1) % len(f)]))]:
                        if m in faces and m not in seen:
                            seen.add(m)
                            stack.append(m)
            out.append(comp)
        return out
    for under, _ in laps:
        mine = [k for k, n in enumerate(PIECE) if n == under]
        for comp in parts([k for k in mine if k in drop]):
            if len(comp) < KEEP:
                drop.difference_update(comp)
        kept = sorted(parts([k for k in mine if k not in drop]), key=len)
        print(f"OUT laps: {under} parts left: {[len(c) for c in kept]}", flush=True)
        for comp in kept[:-1]:                              # scattered faces go; a real part stays: her right hem
            if len(comp) < 4:                               # band's tail beyond the lap at the side is one, 8 faces
                drop.update(comp)                           # (the band crosses the hem band's full height before it)
    for under, _ in laps:                                   # each piece beneath must stay a disc (V - E + F = 1)
        F_ = [SHEET.faces[k] for k, n in enumerate(PIECE) if n == under and k not in drop]
        E_ = {frozenset((f[j], f[(j + 1) % len(f)])) for f in F_ for j in range(len(f))}
        V_ = {i for f in F_ for i in f}
        print(f"OUT laps: {under} after the cut: {len(F_)} faces, V-E+F {len(V_) - len(E_) + len(F_)}", flush=True)
    counts = defaultdict(int)
    for k in drop:
        counts[PIECE[k]] += 1
    SHEET.faces = [f for k, f in enumerate(SHEET.faces) if k not in drop]
    PIECE[:] = [n for k, n in enumerate(PIECE) if k not in drop]
    # the two hem bands now meet at one point, the band's bottom corner where the lap's seam starts: a pinch that made
    # them one UV island and not a disc. They are sewn nowhere to each other, so her right one gets its own vertex there.
    use = defaultdict(set)
    for f, n in zip(SHEET.faces, PIECE):
        for i in f:
            use[i].add(n)
    pinch = {i: None for i, ns in use.items() if {"Hem band L", "Hem band R"} <= ns}
    for i in pinch:
        pinch[i] = len(SHEET.verts)
        SHEET.verts.append(SHEET.verts[i].copy())
    SHEET.faces = [tuple(pinch.get(i) or i for i in f) if n == "Hem band R" else f for f, n in zip(SHEET.faces, PIECE)]
    counts["hem bands unpinched at"] = len(pinch)
    return dict(counts)


def lay_lap(under="Hem band R", over="Band and collar L", reach=.012, rings=8):
    """The lapped end of her left band takes the place of her right hem band beneath it: each of its vertices over
    the hem band goes onto the hem band's surface, and the move fades out along the band over `rings` rings (a
    cosine). In the drape the end bridged the waist 6.8-9.4 mm off the skin (median), over a hem band at 4.4-4.7 mm.
    Once the hem band beneath is cut away (cut_laps), that left a single layer standing off with nothing under it,
    which read in game as a loose flap (the user, 2026-12-04: "the white trim would look detached"). Vertices the band
    shares with another piece (its seams) stay. Then the end is smoothed, since the drape's pinch where the band's seam
    turns from one hem band to the other read as crumpled ("crumpled up")."""
    tree = BVHTree.FromPolygons(SHEET.verts, [f for f, n in zip(SHEET.faces, PIECE) if n == under])
    mine = sorted({i for f, n in zip(SHEET.faces, PIECE) if n == over for i in f})
    seam = {i for f, n in zip(SHEET.faces, PIECE) if n != over for i in f}
    M = set(mine)
    nb = {i: js & M for i, js in neighbours(SHEET).items() if i in M}
    D = {}
    for i in mine:
        if i in seam:
            continue
        v = SHEET.verts[i]
        hit = tree.find_nearest(v, reach)
        if hit[0] is None:
            continue
        gap = abs((hit[0] - v).dot(hit[1]))
        if max(hit[3] ** 2 - gap ** 2, 0) ** .5 < .002:
            D[i] = hit[0] - v
    lap = set(D)
    uses = defaultdict(set)
    for f, n in zip(SHEET.faces, PIECE):
        for i in f:
            uses[i].add(n)
    for i in mine:
        if len(uses[i]) >= 3:
            q = SHEET.verts[i]
            print(f"OUT lap junction {i}: {sorted(uses[i])} at x {100*q.x:+.2f} y {100*q.y:+.2f} z {100*q.z:.2f}", flush=True)
    ring, frontier = {i: 0 for i in lap}, list(lap)
    for r in range(1, rings + 1):                     # the fade: ring by ring away from the lap, along the band
        nxt = []
        for i in frontier:
            for j in nb[i]:
                if j not in ring and j not in seam:
                    ring[j] = r
                    D[j] = D[i] * (.5 + .5 * np.cos(np.pi * r / (rings + 1)))
                    nxt.append(j)
        frontier = nxt
    for _ in range(4):                                # even out the fade's ring steps
        D = {i: (D[i] if ring[i] == 0 else
                 sum((D.get(j, Vector()) for j in nb[i]), D[i]) / (len(nb[i]) + 1)) for i in D}
    for i, d in D.items():
        SHEET.verts[i] = SHEET.verts[i] + d
    zone = [i for i in D if i not in seam]
    count = defaultdict(int)                          # the band's open edges: a vertex on one is smoothed along it
    for f, n in zip(SHEET.faces, PIECE):
        if n == over:
            for k in range(len(f)):
                count[frozenset((f[k], f[(k + 1) % len(f)]))] += 1
    rim = defaultdict(set)
    for e, c in count.items():
        if c == 1:
            a, b = tuple(e)
            rim[a].add(b)
            rim[b].add(a)
    nb = {i: (rim[i] if i in rim else js) for i, js in nb.items()}
    for _ in range(10):                               # smooth the end and its fade: the drape's pinch goes
        P = {i: sum((SHEET.verts[j] for j in nb[i]), Vector()) / len(nb[i]) for i in zone if nb[i]}
        for i, p in P.items():
            SHEET.verts[i] = SHEET.verts[i].lerp(p, .5)
    for i in lap:                                     # and the end lies on the hem band's surface again
        hit = tree.find_nearest(SHEET.verts[i], reach)
        if hit[0] is not None:
            SHEET.verts[i] = hit[0]
    # Where the band, her left panel and her left hem band are sewn together, the drape pinches: the panel's corner
    # stood out of the band as a fin 4 mm long, over the hem band ("crumpled up"). Every vertex within 12 mm [mine] of
    # that corner is smoothed, whatever piece it is on (seams included: the sheet is welded there), open edges along
    # themselves.
    corner = [i for i in mine if {"Panel L", "Hem band L"} <= uses[i]]
    allnb = neighbours(SHEET)
    used = defaultdict(int)
    for f in SHEET.faces:
        for k in range(len(f)):
            used[frozenset((f[k], f[(k + 1) % len(f)]))] += 1
    edge = defaultdict(set)
    for e, c in used.items():
        if c == 1:
            x, y = tuple(e)
            edge[x].add(y)
            edge[y].add(x)
    near = [i for i in range(len(SHEET.verts)) if i not in lap and corner and
            min((SHEET.verts[i] - SHEET.verts[c]).length for c in corner) < .012]
    before = {i: SHEET.verts[i].copy() for i in near}
    for _ in range(20):
        P = {i: sum((SHEET.verts[j] for j in (edge[i] or allnb[i])), Vector()) / len(edge[i] or allnb[i]) for i in near}
        for i, p in P.items():
            SHEET.verts[i] = SHEET.verts[i].lerp(p, .5)
    fin = max(((SHEET.verts[i] - before[i]).length for i in near), default=0)
    mv = max((d.length for d in D.values()), default=0)
    return {"on the hem band": len(lap), "fade": len(D) - len(lap), "most moved mm": round(1000 * mv, 1),
            "smoothed at the corner": len(near), "corner most moved mm": round(1000 * fin, 1)}


def square_lap_end(over="Band and collar L", under=("Hem band R", "Panel R"), zone=.025, rise=.008, blend=.008):
    """Her left band's lapped end runs to the garment's side edge and stops there, squared off, so the lowest eyelet of
    her right side's lacing goes through it and the lace holds the overlap closed. In the drape it was cut on a slant
    to a point that touched the side edge only at the hem, leaving the hem band's tail and the panel's corner bare at
    the laced edge, held by nothing (the user, 1.0.0.10 in game: "what is holding these together here? Velcro?").
    The band crosses the side edge so steeply that its upper edge, carried straight on, meets that edge at the tip; so
    the squared end rises along the side edge to `rise` [mine] over the top of the hem band beneath (covering its tail
    and leaving room for an eyelet 7 mm in), blending over `blend` [mine] into the band's own upper edge above. Each row
    of the band's end (a height) is stretched round the body, over the last `zone` [mine] of its length, out to that
    target, and laid on the pieces beneath; lay_lap and the lift then seat it. Angles are her right side's, about the body's section centre (smoothed in height): front pi/2,
    the side 0."""
    zs = np.arange(1.20, 1.40, .002)
    BVA = np.array([tuple(v) for v in BV])

    def raw(z):
        sel = BVA[(np.abs(BVA[:, 2] - z) < .006) & (np.abs(BVA[:, 0]) < .16)]
        return (sel[:, 1].min() + sel[:, 1].max()) / 2
    cyz = np.convolve(np.pad([raw(z) for z in zs], 15, mode="edge"), np.ones(31) / 31, mode="valid")

    def cy(z):
        return float(np.interp(z, zs, cyz))

    def ang(q):
        return float(np.arctan2(q.y - cy(q.z), -q.x))
    uses = defaultdict(set)
    for f, n in zip(SHEET.faces, PIECE):
        for i in f:
            uses[i].add(n)
    band = [i for i in sorted({i for f, n in zip(SHEET.faces, PIECE) if n == over for i in f})
            if SHEET.verts[i].x < -.06 and SHEET.verts[i].z < 1.36 and uses[i] <= {over, *under}]
    low = sorted({i for f, n in zip(SHEET.faces, PIECE) if n in under for i in f})
    B = np.array([[ang(SHEET.verts[i]), SHEET.verts[i].z] for i in band])
    U = np.array([[ang(SHEET.verts[i]), SHEET.verts[i].z] for i in low if SHEET.verts[i].x < -.08])
    end_b = B[:, 0].min()
    # the band's top edge further in (2-5 cm from its end): the highest point in each 3 mm of angle, a line z(b)
    r = .12
    top = []
    for b0 in np.arange(end_b + .025 / r, end_b + .05 / r, .003 / r):
        sel = B[(B[:, 0] >= b0) & (B[:, 0] < b0 + .003 / r)]
        if len(sel):
            top.append((b0 + .0015 / r, sel[:, 1].max()))
    top = np.array(top)
    m, k = np.polyfit(top[:, 0], top[:, 1], 1)
    hem = np.array([tuple(SHEET.verts[i]) for f, n in zip(SHEET.faces, PIECE) if n == "Hem band R" for i in f])
    z_top = float(hem[hem[:, 0] < -.105][:, 2].max()) + rise          # the hem band's top at the side, and over it
    rows = np.arange(B[:, 1].min(), B[:, 1].max() + 1e-9, .002)
    b_end, b_tgt = [], []
    for z in rows:
        sel, sel_u = B[np.abs(B[:, 1] - z) < .003], U[np.abs(U[:, 1] - z) < .003]
        b_end.append(sel[:, 0].min() if len(sel) else np.nan)
        side = sel_u[:, 0].min() if len(sel_u) else np.nan
        w = float(np.clip((z - z_top) / blend, 0, 1))
        w = w * w * (3 - 2 * w)
        b_tgt.append(side + (max((z - k) / m, side) - side) * w if m > 0 else side)
    b_end, b_tgt = np.array(b_end), np.array(b_tgt)
    ok = ~np.isnan(b_end) & ~np.isnan(b_tgt)
    b_end = np.interp(rows, rows[ok], b_end[ok])
    b_tgt = np.interp(rows, rows[ok], b_tgt[ok])
    sm = np.ones(3) / 3
    b_end = np.convolve(np.pad(b_end, 1, mode="edge"), sm, mode="valid")
    b_tgt = np.convolve(np.pad(b_tgt, 1, mode="edge"), sm, mode="valid")
    tree = BVHTree.FromPolygons(SHEET.verts, [f for f, n in zip(SHEET.faces, PIECE) if n in under])
    moved, most = 0, 0.0
    zb = zone / r
    for i in band:
        q = SHEET.verts[i]
        e, t = float(np.interp(q.z, rows, b_end)), float(np.interp(q.z, rows, b_tgt))
        b = ang(q)
        if t >= e - 1e-4 or b > e + zb:
            continue
        nb_ = (e + zb) - ((e + zb) - b) * ((e + zb) - t) / zb
        c = Vector((0, cy(q.z), q.z))
        d = Vector((-np.cos(nb_), np.sin(nb_), 0))
        h = tree.ray_cast(c + d * .4, -d, .4)
        rad = Vector((q.x - c.x, q.y - c.y, 0)).length
        nq = h[0] if h[0] is not None else c + d * rad
        most = max(most, (nq - q).length)
        SHEET.verts[i] = nq
        moved += 1
    return {"moved": moved, "most mm": round(1000 * most, 1), "end's top (pack cm)": round(100 * z_top + .68, 1),
            "end widened most mm": round(1000 * r * float(np.max(b_end - b_tgt)), 1)}


print(f"OUT lap end squared at the side edge: {square_lap_end()}", flush=True)
print(f"OUT lap laid: {lay_lap()}", flush=True)
print(f"OUT laps: faces cut from the piece beneath {cut_laps()}", flush=True)
turn_out(SHEET)
print(f"OUT welded sheet: {len(SHEET.verts)} vertices, {len(SHEET.faces)} faces, {len(SEAMS)} seam edges", flush=True)


# --- the wrap: lift her left side's pieces off the right side's outer face ------------------------------------------
def lift_over(rounds=5, spread=6):
    under = [(BVHTree.FromPolygons(SHEET.verts, [f for f, n in zip(SHEET.faces, PIECE) if n not in OVER and n in names]), t)
             for names, t in ((PANELS, T_PANEL), (BANDS, BAND_T))]
    idx = sorted({i for f, n in zip(SHEET.faces, PIECE) if n in OVER for i in f})
    S = set(idx)
    nb = neighbours(SHEET)
    total = np.zeros(len(SHEET.verts))
    for _ in range(rounds):
        N = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
        need = np.zeros(len(SHEET.verts))
        for i in idx:
            v = SHEET.verts[i]
            for tree, t in under:
                hit = tree.find_nearest(v, t + CLEAR + .002)
                if hit[0] is None:
                    continue
                gap = (v - hit[0]).dot(N[i])
                lateral = max(hit[3] ** 2 - gap ** 2, 0) ** .5
                if gap > -.004 and lateral < max(.001, abs(gap)):  # under it, not beside it across a shared seam
                    need[i] = max(need[i], t + CLEAR - gap)
        for _ in range(spread):                                   # fade it out over the neighbours
            need = np.array([max(need[i], .6 * max((need[j] for j in nb[i]), default=0)) if i in S else 0
                             for i in range(len(need))])
        for i in idx:
            if need[i] > 0:
                SHEET.verts[i] = SHEET.verts[i] + N[i] * need[i]
                total[i] += need[i]
    return int((total > 0).sum()), 1000 * total.max(), total


nl, mx, LIFT = lift_over()
where = [SHEET.verts[i] for i in np.argsort(-LIFT)[:3]]
print(f"OUT wrap: her left side lifted at {nl} vertices, most {mx:.2f} mm (at " +
      ", ".join(f"x {100 * q.x:+.1f} y {100 * q.y:+.1f} z {100 * q.z + .68:.1f}" for q in where) + " cm)", flush=True)


def turn_lap_edge():
    """End the neckline binding as a turned edge over the hem binding.

    MD sews the two bindings edge to edge here. A welded shell makes them one continuous white surface.
    Keep the stitch point at the panel. Tuck the hem under the neckline binding and leave its turned edge visible.
    """
    upper, lower, panel = "Band and collar L", "Hem band L", "Panel L"
    faces = list(zip(SHEET.faces, PIECE))
    upper_ids = {i for f, piece in faces if piece == upper for i in f}
    lower_ids = {i for f, piece in faces if piece == lower for i in f}
    panel_ids = {i for f, piece in faces if piece == panel for i in f}
    seam = upper_ids & lower_ids
    anchors = seam & panel_ids
    if not (seam - anchors) or not anchors:
        return {}

    # At the three-piece corner MD puts one extra vertex on the binding side of the sewn panel edge.
    # After smoothing it is less than 1 mm from the other two points. Close the slit before rolling the lip.
    open_edges = {frozenset(edge) for edge in mdlib.open_edges(SHEET.faces)}
    adjacent = neighbours(SHEET)
    for a in sorted(anchors):
        for i in sorted(adjacent[a] & (upper_ids - seam - panel_ids)):
            if frozenset((a, i)) not in open_edges:
                continue
            candidates = {j for j in adjacent[i] & adjacent[a] & panel_ids
                          if frozenset((i, j)) in open_edges and frozenset((a, j)) in open_edges
                          and max((SHEET.verts[i] - SHEET.verts[k]).length for k in (a, j)) < .001}
            if not candidates:
                continue
            j = min(candidates, key=lambda k: ((SHEET.verts[i] - SHEET.verts[k]).length_squared, k))
            faces = [(tuple(j if k == i else k for k in f), piece) if piece == upper else (f, piece)
                     for f, piece in faces]
            faces = [(f, piece) for f, piece in faces if len(set(f)) == len(f)]
            upper_ids.remove(i)

    SHEET.faces = [f for f, _ in faces]
    adjacent = neighbours(SHEET)
    seam_positions = {i: SHEET.verts[i].copy() for i in sorted(seam)}
    normals = {i: BT.find_nearest(q)[1] for i, q in seam_positions.items()}
    copies = {}
    thickness = {}
    for i, q in seam_positions.items():
        if i in anchors:
            continue
        n = normals[i]
        across = sum((q - SHEET.verts[j] for j in sorted(adjacent[i] & (lower_ids - seam))), Vector())
        across = (across - n * across.dot(n)).normalized()
        j = len(SHEET.verts)
        copies[i] = j
        # The concealed hem allowance steps in so the visible shells can stack at the same overall hem height.
        SHEET.verts.append(q + across * .0014 - n * .0026)
        thickness[j] = .0007

    for i in sorted((upper_ids | lower_ids) - seam):
        q = SHEET.verts[i]
        nearest = min(seam_positions, key=lambda j: (q - seam_positions[j]).length_squared)
        distance = (q - seam_positions[nearest]).length
        if i in upper_ids:
            blend = max(0.0, 1.0 - distance / .013)
            SHEET.verts[i] = q + normals[nearest] * (.0015 * blend)
        elif i not in panel_ids:
            blend = max(0.0, 1.0 - distance / .008)
            SHEET.verts[i] = q - normals[nearest] * (.0010 * blend)
    for i, q in seam_positions.items():
        SHEET.verts[i] = q + normals[i] * .0015
    SHEET.faces = [tuple(copies.get(i, i) for i in f) if piece == lower else f for f, piece in faces]
    PIECE[:] = [piece for _, piece in faces]
    return thickness


lap_edge_thickness = turn_lap_edge()
print(f"OUT overlap: {len(lap_edge_thickness)} vertices freed for the turned edge", flush=True)


def open_nape_vent():
    """Separate the cloth ends under the clasp while keeping the draped collar on the neck."""
    left, right = ({i for f, name in zip(SHEET.faces, PIECE) if name == panel for i in f} for panel in PANELS)
    seam = sorted(i for i in left & right if SHEET.verts[i].y < -.02 and SHEET.verts[i].z > 1.48)
    if not seam:
        return 0
    ends = [SHEET.verts[i].copy() for i in seam]
    copies = {}
    for i in seam:
        copies[i] = len(SHEET.verts)
        SHEET.verts.append(SHEET.verts[i] - Vector((.0015, 0, 0)))
    for ids, side in ((left, 1), (right - set(seam), -1)):
        for i in sorted(ids):
            q = SHEET.verts[i]
            gap = min((q - end).length for end in ends)
            if gap < .012:
                SHEET.verts[i] = q + Vector((side * .0015 * (1 - gap / .012), 0, 0))
    SHEET.faces = [tuple(copies.get(i, i) for i in f) if name == "Panel R" else f for f, name in zip(SHEET.faces, PIECE)]
    return len(copies)


print(f"OUT nape: {open_nape_vent()} vertices freed at the fastening", flush=True)
on_band = {i for f, piece in zip(SHEET.faces, PIECE) if piece in BANDS for i in f}
THICK = np.array([lap_edge_thickness.get(i, BAND_T if i in on_band else T_PANEL) for i in range(len(SHEET.verts))])
SHEET.tags = [3 if n in BANDS else 1 for n in PIECE]
def smooth_normals(rounds=4):
    """The sheet's vertex normals, each averaged with its neighbours' `rounds` times: the thickness goes out along
    these. Along a seam MD's cloth crumples a little against the frozen hem band, and raw normals there swing enough
    that the outer face's step from the 1.5 mm panel to the 3 mm band showed as a ridge of spikes [mine]."""
    N = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
    nb = neighbours(SHEET)
    for _ in range(rounds):
        N = [(N[i] + sum((N[j] for j in nb[i]), Vector()) / max(len(nb[i]), 1)).normalized() for i in range(len(N))]
    return N


THICK_PART, SIDE = ml.thick_sheet(SHEET, THICK, LIP, normals=smooth_normals())


def subset(part, tag):
    keep = [k for k, t in enumerate(part.tags) if t == tag]
    used = sorted({i for k in keep for i in part.faces[k]})
    remap = {o: j for j, o in enumerate(used)}
    q = ml.Part()
    q.verts = [part.verts[i] for i in used]
    q.faces = [tuple(remap[i] for i in part.faces[k]) for k in keep]
    q.tags = [tag] * len(keep)
    q.piece = [NAMES.index(PIECE[part.src[k]]) for k in keep]    # the MD pattern piece each face came from
    q.side = [SIDE[k] for k in keep]                            # 0 outer, 1 inner, 2 the rounded edge
    return q


TOP_T, BND_T = subset(THICK_PART, 1), subset(THICK_PART, 3)


def write_tags(o, part):
    """KN_Piece (the pattern piece, index into NAMES) and KN_Side (0 outer, 1 inner, 2 lip) per face: the UV stage cuts
    between pieces and between sides, and gives each side its own density (tools/uv_kunoichi.py)."""
    for attr, vals in (("KN_Piece", part.piece), ("KN_Side", part.side)):
        a = o.data.attributes.get(attr) or o.data.attributes.new(attr, "INT", "FACE")
        a.data.foreach_set("value", vals)
    print(f"OUT {o.name}: pieces " + ", ".join(f"{NAMES[k]} {part.piece.count(k)}" for k in sorted(set(part.piece))) +
          f"; sides outer {part.side.count(0)}, inner {part.side.count(1)}, lip {part.side.count(2)}", flush=True)


if "--tag-only" in ARGS:
    for name, part in (("KN_Top", TOP_T), ("KN_TopBands", BND_T)):
        o = bpy.data.objects[name]
        assert len(o.data.polygons) == len(part.faces), (name, len(o.data.polygons), len(part.faces))
        P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        dev = np.abs(P - np.array([tuple(v) for v in part.verts])).max()
        assert dev < 1e-5, (name, dev)                            # the same mesh, vertex for vertex
        write_tags(o, part)
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", flush=True)
    sys.exit(0)
PIECE_TREES = {n: BVHTree.FromPolygons(SHEET.verts, [f for f, m in zip(SHEET.faces, PIECE) if m == n]) for n in set(PIECE)}

# --- keep the 1.0.0.2 pieces, hidden ----------------------------------------------------------------------------------
old = bpy.data.collections.get("v2_KN_Top")
if old is None:
    old = bpy.data.collections.new("v2_KN_Top")
    bpy.context.scene.collection.children.link(old)
for n in ("KN_Top", "KN_TopBands"):
    o = bpy.data.objects.get(n)
    if o is None:
        continue
    if "v2_" + n in bpy.data.objects:                             # a rerun: the old pieces are already kept
        bpy.data.objects.remove(o)
        continue
    for c in list(o.users_collection):
        c.objects.unlink(o)
    old.objects.link(o)
    o.name = "v2_" + n
    o.hide_render = o.hide_viewport = True
old.hide_render = old.hide_viewport = True

objs = {}
for name, part in (("KN_Top", TOP_T), ("KN_TopBands", BND_T)):
    o, tris = ml.make_object(name, part, COLL, MAT, tag_attr="KN_Region")
    write_tags(o, part)
    o.parent = rig
    md = o.modifiers.new("Armature", "ARMATURE")
    md.object = rig
    objs[name] = o
    print(f"OUT {name}: {tris} triangles", flush=True)

# --- checks -----------------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
own, pairs = ml.crossings(meshes)
print(f"OUT crossings: self {own}; between {pairs}", flush=True)
if "where" in OPT:                                                  # where the crossings are, in 2 cm cells
    (va, fa), (vb, fb) = meshes["KN_Top"], meshes["KN_TopBands"]
    ta, tb = BVHTree.FromPolygons(va, fa), BVHTree.FromPolygons(vb, fb)
    cells = defaultdict(int)
    for i, j in ta.overlap(tb):
        pa = {tuple(round(c, 6) for c in va[k]) for k in fa[i]}
        if pa & {tuple(round(c, 6) for c in vb[k]) for k in fb[j]}:
            continue                                              # touching at the seam, not crossing
        q = sum((va[k] for k in fa[i]), Vector()) / 3
        r = sum((vb[k] for k in fb[j]), Vector()) / 3
        na = min(PIECE_TREES, key=lambda n_: PIECE_TREES[n_].find_nearest(q)[3] if n_ in PANELS else 9)
        nb_ = min(PIECE_TREES, key=lambda n_: PIECE_TREES[n_].find_nearest(r)[3] if n_ in BANDS else 9)
        cells[(round(q.x * 50) * 2, round(q.y * 50) * 2, round((q.z + .0068) * 50) * 2, na, nb_)] += 1
    for k, c in sorted(cells.items(), key=lambda kv: -kv[1])[:12]:
        print(f"OUT crossing cell x {k[0]:+d} y {k[1]:+d} pack z {k[2]} cm, {k[3]} with {k[4]}: {c}")
for n, o in objs.items():
    off = ml.skin_offsets([o.matrix_world @ v.co for v in o.data.vertices], BT)
    print(f"OUT {n} off the skin: min {off.min():.1f} mm, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}")

if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", flush=True)

if "render" in OPT:
    OUT = Path(OPT["render"])
    OUT.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    shown = {body} | set(objs.values())
    cols = {"KN_Top": (0.78, 0.10, 0.11, 1), "KN_TopBands": (0.92, 0.92, 0.90, 1)}
    for n, o in objs.items():
        m = bpy.data.materials.new("clay_" + n)
        m.diffuse_color = cols[n]
        o.data.materials.clear()
        o.data.materials.append(m)
    skin = bpy.data.materials.new("clay_skin")
    skin.diffuse_color = (0.72, 0.58, 0.50, 1)
    body.data.materials.clear()
    body.data.materials.append(skin)
    for o in scene.objects:
        o.hide_render = o not in shown
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = True
    res = int(OPT.get("res", 900))
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("MT_Cam", bpy.data.cameras.new("MT_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    VIEWS = {"front": ((0, 0, 1.41), (0, 1, 0.05), 0.42), "q_left": ((0, 0, 1.41), (0.75, 1, 0.1), 0.42),
             "side": ((0, 0, 1.41), (1, 0.05, 0.05), 0.42), "back": ((0, 0, 1.41), (0, -1, 0.1), 0.42),
             "neck": ((0, 0.0, 1.53), (0.5, 1, 0.45), 0.22), "nape": ((0, -0.02, 1.53), (0.35, -1, 0.35), 0.22),
             "corner": ((-0.072, 0.125, 1.293), (0.2, 1, 0.15), 0.06), "corner_r": ((0.072, 0.125, 1.293), (-0.2, 1, 0.15), 0.06),
             "edge": ((0.03, 0.10, 1.47), (0.6, 1, 0.3), 0.08)}
    for name, (t, d, s) in VIEWS.items():
        d = Vector(d).normalized()
        cam.location = Vector(t) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = s
        cam.data.clip_start, cam.data.clip_end = 0.1, 10
        cam.scale = (-1, 1, 1)                                     # the game's handedness
        scene.render.filepath = str(OUT / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    print("OUT rendered", OUT, flush=True)
