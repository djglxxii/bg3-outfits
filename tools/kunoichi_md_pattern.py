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
- hem: white, under the panel's hem, from the band's seam to the side; the band laps down over its end.
- back: white, across the bare back at the hem (one piece; the cords lace it to the panels' side edges).
"""
import json

import kunoichi_md_top as kmt
import patternlib as pl     # the moulage steps (references/pattern-drafting.md §4)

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


def hem_bot(a):
    return hem_mid(a) - HEM_W / 2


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
    # down over the hem band: cut level at the garment's bottom edge under the band's seam. Cut along the hem band's own
    # bottom edge, which falls toward the back, the band's free edge ran on round the side and the flat band came out
    # 12 cm longer, bent, +25 % off the form (p95); level, it stays straight.
    z_end = hem_bot(angle_of(PV[0]))
    grid = trim(grid, lambda q, i: q.z - z_end, at_start=False)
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
# The band comes down over the hem band to the garment's bottom edge, its end free; the hem band starts at the band's seam
# and its short inner end is sewn to the band's seam edge below the panel's corner. Until 2026-12-04 the band stopped on
# the hem band's top edge and the hem band ran on under its end; the user, on drape b: "the top half needs to completely
# overlap the bottom ... the top pieces is wrapping down and overlapping the bottom half".
def hem_on_form(a1, n=160, rows=6):
    V = []
    for t in np.linspace(0.0, 1.0, n):
        for k in range(rows + 1):
            f = k / rows
            a0 = angle_at_x(seam_x(HEM_F), HEM_F)
            for _ in range(4):
                z = hem_mid(a0) - HEM_W / 2 + HEM_W * f
                a0 = angle_at_x(seam_x(z), z)
            a = a0 + t * (a1 - a0)
            V.append(at(a, hem_mid(a) - HEM_W / 2 + HEM_W * f))
    F = [(i * (rows + 1) + k, (i + 1) * (rows + 1) + k, (i + 1) * (rows + 1) + k + 1, i * (rows + 1) + k + 1)
         for i in range(n - 1) for k in range(rows)]
    return V, F


HMV, HMF = hem_on_form(side_angle(hem_top(side_angle(HEM_F))))
BKV, BKF = strip_on_form(A_BAND_B, -math.pi - A_BAND_B, n=240)
# The band's lapped end is caught in the hem: its bottom edge is sewn along the other side's hem band's bottom edge, as a
# wrap's overlap is caught in the hem binding. Left free (drape c) its end curled out at her side. The band is drafted on
# her left and laps over her right's hem band, the mirror of this one: so the lap is the band's end mirrored onto this hem.
_HB = [HMV[i * 7] for i in range(160)]


def lap_on_hem(q):
    m = Vector((-q.x, q.y, q.z))
    h = min(_HB, key=lambda h: (h - m).length)
    print(f"OUT lap: band end ({100 * q.x:.1f}, {100 * q.z:.1f}) mirrored lies {1000 * (h - m).length:.1f} mm from the hem "
          f"band's bottom edge at x {100 * h.x:.1f} cm (its side end at {100 * _HB[-1].x:.1f})", flush=True)
    return h


LAP = lap_on_hem(BGRID[-1][0])
lap_on_hem(BGRID[-1][-1])           # the free corner: at the hem band's side end (drape d), so the lap runs to side_bot
CORNERS["hem"] = [HMV[0], HMV[6], HMV[-7], HMV[-1]]
CORNERS["back"] = [BKV[0], BKV[6], BKV[-7], BKV[-1]]
CNAMES["hem"] = ["in_bot", "in_top", "side_bot", "side_top"]
CNAMES["back"] = ["a_bot", "a_top", "b_bot", "b_top"]
NOTCHES["panel"] = [seam_pt(I0)]        # the panel's inner edge: sewn to the band up to here; past it, the strap's end
NOTCHES["band"] = [PV[0]]                # the band's seam edge changes partner here: the panel above, the hem band's end below
NOTCHES["hem"] = [LAP]                   # the other band's lapped end is sewn from here to the side (a notch: MD 2025.2 sews
                                         # whole lines only, has no partial seam, and its tracer splits a line at a notch)


# --- 4. take each piece off the form flat (patternlib.flatten: darts, minimum-stretch unwrap, grain, trued outline) -----
def flatten(name, V, F, cut=None, grain="z"):
    key = name.lower().replace("nodart", "")
    return pl.flatten(name, V, F, darts=[pl.Dart(*d) for d in (cut or [])], grain=grain,
                      iterations=int(OPTS.get("iters", 400)), corners=CORNERS.get(key, []),
                      notches=NOTCHES.get(key, []), height_offset=kl.SOLE,
                      log=lambda s: print(s, flush=True))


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

def outline(key, UV, P, F2):
    """The piece's outline for MD's CreatePatternWithPoints (patternlib.md_outline): the named corners, the notches,
    the dart's mouth (dart_lo / dart_hi, by the side edge each copy runs on) and its tip."""
    return pl.md_outline(UV, P, F2, corners=list(zip(CNAMES.get(key, []), CORNERS.get(key, []))),
                         notches=NOTCHES.get(key, []))


OUTL = {}
for _key, (_uv, _p, _f, _st) in PIECES.items():
    _o = outline(_key, _uv, _p, _f)
    OUTL[f"{_key}_l"] = _o
    OUTL[f"{_key}_r"] = pl.mirror_outline(_o)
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
    loop = pl.boundary_loop(F2)
    sheet[name] = dict(outline=UV[loop].tolist(), size_cm=[100 * float(UV[:, 0].max()), 100 * float(UV[:, 1].max())],
                       strain_p95=float(np.percentile(np.abs(strain), 95)))
for _n, (_uv, _p, _f, _st) in PIECES.items():
    (MDOUT / f"mesh_{_n}.json").write_text(json.dumps(dict(uv=_uv.tolist(), p=_p.tolist(), f=_f)))
(MDOUT / "pattern.json").write_text(json.dumps(dict(measurements=M, pieces=sheet), indent=1))
for k, v in M.items():
    print("MEAS", k, "=", v if not isinstance(v, float) else round(v, 1))
print("OUT wrote", MDOUT, flush=True)


def strain_map(name):
    """Edge strain by region (pack height, x), to see where the flat piece fights the form."""
    UV, P, F2, _ = PIECES[name]
    print(f"MAP {name}: median edge strain % by pack z (rows, 2 cm) and x (columns, 3 cm)")
    for line in pl.strain_table(UV, P, F2, height_offset=kl.SOLE):
        print("MAP " + line)


if OPTS.get("map"):
    for _n in OPTS["map"].split(","):
        strain_map(_n)

if OPTS.get("nape"):
    exec(Path(OPTS["nape"]).read_text())
