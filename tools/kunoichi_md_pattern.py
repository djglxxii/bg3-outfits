"""Kunoichi top, made to measure (2026-12-04): measure the body, draft the flat pattern pieces, write them for Marvelous
Designer. Runs inside tools/create_kunoichi_top_v3.py (its dress form S, outlines and band line), which execs this
file when given md=<folder>:

  tools\\bin\\blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/create_kunoichi_top_v3.py -- md=reference/game/kunoichi/md-made

The user, 2026-12-04: garments "are created from measurements, etc and then the person puts them on and adjustments are
made"; and the whole top in MD, collar included, "because the collar is part of the top and not some separate thing".
The method is a tailor's moulage: the dress form is her body with the cleavage bridged (a tape measure's path) plus
ease (S in create_kunoichi_top_v3.py); each piece's seam lines are drawn on the form; the piece is taken off flat, with
a dart where the cloth can't lie flat (the bust). Every seam's length is then a measurement of the form. 1.0.0.2 was
cut instead from the 1.0.0.1 shell (14 mm off the chest), flattened with no dart and scaled by area.

Pieces (her left; her right is the mirror, under it):
- panel: red, from the side edge (laced) across the bust to the wrap line, up into the halter strap, round the neck
  under the collar to the nape. One under-bust dart.
- band: white, sewn to the panel's whole inner edge, from the hem at her right (the wrap) up the neckline, growing into
  the stand collar round the neck; the collar is split at the back.
- hem: white, under the panel's hem, on past its inner edge under the band's end.
- back: white, across the bare back at the hem (one piece; the cords lace it to the panels' side edges).
"""
import json

import bmesh
import kunoichi_md_top as kmt

MDOUT = Path(OPTS["md"])
if not MDOUT.is_absolute():
    MDOUT = ROOT / MDOUT
MDOUT.mkdir(parents=True, exist_ok=True)

SPLIT = .006            # the collar's split at the back, both sides together [mine; the picture's gap holds the clasp]
STRAP_BACK = .008       # the red strap's width round the back of the neck, below the collar [mine; picture]
DART_STOP = .015        # the dart ends this far below the apex [mine; tailors stop 1.5-2.5 cm short]
NB = 8                  # rows across a band [mine]
M = {}                  # the measurements, for the table


def length(pts):
    return sum((b - a).length for a, b in zip(pts, pts[1:]))


def perim_xy(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:] + pts[:1]))


# --- 1. the body's measurements --------------------------------------------------------------------------------------
def girth(field, z):
    i = int(np.argmin(np.abs(ZS - z)))
    r = field[i]
    return perim_xy([(r[k] * math.cos(ANG[k]), CY[i] + r[k] * math.sin(ANG[k])) for k in range(NA)])


_L = [p for p in BV if .03 < p.x < .16 and 1.30 < p.z < 1.46 and p.y > 0]
APEX_PT = max(_L, key=lambda p: p.y)
Z_HEM_TOP = hem_mid(math.pi / 2) + HEM_W / 2
M["apex"] = dict(x_cm=100 * APEX_PT.x, y_cm=100 * APEX_PT.y, pack_z=100 * (APEX_PT.z + kl.SOLE))
M["bust span (apex to apex)"] = 200 * APEX_PT.x
M["bust girth, body (tape over the apexes)"] = 100 * girth(HH, APEX_PT.z)
M["bust girth, dress form (body + ease)"] = 100 * girth(SHAPE, APEX_PT.z)
M["under-bust girth at the hem's top, body"] = 100 * girth(HH, Z_HEM_TOP)
M["under-bust girth at the hem's top, dress form"] = 100 * girth(SHAPE, Z_HEM_TOP)
NF50 = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz", percentile=50)


def neck_girth(nf, z):
    return perim_xy([(nf.rad_at(z, a) * math.sin(math.radians(a)), nf.cy_at(z) + nf.rad_at(z, a) * math.cos(math.radians(a)))
                     for a in np.arange(0, 360, 2.5)])


M["neck girth by height (pack cm): largest of 31 heads / median head"] = {
    f"{100 * (z + kl.SOLE):.1f}": [round(100 * neck_girth(NF, z), 1), round(100 * neck_girth(NF50, z), 1)]
    for z in np.arange(1.540, 1.6001, .005)}

# --- 2. the seam lines on the form ------------------------------------------------------------------------------------
_i = I_JL + 10
_t = (CL[_i + 1] - CL[_i - 1]).normalized()
PS = 1.0 if onto(CL[_i])[1].cross(_t).x > 0 else -1.0       # the panel's side of the band line, as a sign on n x t
I0 = next(i for i in range(I_BACK - 3, I_JL) if CL[i].x >= SPLIT / 2 - 1e-4)        # the collar's end at the split


def station(i):
    c = CL[i]
    t = (CL[min(i + 1, len(CL) - 1)] - CL[max(i - 1, 0)]).normalized()
    return c, (PS * onto(c)[1].cross(t)).normalized()


def seam_pt(i):
    c, sp = station(i)
    return onto(c + sp * (band_w0(c) / 2))[0]


_down = station(I_BACK)[1]
print(f"OUT panel side at the nape points {'down' if _down.z < 0 else 'UP (wrong)'} ({_down.z:.2f})", flush=True)

# the panel's inner edge (the band's seam) as x by height, below the strap
_sp = [seam_pt(i) for i in range(I_JL, len(CL))]
_sp = [q for q in _sp if q.z <= Z_PEAK + .01]
_sp.sort(key=lambda q: q.z)
SEAM_Z = np.array([q.z for q in _sp])
SEAM_X = np.array([q.x for q in _sp])


def seam_x(z):
    return float(np.interp(z, SEAM_Z, SEAM_X))


def hem_top(a):
    return hem_mid(a) + HEM_W / 2


# --- 3. the pieces on the form, as meshes --------------------------------------------------------------------------
def panel_on_form():
    def ends(z):
        return angle_at_x(seam_x(z), z), (side_angle(z) if z <= Z_ARM0 else angle_at_x(arm_x_of_z(z), z))
    z0 = HEM_F
    for _ in range(4):
        z0 = hem_top(angle_at_x(seam_x(z0), z0))
    a_in = angle_at_x(seam_x(z0), z0)
    rows = [row(hem_top, a_in, side_angle(hem_top(side_angle(HEM_F))))]
    z_first = max(q.z for q in rows[0]) + .002
    for z in np.arange(math.ceil(z_first / DZ) * DZ, Z_PEAK - .0025, DZ):
        rows.append(row(lambda a, z=z: z, *ends(z)))
    rows.append(row(lambda a: Z_PEAK, *ends(Z_PEAK)))
    V, F, bases = [], [], []
    for r in rows:
        bases.append(len(V))
        V += r
    for k in range(len(rows) - 1):
        F += angle_ladder(rows[k], rows[k + 1], bases[k], bases[k + 1])
    # the strap: from the top row up along the band's seam, round the neck to the nape, its inner edge on the seam
    top = rows[-1]
    m = len(top)
    i_top = next(i for i in range(I_JL, len(CL)) if CL[i].z <= Z_PEAK)
    idx = list(range(i_top - 1, I_BACK - 1, -1))                      # on past the collar's end to the nape's centre
    w0 = length(top)
    L = [0.0]
    for a_, b_ in zip([top[0]] + [seam_pt(i) for i in idx], [seam_pt(i) for i in idx]):
        L.append(L[-1] + (b_ - a_).length)
    L = L[1:]
    L_J = L[idx.index(I_JL)] if I_JL in idx else L[0]
    level = (top[-1] - top[0]).normalized()
    spec = []
    for n_, i in enumerate(idx):
        _, sp = station(i)
        d = level.lerp(sp, ml.smoothstep(0.0, .040, L[n_])).normalized()
        w = w0 + (STRAP_VIS - w0) * ml.smoothstep(0.0, .025, L[n_])
        w += (STRAP_BACK - w) * ml.smoothstep(L_J - RED_NARROW / 2, L_J + RED_NARROW / 2, L[n_])
        spec.append((seam_pt(i), d, w))
    ROW_EASE = 10
    dirs = [d for _, d, _ in spec]
    prev = len(V) - m
    for n_, (s0, _, w) in enumerate(spec):
        lo, hi = max(0, n_ - ROW_EASE), min(len(spec), n_ + ROW_EASE + 1)
        dd = sum(dirs[lo:hi], Vector()).normalized()
        if n_ < ROW_EASE:
            dd = dirs[n_].lerp(dd, n_ / ROW_EASE).normalized()
        b1 = len(V)
        V += [onto(s0 + dd * (w * k / (m - 1)))[0] for k in range(m)]
        F += [(prev + k, prev + k + 1, b1 + k + 1, b1 + k) for k in range(m - 1)]
        prev = b1
    _arm = max((r for r in rows if r[-1].z <= Z_ARM0 + 1e-6), key=lambda r: r[-1].z)
    CORNERS["panel"] = [rows[0][0], rows[0][-1], _arm[-1], V[-m], V[-1]]
    CNAMES["panel"] = ["hem_in", "hem_side", "side_top", "strap_in", "strap_out"]
    return V, F


def band_on_form():
    """The band and collar: stations along the band line from the collar's split to the hem at her right; across it from
    the seam (k 0) to the free edge (k NB). Its lower edge round the neck stays on the line's lower half-width; the
    collar grows upward from it."""
    grid = []
    for i in range(I0, len(CL)):
        c, sp = station(i)
        w0, cw = band_w0(c), collar_w(i, c)
        grid.append([onto(c + sp * (w0 / 2 - cw * k / NB))[0] for k in range(NB + 1)])
    grid = trim(grid, lambda q, i: q.z - hem_top(angle_of(q)), at_start=False)
    V = [q for r in grid for q in r]
    F = [(i * (NB + 1) + k, i * (NB + 1) + k + 1, (i + 1) * (NB + 1) + k + 1, (i + 1) * (NB + 1) + k)
         for i in range(len(grid) - 1) for k in range(NB)]
    return V, F, grid


def strip_on_form(a0, a1, n=160, rows=6):
    V = []
    for a in np.linspace(a0, a1, n):
        V += [at(a, hem_mid(a) - HEM_W / 2 + HEM_W * k / rows) for k in range(rows + 1)]
    F = [(i * (rows + 1) + k, (i + 1) * (rows + 1) + k, (i + 1) * (rows + 1) + k + 1, i * (rows + 1) + k + 1)
         for i in range(n - 1) for k in range(rows)]
    return V, F


CORNERS, NOTCHES, CNAMES = {}, {}, {}
PV, PF = panel_on_form()
BDV, BDF, BGRID = band_on_form()
CORNERS["band"] = [BGRID[0][0], BGRID[0][-1], BGRID[-1][0], BGRID[-1][-1]]
CNAMES["band"] = ["nape_seam", "nape_free", "hem_seam", "hem_free"]
_free_hem = BGRID[-1][-1]                                    # the band's free edge where it meets the hem band
A_HEM_IN = angle_at_x(_free_hem.x, hem_top(angle_of(_free_hem)))
HMV, HMF = strip_on_form(A_HEM_IN, side_angle(hem_top(side_angle(HEM_F))))
BKV, BKF = strip_on_form(A_BAND_B, -math.pi - A_BAND_B, n=240)
CORNERS["hem"] = [HMV[0], HMV[6], HMV[-7], HMV[-1]]
CORNERS["back"] = [BKV[0], BKV[6], BKV[-7], BKV[-1]]
CNAMES["hem"] = ["in_bot", "in_top", "side_bot", "side_top"]
CNAMES["back"] = ["a_bot", "a_top", "b_bot", "b_top"]
NOTCHES["panel"] = [seam_pt(I0)]        # the panel's inner edge: sewn to the band up to here; past it, the strap's end
NOTCHES["hem"] = [PV[0]]                 # the hem band's top edge changes partner here: the panel's hem, then the band's end


# --- 4. take each piece off the form flat --------------------------------------------------------------------------
def flatten(name, V, F, cut=None, grain="z"):
    """UVs by minimum stretch, scaled so the median edge keeps its length on the form; turned so 3D z (grain "z") or the
    piece's length (grain "len") runs along +v. cut: (x, z_top) splits the faces along the plane x below z_top first
    (a dart). Returns 2D points (m), the 3D points, faces, and the edge strain."""
    bm = bmesh.new()
    vs = [bm.verts.new(q) for q in V]
    for f in F:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    for what, ax, val, keep in (cut or []):
        # a dart: the faces split along the plane (axis ax = val), the new edges where keep(point) opened
        k_ = "xyz".index(ax)
        no = [0, 0, 0]
        no[k_] = 1
        co = [0, 0, 0]
        co[k_] = val
        geom = [f for f in bm.faces if abs(f.calc_center_median()[k_] - val) < .02 and keep(f.calc_center_median(), .006)]
        g = list({v for f in geom for v in f.verts}) + list({e for f in geom for e in f.edges}) + geom
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no)
        bmesh.ops.dissolve_degenerate(bm, dist=4e-4, edges=bm.edges[:])      # the cut's slivers
        on = [e for e in bm.edges if all(abs(v.co[k_] - val) < 1e-6 and keep(v.co, 1e-6) for v in e.verts)
              and len(e.link_faces) == 2]
        bmesh.ops.split_edges(bm, edges=on)
        print(f"OUT {name}: {what} dart, {len(on)} edges cut")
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
    bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", margin=0.0, iterations=int(OPTS.get("iters", 400)), fill_holes=False)
    bpy.ops.object.mode_set(mode="OBJECT")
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
    UV = true_outline(name, UV, P, F2)
    d2 = np.array([np.linalg.norm(UV[a] - UV[b]) for a, b in E])
    strain = d2 / np.maximum(d3, 1e-12) - 1
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    print(f"OUT {name}: {100 * UV[:, 0].max():.1f} x {100 * UV[:, 1].max():.1f} cm flat; edge length off the form "
          f"p5 {100 * np.percentile(strain, 5):+.1f}% p95 {100 * np.percentile(strain, 95):+.1f}% "
          f"worst {100 * strain[np.argmax(np.abs(strain))]:+.1f}%", flush=True)
    return UV, P, F2, strain


def true_outline(name, UV, P, F2, notch=.0008, rounds=40):
    """The pattern's outline trued: corners kept where the piece has them (CORNERS, both sides of a dart: its mouth and
    tip), every other point of the outline smoothed (Taubin, so curves keep their size), so Marvelous Designer's
    tracer breaks lines only at corners (MD 2025.2 sews whole lines only). A NOTCH point is pushed `notch` into the
    piece: a deliberate line break on a straight edge where the seam changes partner."""
    key = name.lower().replace("nodart", "")
    loop = boundary(F2, len(P))
    n = len(loop)
    fixed = set()
    for c in CORNERS.get(key, []):
        c = np.array(c[:])
        d = np.linalg.norm(P[loop] - c, axis=1)
        fixed |= {k for k in range(n) if d[k] < d.min() + 1e-4}
    cut = [k for k in range(n) if sum(np.linalg.norm(P[loop[k]] - P[loop[j]]) < 1e-7 for j in range(n)) > 1]
    if cut:                                           # a dart: its mouth (two copies) and its tip (where the slit closes)
        xs = [P[loop[k]][0] for k in cut]
        fixed |= {k for k in cut if abs(P[loop[k]][0] - max(xs)) < 1e-6}
        tip_x = min(xs)
        fixed |= {k for k in range(n) if abs(P[loop[k]][2] - P[loop[cut[0]]][2]) < 1e-6 and P[loop[k]][0] <= tip_x + 1e-6}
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
    Dp = U - UV                                       # at most 1 mm along the outline, eased into the piece behind it
    ln = np.linalg.norm(Dp, axis=1, keepdims=True)
    Dp = Dp * np.minimum(1.0, .001 / np.maximum(ln, 1e-12))
    onb = np.zeros(len(UV), bool)
    onb[loop] = True
    nb = [[] for _ in range(len(UV))]
    for f in F2:
        for i_, j_ in zip(f, f[1:] + f[:1]):
            nb[i_].append(j_)
            nb[j_].append(i_)
    for _ in range(60):
        Dn = Dp.copy()
        for v in range(len(UV)):
            if not onb[v] and nb[v]:
                Dn[v] = Dp[nb[v]].mean(0)
        Dp = Dn
    U = UV + Dp
    mv = np.linalg.norm(U - UV, axis=1)
    moved = float(mv.max())
    for k in np.argsort(-mv)[:6]:
        if mv[k] > .0008:
            q = P[k]
            print(f"   moved {1000 * mv[k]:.2f} mm at x {100 * q[0]:.1f} y {100 * q[1]:.1f} pack {100 * (q[2] + kl.SOLE):.1f}")
    for c in NOTCHES.get(key, []):
        c = np.array(c[:])
        k = int(np.argmin(np.linalg.norm(P[loop] - c, axis=1)))
        a, b, cc = loop[k - 1], loop[k], loop[(k + 1) % n]
        t = U[cc] - U[a]
        nrm = np.array([-t[1], t[0]]) / max(np.linalg.norm(t), 1e-12)
        inside = U.mean(0) - U[b]
        U[b] = U[b] + nrm * notch * (1 if nrm @ inside > 0 else -1)
    print(f"OUT {name}: outline trued, {len(fixed)} corners kept, points moved up to {1000 * moved:.2f} mm"
          + (f", {len(NOTCHES.get(key, []))} notch" if NOTCHES.get(key) else ""))
    return U


def boundary(F, n):
    cnt = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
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


dart_top = APEX_PT.z - DART_STOP
_nodart = flatten("PanelNoDart", PV, PF)
PIECES = {}
DART_UNDER = ("under-bust", "x", APEX_PT.x, lambda q, tol: q[2] <= dart_top + tol)
DART_SIDE = ("side", "z", APEX_PT.z, lambda q, tol: q[0] >= APEX_PT.x + DART_STOP - tol)
DARTS = {"0": [], "1": [DART_UNDER], "2": [DART_UNDER, DART_SIDE], "side": [DART_SIDE]}[OPTS.get("darts", "side")]
PIECES["panel"] = flatten("Panel", PV, PF, cut=DARTS)
PIECES["band"] = flatten("Band", BDV, BDF, grain="len")
PIECES["hem"] = flatten("Hem", HMV, HMF, grain="len")
PIECES["back"] = flatten("Back", BKV, BKF, grain="len")
M["panel flat, no dart: edge length off the form p5/p95 %"] = [round(100 * float(np.percentile(_nodart[3], q)), 1) for q in (5, 95)]
M[f"panel flat, {len(DARTS)} darts: edge length off the form p5/p95 %"] = [round(100 * float(np.percentile(PIECES["panel"][3], q)), 1) for q in (5, 95)]

# the seam lengths, measured on the form
_seam_band = [g[0] for g in BGRID]
_free_band = [g[-1] for g in BGRID]
_ij = min(range(len(BGRID)), key=lambda i: (BGRID[i][0] - seam_pt(I_JL)).length)
M["band: seam edge, nape to hem (cm)"] = 100 * length(_seam_band)
M["band: free edge, nape to hem (cm)"] = 100 * length(_free_band)
M["collar (nape to where the band leaves the neckline): lower edge / upper edge (cm)"] = [
    round(100 * length(_seam_band[:_ij + 1]), 1), round(100 * length(_free_band[:_ij + 1]), 1)]
M["collar height at the back (cm)"] = 100 * (BGRID[0][-1] - BGRID[0][0]).length
M["hem band length (cm)"] = 100 * length([HMV[i * 7] for i in range(160)])
M["back band length (cm)"] = 100 * length([BKV[i * 7] for i in range(240)])

def outline(key, UV, P, F2, step=.004):
    """The piece's outline for MD's CreatePatternWithPoints: [x mm, y mm, type] from a corner, round the piece; type 0
    at the corners (named), 2 (spline) between them every `step`. Corners: CORNERS, the notches, the dart's mouth
    (dart_lo / dart_hi, by the side edge each copy runs on) and its tip."""
    loop = boundary(F2, len(P))
    n = len(loop)
    named = {}
    for nm, c in zip(CNAMES.get(key, []), CORNERS.get(key, [])):
        d = np.linalg.norm(P[loop] - np.array(c[:]), axis=1)
        named[int(np.argmin(d))] = nm
    for c in NOTCHES.get(key, []):
        named[int(np.argmin(np.linalg.norm(P[loop] - np.array(c[:]), axis=1)))] = "notch"
    dup = [k for k in range(n) if sum(np.linalg.norm(P[loop[k]] - P[loop[j]]) < 1e-7 for j in range(n)) > 1]
    if dup:
        z0 = P[loop[dup[0]]][2]
        slit = [k for k in range(n) if abs(P[loop[k]][2] - z0) < 1e-6]
        xs = [P[loop[k]][0] for k in slit]
        for k in slit:
            if abs(P[loop[k]][0] - max(xs)) < 1e-6:
                nbz = [P[loop[(k + s_) % n]][2] for s_ in (-1, 1)]
                far = max(nbz, key=lambda z: abs(z - z0))
                named[k] = "dart_lo" if far < z0 else "dart_hi"
            elif abs(P[loop[k]][0] - min(xs)) < 1e-6:
                named[k] = "dart_tip"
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
            if nxt * 0 + np.linalg.norm(UV[loop[(k + nxt) % n]] - q) >= step * .6:
                pts.append([1000 * q[0], 1000 * q[1], 2])
                last = q
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2
    return dict(points=pts, corners=names, ccw=bool(area > 0))


def mirrored(o):
    """Her right side's piece: x flipped, the points reversed so the outline runs the same way round."""
    mx = max(q[0] for q in o["points"])
    pts = [[mx - q[0], q[1], q[2]] for q in o["points"]]
    first = pts[0]
    rest = pts[1:][::-1]
    cn = o["corners"]
    return dict(points=[first] + rest, corners=[cn[0]] + cn[1:][::-1], ccw=o["ccw"])


OUTL = {}
for _key, (_uv, _p, _f, _st) in PIECES.items():
    _o = outline(_key, _uv, _p, _f)
    OUTL[f"{_key}_l"] = _o
    OUTL[f"{_key}_r"] = mirrored(_o)
    print(f"OUT outline {_key}: {len(_o['points'])} points, corners " + " > ".join(_o["corners"]))
(MDOUT / "outlines.json").write_text(json.dumps(OUTL))


# --- 5. write: OBJs for MD (3D on the form, UVs the flat pattern) and the outlines for the pattern sheet ------------
sheet = {}
for name, (UV, P, F2, strain) in PIECES.items():
    kmt.write_obj(MDOUT / f"{name}_l.obj", P, F2, UV, name.capitalize() + "L")
    Pm = P * np.array([-1, 1, 1])
    UVm = UV.copy()
    UVm[:, 0] = UVm[:, 0].max() - UVm[:, 0]
    kmt.write_obj(MDOUT / f"{name}_r.obj", Pm, [f[::-1] for f in F2], UVm, name.capitalize() + "R")
    loop = boundary(F2, len(P))
    sheet[name] = dict(outline=UV[loop].tolist(), size_cm=[100 * float(UV[:, 0].max()), 100 * float(UV[:, 1].max())],
                       strain_p95=float(np.percentile(np.abs(strain), 95)))
for _n, (_uv, _p, _f, _st) in PIECES.items():
    (MDOUT / f"mesh_{_n}.json").write_text(json.dumps(dict(uv=_uv.tolist(), p=_p.tolist(), f=_f)))
(MDOUT / "pattern.json").write_text(json.dumps(dict(measurements=M, pieces=sheet), indent=1))
for k, v in M.items():
    print("MEAS", k, "=", v if not isinstance(v, float) else round(v, 1))
print("OUT wrote", MDOUT, flush=True)


def strain_map(name):
    """Edge strain by region (3D height, x), to see where the flat piece fights the form."""
    UV, P, F2, _ = PIECES[name]
    E = {(min(a, b), max(a, b)) for f in F2 for a, b in zip(f, f[1:] + f[:1])}
    rows = {}
    for a, b in E:
        d3 = np.linalg.norm(P[a] - P[b])
        s = np.linalg.norm(UV[a] - UV[b]) / max(d3, 1e-12) - 1
        mid = (P[a] + P[b]) / 2
        key = (int((mid[2] + kl.SOLE) * 100 // 2 * 2), int(mid[0] * 100 // 3 * 3))
        rows.setdefault(key, []).append(s)
    zs = sorted({k[0] for k in rows}, reverse=True)
    xs = sorted({k[1] for k in rows})
    print(f"MAP {name}: median edge strain % by pack z (rows, 2 cm) and x (columns, 3 cm)")
    print("MAP  z|x  " +" ".join(f"{x:>5d}" for x in xs))
    for z in zs:
        print(f"MAP {z:5d} " + " ".join(f"{100 * np.median(rows[(z, x)]):+5.0f}" if (z, x) in rows else "    ." for x in xs))


if OPTS.get("map"):
    for _n in OPTS["map"].split(","):
        strain_map(_n)

if OPTS.get("nape"):
    exec(Path(OPTS["nape"]).read_text())
