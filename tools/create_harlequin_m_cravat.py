"""Harlequin Outfit, Body Type 2 (HUM_M): the cravat. Stage 3.

NOTE (2026-12-09): the workbench's HQM_Waistcoat, HQM_Buttons and HQM_Cravat now come from the Marvelous Designer route
(tools/import_harlequin_m_md_waistcoat.py, then tools/fit_harlequin_m_cravat_motion.py; result r6). Rerunning this script
with --save would overwrite them with the older hand-built cravat.

The plan: projects/harlequin/reference/bt2/pack/pieces.json (v6, piece "cravat"), agreed with the user 2026-12-08; the
user, 2026-12-08: "go ahead with the shirt, cravat and waistcoat". A black silk cravat: a band wrapped once round the
collar, one knot at the throat, two loose tails hanging from it over the shirt front inside the waistcoat's V, ending
about 4 cm above the V point [pack: cravat_end 148.5, waistcoat_v_point 142.3]. Two layers, a rolled hem.

Example first: Larian's HUM_M_CLT_Blacksmith_A_Scarf (a gathered band with a knot and two short tails, at the back of
the neck) and the Sock Hop scarf (tools/create_sock_hop_scarf.py, HUM_F, passed in game: band, knot, hanging ends,
the neck field over every head). This one is built the same way, as three objects in one:
- the band: a soft folded roll (stadium section, T_BAND thick) wrapped round the shirt's standing collar (HQM_Collar,
  tools/create_harlequin_m_shirt.py; Shirt_B's open spread collar left no room for it, stage 3 2026-12-08). Each column
  is the clear placement in the radial section at its azimuth: GAP off the collar, the shirt, the waistcoat and the
  largest of the 32 male heads' necks (tools/measure_harlequin_m_neck.py), nothing above it, as near the neck's axis as
  it goes at its height (ZC). In front of A_UNDER it runs straight to the knot's end, leaning as it does there.
- the knot: a rounded tube across the throat (superellipse section), pinched and leaning at its ends round the band's
  ends, its back GAP in front of the fullest neck and the shirt behind it.
- the tails: each leaves the knot's underside and hangs as cloth does: a taut span from the knot over whatever stands
  out below it (the shirt's placket, the collar's points, the waistcoat's edges), resting on it GAP_TAIL off a field
  that bridges across the tail's width (each row straight across). His right tail lies over his left where they cross.
  Each tail is a sheet T_TAIL thick with a rounded lip (ml.thick_sheet: a rolled hem), cupped CUP in its middle.
Weights: read off the shirt and its collar under each point, top 4, as the waistcoat's.

Objects (collection HQM_Neck, material HQM_Suit, face attribute HQM_Region): HQM_Cravat (40 band, 41 knot, 42 his right
tail, 43 his left tail). Run after tools/create_harlequin_m_shirt.py (it rebuilds the shirt this sits on).

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/create_harlequin_m_cravat.py -- [--save]
Numbers marked [mine] are my choices; [pack] come from pieces.json; [measured] from the meshes.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = ml.MM
NECK = ROOT / "reference/game/workbench/build-harlequin-m-cravat/neck.npz"
REPORT = ROOT / "projects/harlequin/review/bt2/stage3-cravat.json"
COLL, MAT, ATTR = "HQM_Neck", "HQM_Suit", "HQM_Region"
REG = dict(band=40, knot=41, tail_r=42, tail_l=43)

# ---- design ----------------------------------------------------------------------------------------------------------
GAP = 2.0 * MM              # band and knot off the collar, the neck and the shirt [mine]
GAP_TAIL = 1.5 * MM         # tails off what is under them [mine]
T_BAND = 6.0 * MM           # the folded band's thickness: a soft roll of silk [mine]
T_TAIL = 2.0 * MM           # a tail: two layers of silk and its rolled hem [pack: 2 layers; mine]
CUP = 1.5 * MM              # a tail's middle stands this much proud of its edges [mine]
# band centre height and height by azimuth from the front (degrees): over the shirt's standing collar (neckline 1.591
# front, 1.651 side, 1.662 back; top 1.696 at the back [measured, stage-3 shirt report]), covering most of it, and down
# to the knot in front [mine]
ZC = [(34, 1.612), (60, 1.630), (90, 1.655), (135, 1.665), (180, 1.668)]   # its lower edge over the seam
HB = [(34, 20 * MM), (180, 20 * MM)]   # one folded width all round (garment review, top-r2)
T_BAND_IN, H_BAND_IN = 6.0 * MM, 20.0 * MM   # the band's ends as they go into the knot: a soft roll [mine]
A_IN = 22.0                 # the band's last column before the knot's end [mine: the knot's end is at about 20]
A_UNDER = 45.0              # from here round the back the band wraps the collar; in front of it it runs from there to
                            # the knot's end [mine]
N_BAND = 120                # columns round the band
ZK = 1.606                  # the knot's centre: the base of the throat, at the collar's front ends [mine; body's top
                            # edge at the front 1.598, chins 1.650-1.689, measured]
# the knot's ends are open, each fitted round the band's gathered end with 1.2-1.5 mm to spare
KNOT = dict(half_x=24 * MM, hh=17 * MM, hd=13 * MM, end_hh=H_BAND_IN / 2 + 1.2 * MM, end_hd=T_BAND_IN / 2 + 1.5 * MM,
            power=3.0, sides=28, cols=16)
TAIL_END_Z = (1.487, 1.483)  # his right, his left: the tails' lowest corners [pack 148.5; staggered, mine]
TAIL_W = (32 * MM, 48 * MM, 54 * MM)   # width at the knot, at a quarter, at the end [mine, from the source's flare]
TAIL_X = ((-7 * MM, -21 * MM), (7 * MM, 19 * MM))   # each tail's middle at the knot and at its end [mine]
ACROSS, ALONG = 9, 34
CUT = 8 * MM                # the end is cut on a slant: its outer corner this much lower than its inner [mine]

sc = bpy.context.scene
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
shirt = bpy.data.objects["HQM_Shirt"]
coll = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
if coll.name not in sc.collection.children:
    sc.collection.children.link(coll)
for o in list(coll.objects):
    bpy.data.objects.remove(o, do_unlink=True)
report = {}
nf = ml.NeckField(NECK)
assert nf.covers(1.56, 1.71)



def section_pts(L, T):
    """(d off the inner face, h across) round the band's section: a stadium L x T, or a circle when L is no more than T
    (a rolled band), with the stadium's point count and starting point (the inner face's middle, going to -h)."""
    st = ml.stadium(max(L, T), T, 8, arc=4)
    if L > T + 1 * MM:
        return st
    n = len(st)
    return [(T / 2 - T / 2 * math.cos(2 * math.pi * k / n), -T / 2 * math.sin(2 * math.pi * k / n)) for k in range(n)]

def interp(ctrl, a):
    a = abs((a + 180.0) % 360.0 - 180.0)
    xs, ys = zip(*ctrl)
    return float(np.interp(a, xs, ys))


# ---- what is there: the shirt's collar (its stand), the shirt, the waistcoat, the body --------------------------------
sme = shirt.data
# the shirt as its script built it (this script eases its collar out over the band, below: from the built shape each time)
BUILT = np.load(ROOT / "reference/game/workbench/build-harlequin-m-cravat/shirt_built.npy")
assert len(BUILT) == len(sme.vertices), "rerun tools/create_harlequin_m_shirt.py first"
for v, co in zip(sme.vertices, BUILT):
    v.co = Vector(co)
sme.update()
comp, ncomp = ml.loose_parts(sme)
sme.calc_loop_triangles()
SV = [v.co.copy() for v in sme.vertices]
ST = [tuple(t.vertices) for t in sme.loop_triangles]
size = [0] * ncomp
lowz = [9.0] * ncomp
for k, c in enumerate(comp):
    size[c] += 1
    lowz[c] = min(lowz[c], SV[k].z)
cV, cF = ml.world_mesh(bpy.data.objects["HQM_Collar"], True)      # the shirt's standing collar
collar_tree = BVHTree.FromPolygons(cV, cF, all_triangles=True)
shirt_tree = BVHTree.FromPolygons(SV + cV, ST + [tuple(k + len(SV) for k in t) for t in cF], all_triangles=True)
bV, bF = ml.world_mesh(body, True)
body_tree = BVHTree.FromPolygons(bV, bF, all_triangles=True)
wV, wF = ml.world_mesh(bpy.data.objects["HQM_Waistcoat"], True)
wc_tree = BVHTree.FromPolygons(wV, wF, all_triangles=True)
uV, uF = ml.world_mesh(bpy.data.objects["HQM_Buttons"], True)
btn_tree = BVHTree.FromPolygons(uV, uF, all_triangles=True)


AZS = [A_IN + (360.0 - 2 * A_IN) * i / (N_BAND - 1) for i in range(N_BAND)]

# The band is wrapped round the standing collar. Each column is found in the radial section at its azimuth (r, z about
# the neck's centre): a stadium (the band's section) clear of every surface by GAP (the collar, the shirt, the
# waistcoat, the largest neck), in the open: nothing straight above it. It wraps snug, as near the neck's axis as it
# will go at its height.
_win, _wFl = [], []
for _src, (_V, _F) in (("s", (SV, ST)), ("c", (cV, cF)), ("w", (wV, wF))):
    for t in _F:
        if any(1.54 < _V[k].z < 1.72 for k in t):
            _win.append((_src,) + tuple(t))
            _wFl.append(2 if _src == "c" else 0)


def _arz(p):
    cy = nf.cy_at(p.z)
    return math.degrees(math.atan2(p.x, p.y - cy)), math.hypot(p.x, p.y - cy), p.z


_SRC = {"s": SV, "c": cV, "w": wV}
_TRI_ARZ = np.array([[_arz(_SRC[t[0]][k]) for k in t[1:]] for t in _win])   # (n, 3, 3): a, r, z
_TRI_L = np.array(_wFl)
GR = np.arange(0.050, 0.150, 0.0005)
GZ = np.arange(1.570, 1.712, 0.0005)


def section(A):
    """Segments (k, 2, 2) of (r, z) and their labels where the half-plane at azimuth A cuts the shirt and waistcoat."""
    d = (_TRI_ARZ[:, :, 0] - A + 180.0) % 360.0 - 180.0
    segs, labs = [], []
    for i in np.nonzero((d.min(1) < 0) & (d.max(1) > 0) & (np.abs(d).max(1) < 60))[0]:
        pts = []
        for e0, e1 in ((0, 1), (1, 2), (2, 0)):
            a0, a1 = d[i, e0], d[i, e1]
            if (a0 < 0) != (a1 < 0):
                f = a0 / (a0 - a1)
                p0, p1 = _TRI_ARZ[i, e0, 1:], _TRI_ARZ[i, e1, 1:]
                pts.append(p0 + (p1 - p0) * f)
        if len(pts) == 2:
            segs.append(pts)
            labs.append(_TRI_L[i])
    return np.array(segs).reshape(-1, 2, 2), np.array(labs, dtype=int)


def _dist_field(segs, P):
    """Distance from each point P (m, 2) to the nearest segment."""
    out = np.full(len(P), 1.0)
    for c in range(0, len(segs), 64):
        A_, B_ = segs[c:c + 64, 0], segs[c:c + 64, 1]
        AB = B_ - A_
        L2 = np.maximum((AB ** 2).sum(1), 1e-12)
        AP = P[:, None, :] - A_[None]
        t = np.clip((AP * AB[None]).sum(2) / L2[None], 0, 1)
        q = A_[None] + t[..., None] * AB[None]
        out = np.minimum(out, np.sqrt(((P[:, None, :] - q) ** 2).sum(2)).min(1))
    return out


THETAS = np.radians(np.arange(-104.0, -3.0, 4.0))       # the band's tilt in its section: out and down (never flat: its faces keep their side)


def band_fit(A, target=None):
    """(rc, zc, theta, L): the band's section at azimuth A. With a target, the clear placement nearest it."""
    segs, labs = section(A)
    neck = np.array([[nf.rad_at(z, A), z] for z in np.arange(1.55, 1.72, 0.002)])
    segs_all = np.concatenate([segs, np.stack([neck[:-1], neck[1:]], 1)])
    RR, ZZ = np.meshgrid(GR, GZ, indexing="ij")
    P = np.stack([RR.ravel(), ZZ.ravel()], 1)
    D = _dist_field(segs_all, P).reshape(RR.shape)
    # the first surface straight up from each cell
    first = np.full(RR.shape, -1)
    best = np.full(RR.shape, 9.0)
    for (p0, p1), lab in zip(segs, labs):
        if abs(p1[0] - p0[0]) < 1e-9:
            continue
        lo, hi = sorted((p0[0], p1[0]))
        i0, i1 = np.searchsorted(GR, lo), np.searchsorted(GR, hi)
        for i in range(i0, i1):
            zs = p0[1] + (p1[1] - p0[1]) * (GR[i] - p0[0]) / (p1[0] - p0[0])
            m = (GZ < zs) & (zs < best[i])
            best[i, m] = zs
            first[i, m] = lab
    nr = np.array([nf.rad_at(z, A) for z in GZ])
    masks = [(first == -1) & (RR > nr[None, :])]       # in the open: nothing above it, outside the neck
    zc_want = interp(ZC, A)
    L0 = interp(HB, A)
    need = T_BAND / 2 + GAP
    for ok in masks:
        for L in (L0, 0.85 * L0, 0.7 * L0, 0.55 * L0):
            core = max(L - T_BAND, 0.0)
            cand = []
            for th in (THETAS if core > 0 else THETAS[-1:]):     # a round band has no tilt
                u = np.array([math.cos(th), math.sin(th)])
                src = (D >= need) & ok
                good = src.copy()
                for s in np.linspace(-core / 2, core / 2, 9) if core > 0 else ():
                    di, dj = int(round(s * u[0] / 0.0005)), int(round(s * u[1] / 0.0005))
                    sh = np.zeros_like(good)
                    xs, xe = max(0, -di), min(len(GR), len(GR) - di)
                    ys, ye = max(0, -dj), min(len(GZ), len(GZ) - dj)
                    if xs >= xe or ys >= ye:
                        good[:] = False
                        break
                    sh[xs:xe, ys:ye] = src[xs + di:xe + di, ys + dj:ye + dj]
                    good &= sh
                ii, jj = np.nonzero(good)
                for i, j in zip(ii, jj):
                    cand.append((GR[i], GZ[j], th))
            if cand:
                C = np.array(cand)
                if target is None:
                    # wrapped snug: as near the neck's axis as it will go, at its height (under the fall: up against
                    # the stand)
                    cost = C[:, 0] + 2.0 * np.abs(C[:, 1] - zc_want)
                else:
                    cost = np.hypot(C[:, 0] - target[0], C[:, 1] - target[1]) + 0.01 * np.abs(C[:, 2] - target[2])
                k = int(np.argmin(cost))
                return float(C[k, 0]), float(C[k, 1]), float(C[k, 2]), L
            if core == 0:
                break
    raise RuntimeError(f"no room for the band at azimuth {A:.0f}")


# the knot's frame: centred on the throat, in front of it
# its back GAP in front of whatever is under it: the throat, the shirt's opening and the collar's front ends
yk_front = max(nf.cy_at(_z) + max(nf.rad_at(_z, _a) * math.cos(math.radians(_a)) for _a in (-15, -8, 0, 8, 15))
               for _z in np.linspace(ZK - KNOT["hh"], ZK + KNOT["hh"], 9))   # the fullest neck behind the knot
for _x in np.linspace(-0.8 * KNOT["half_x"], 0.8 * KNOT["half_x"], 9):
    for _z in np.linspace(ZK - 0.7 * KNOT["hh"], ZK + 0.7 * KNOT["hh"], 7):
        _h = shirt_tree.ray_cast(Vector((_x, 0.4, _z)), Vector((0, -1, 0)), 1.0)
        if _h[0] is not None:
            yk_front = max(yk_front, _h[0].y)
YK = yk_front + GAP + KNOT["hd"]
KC = Vector((0.0, YK, ZK))
report["knot_centre"] = [round(c, 4) for c in KC]
_fold = [abs((a + 180.0) % 360.0 - 180.0) for a in AZS]
fits = [band_fit(a) if f >= A_UNDER else None for a, f in zip(AZS, _fold)]
# in front: from the knot's end (its gathered section upright, H_BAND_IN tall) to the first column under the fall, a
# straight blend in the section, each column then the clear placement nearest it
_ke = Vector((KNOT["half_x"] + 4 * MM, YK, ZK))
_ke_r = math.hypot(_ke.x, _ke.y - nf.cy_at(ZK))
_ke_a = math.degrees(math.atan2(_ke.x, _ke.y - nf.cy_at(ZK)))
report["knot_end_azimuth"] = round(_ke_a, 1)
_iu = [i for i, f in enumerate(_fold) if f >= A_UNDER]
for i, (a, f) in enumerate(zip(AZS, _fold)):
    if fits[i] is not None:
        continue
    j = _iu[0] if a < 180 else _iu[-1]
    t = (f - _ke_a) / (_fold[j] - _ke_a)
    t = min(max(t, 0.0), 1.0)
    tgt = np.array([_ke_r, ZK, fits[j][2]]) * (1 - t) + np.array(fits[j][:3]) * t
    fits[i] = band_fit(a, tgt)
fits = np.array(fits)
for _ in range(2):                                     # smooth round the neck, then the clear placement nearest that
    sm = fits.copy()
    for _k in range(6):
        sm[1:-1, :3] = (sm[:-2, :3] + sm[1:-1, :3] + sm[2:, :3]) / 3
    fits = np.array([band_fit(a, sm[i]) for i, a in enumerate(AZS)])
report["band_width_mm_min"] = round(float(fits[:, 3].min()) / MM, 1)
lines = []
for rc, zc, th, L in fits:
    u = np.array([math.cos(th), math.sin(th)])
    p_in, p_out = np.array([rc, zc]) - u * L / 2, np.array([rc, zc]) + u * L / 2
    lo, hi = (p_out, p_in) if p_out[1] < p_in[1] else (p_in, p_out)
    t = (hi - lo) / np.linalg.norm(hi - lo)
    nrm = np.array([t[1], -t[0]])
    if nrm[0] < 0:
        nrm = -nrm
    lo, hi = lo - nrm * T_BAND / 2, hi - nrm * T_BAND / 2   # the inner face: band_point builds out from it
    lines.append((lo[1], lo[0], hi[1], hi[0]))
lines = np.array(lines)


def band_point(a, z0, r0, z1, r1, d, h01):
    """A point of the band: h01 in [-0.5, 0.5] across it, d out from its inner face (normal to its inner line)."""
    z = (z0 + z1) / 2 + h01 * (z1 - z0)
    r = (r0 + r1) / 2 + h01 * (r1 - r0)
    t = Vector((r1 - r0, z1 - z0)).normalized()        # along the line in (r, z)
    nrm = Vector((t.y, -t.x))                          # outward in (r, z)
    if nrm.x < 0:
        nrm = -nrm
    r, z = r + nrm.x * d, z + nrm.y * d
    ar = math.radians(a)
    return Vector((r * math.sin(ar), nf.cy_at(z) + r * math.cos(ar), z))



grid = []
for i, a in enumerate(AZS):
    z0, r0, z1, r1 = lines[i]
    L = math.hypot(z1 - z0, r1 - r0)
    col = []
    for d, h in section_pts(L, T_BAND):       # (d off the inner face, h across), the same count every column
        col.append(band_point(a, z0, r0, z1, r1, d, h / L))
    grid.append(col)
# its two ends go on into the knot: from the band at A_IN to just outside the knot's open end, then along the knot's
# axis into it, gathered to H_BAND_IN x T_BAND_IN (the same section points, inner face to the back)
# the knot's ends lean as the band does where it leaves the collar for the knot (its tilt in the section there), so the
# band runs into the knot without twisting
TH_END = float(np.mean([fits[_iu[0]][2], fits[_iu[-1]][2]]))
AL_END = TH_END + math.pi / 2                          # the end's turn from upright, in the (out, up) plane
report["knot_end_tilt_deg"] = round(math.degrees(AL_END), 1)


def _turn(yy, zz, al):
    return yy * math.cos(al) - zz * math.sin(al), yy * math.sin(al) + zz * math.cos(al)


def knot_section(x):
    out = []
    for d, h in section_pts(H_BAND_IN, T_BAND_IN):
        yy, zz = _turn(d - T_BAND_IN / 2, h, AL_END)
        out.append(Vector((x, YK + yy, ZK + zz)))
    return out


for side, i_end in ((1, 0), (-1, -1)):              # (the left end's sections go in first: index the right from the end)
    start = grid[i_end]
    nxt = grid[i_end + side]                           # the next column round the neck, for the band's direction
    c0 = sum(start, Vector()) / len(start)
    tan = (c0 - sum(nxt, Vector()) / len(nxt)).normalized()   # on toward the front
    k_out = knot_section(side * (KNOT["half_x"] + 4 * MM))
    c2 = sum(k_out, Vector()) / len(k_out)
    c1 = c0 + tan * (c2 - c0).length * 0.5
    ext = []
    for s_ in (0.2, 0.4, 0.6, 0.8):
        c = c0 * (1 - s_) ** 2 + c1 * 2 * s_ * (1 - s_) + c2 * s_ ** 2   # a curve on from the band to the knot's end
        f = ml.smoothstep(0.0, 1.0, s_)
        ext.append([c + (a_ - c0).lerp(b_ - c2, f) for a_, b_ in zip(start, k_out)])
    ext += [k_out, knot_section(side * (KNOT["half_x"] - 2 * MM)), knot_section(side * (KNOT["half_x"] - 9 * MM))]
    if side == 1:
        grid = list(reversed(ext)) + grid
    else:
        grid = grid + ext
band = ml.strip_part(grid, REG["band"], caps=True)
ml.outward(band)

# ---- the knot ------------------------------------------------------------------------------------------------------
kp = ml.Part()
kgrid = []
for i in range(KNOT["cols"] + 1):
    u = -1.0 + 2.0 * i / KNOT["cols"]
    x = u * KNOT["half_x"]
    pinch = ml.smoothstep(0.55, 1.0, abs(u))
    hh = KNOT["hh"] + (KNOT["end_hh"] - KNOT["hh"]) * pinch
    hd = KNOT["hd"] + (KNOT["end_hd"] - KNOT["hd"]) * pinch
    ring = []
    for j in range(KNOT["sides"]):
        th = 2 * math.pi * j / KNOT["sides"]
        c, s = math.cos(th), math.sin(th)
        e = 2.0 / KNOT["power"]
        yy = hd * math.copysign(abs(c) ** e, c)
        zz = hh * math.copysign(abs(s) ** e, s)
        # a soft twist across the knot: its wrap leans, as a tied knot's does [mine]
        zz += 2.0 * MM * u * max(c, 0.0)     # (the front only: its back stays clear of the tails' tops)
        yy, zz = _turn(yy, zz, AL_END * pinch)          # its ends lean with the band going in
        ring.append(Vector((x, YK + yy, ZK + zz)))
    kgrid.append(ring)
knot = ml.strip_part(kgrid, REG["knot"], caps=False)   # open ends: the band goes in
ml.outward(knot)

# ---- the tails -----------------------------------------------------------------------------------------------------
UNDER = [shirt_tree, wc_tree, btn_tree, body_tree]


def front_y(x, z):
    """The frontmost surface (largest y) at (x, z) of what the tails lie on."""
    best = -1.0
    for t in UNDER:
        h = t.ray_cast(Vector((x, 0.5, z)), Vector((0, -1, 0)), 0.8)
        if h[0] is not None:
            best = max(best, h[0].y)
    return best


ZT0 = ZK - KNOT["hh"] - 2.2 * MM        # where a tail leaves the knot: just under its underside (its rolled hem rises 1.8 mm)
tails = []
for k, (tag, (x0, x1)) in enumerate(((REG["tail_r"], TAIL_X[0]), (REG["tail_l"], TAIL_X[1]))):
    z_end = TAIL_END_Z[k]
    zs = np.linspace(ZT0, z_end, ALONG)
    rows = []
    for i, z in enumerate(zs):
        s = (ZT0 - z) / (ZT0 - z_end)
        w = np.interp(s, (0.0, 0.25, 1.0), TAIL_W)
        xc = x0 + (x1 - x0) * s
        xs = np.linspace(xc - w / 2, xc + w / 2, ACROSS)
        rows.append((z, xs))
    # the surface under each row, bridged across the row (each row straight across, as the cloth spans its width)
    under = np.array([max(front_y(x, z) for x in np.linspace(xs[0] - 2 * MM, xs[-1] + 2 * MM, 13)) for z, xs in rows])
    # hung from the knot: the tail's back is on or in front of the line from where it leaves the knot to every point of
    # the surface lower down (a taut span over what stands out), and never behind the knot's front at the top
    y0 = YK - T_TAIL / 2
    back = under + GAP_TAIL
    yb = np.zeros(len(zs))
    for i, z in enumerate(zs):
        if i == 0:
            yb[i] = max(y0, back[0])
            continue
        best = back[i]
        for j in range(i, len(zs)):
            # the straight line from the knot (ZT0, y0) through the surface point (zs[j], back[j]) at height z
            f = (ZT0 - z) / (ZT0 - zs[j])
            best = max(best, y0 + (back[j] - y0) * f) if j > i else best
        yb[i] = max(best, back[i])
    rows_pts = []
    for (z, xs), y in zip(rows, yb):
        rows_pts.append([Vector((x, y, z)) for x in xs])
    tails.append((tag, rows_pts))

# the cup: each tail's middle stands proud of its edges
for _tag, rows_pts in tails:
    for i in range(ALONG):
        for j in range(ACROSS):
            u = 2 * j / (ACROSS - 1) - 1
            rows_pts[i][j].y += CUP * (1 - u * u) * ml.smoothstep(0.0, 0.15, i / (ALONG - 1))
# his right tail (x < 0) lies over his left where they overlap: lifted T_TAIL + 0.8 mm there, eased off over 10 mm
r_rows = tails[0][1]
l_rows = tails[1][1]
lifted = 0
for i in range(ALONG):
    l_xmin = l_rows[i][0].x
    for j, p in enumerate(r_rows[i]):
        over = ml.smoothstep(l_xmin - 10 * MM, l_xmin, p.x)
        if over > 0:
            yl = l_rows[i][0].y if p.x <= l_rows[i][0].x else np.interp(p.x, [q.x for q in l_rows[i]], [q.y for q in l_rows[i]])
            need = yl + T_TAIL + 2.0 * MM
            if p.y < need:
                p.y = p.y + (need - p.y) * over
                lifted += 1
report["tail_points_lifted_over"] = lifted

tail_parts = []
for tag, rows_pts in tails:
    # the end cut on a slant: the outer corner lower (the outer side is the far side from the middle)
    n_r, n_c = len(rows_pts), ACROSS
    outer_right = rows_pts[-1][-1].x > 0
    for j in range(n_c):
        f = j / (n_c - 1) if outer_right else 1 - j / (n_c - 1)
        dz = CUT * (f - 0.5)
        for i in range(n_r):
            s = i / (n_r - 1)
            rows_pts[i][j].z -= dz * s ** 3
    p = ml.Part()
    verts = [v for row in rows_pts for v in row]
    faces = [(i * n_c + j, i * n_c + j + 1, (i + 1) * n_c + j + 1, (i + 1) * n_c + j)
             for i in range(n_r - 1) for j in range(n_c - 1)]
    p.add(verts, faces, [tag] * len(faces))
    # faces wound toward the front (the sheet is the tail's back; thick_sheet builds outward)
    ml.outward(p)
    nrm = ml.sheet_normals(p.verts, p.faces)
    if sum(n.y for n in nrm) < 0:
        p.faces = [tuple(reversed(f)) for f in p.faces]
    thick, _side = ml.thick_sheet(p, T_TAIL, lip=4)
    tail_parts.append(thick)

part = ml.Part()
for pp in [band, knot] + tail_parts:
    part.add(pp.verts, pp.faces, pp.tags)
ml.tidy(part)

# ---- weights: the shirt's, read off the shirt under each point ------------------------------------------------------
# (the shirt and its collar: shirt_tree holds both, the collar's triangles after the shirt's)
_cob = bpy.data.objects["HQM_Collar"]
gi = {g.index: g.name for g in shirt.vertex_groups}
cgi = {g.index: g.name for g in _cob.vertex_groups}
s_w = [{gi[g.group]: g.weight for g in v.groups} for v in sme.vertices]
s_w += [{cgi[g.group]: g.weight for g in v.groups} for v in _cob.data.vertices]
WV = SV + cV
WT = ST + [tuple(k + len(SV) for k in t) for t in cF]


def shirt_w(p):
    q, n, fi, d = shirt_tree.find_nearest(p)
    a, b, c = (WV[k] for k in WT[fi])
    v0, v1, v2 = b - a, c - a, q - a
    d00, d01, d11 = v0.dot(v0), v0.dot(v1), v1.dot(v1)
    d20, d21 = v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01 or 1e-12
    l1 = (d11 * d20 - d01 * d21) / den
    l2 = (d00 * d21 - d01 * d20) / den
    acc = {}
    for k, wt in zip(WT[fi], (1 - l1 - l2, l1, l2)):
        for g, x in s_w[k].items():
            acc[g] = acc.get(g, 0) + x * max(wt, 0)
    best = sorted(acc.items(), key=lambda e: -e[1])[:4]
    tot = sum(w for _, w in best) or 1.0
    return {g: w / tot for g, w in best if w / tot > 1e-3}


mat = bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
ob, ntri = ml.make_object("HQM_Cravat", part, COLL, MAT, tag_attr=ATTR)
for v in ob.data.vertices:
    for g, w in shirt_w(ob.matrix_world @ v.co).items():
        (ob.vertex_groups.get(g) or ob.vertex_groups.new(name=g)).add([v.index], w, "REPLACE")
ob.parent = rig
ob.modifiers.new("Armature", "ARMATURE").object = rig

# ---- report --------------------------------------------------------------------------------------------------------
names = ["HQM_Cravat", "HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in names}
own, pairs = ml.crossings({"HQM_Cravat": meshes["HQM_Cravat"], "HQM_Shirt": meshes["HQM_Shirt"]})
_, pairs2 = ml.crossings(meshes, against=names[1:])
report["crossings"] = dict(own=own, with_suit={f"{a}|{b}": v for (a, b), v in pairs2.items() if v})


def where(a, b):
    Va, Fa = meshes[a]
    Vb, Fb = meshes[b]
    ta = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
    tb = BVHTree.FromPolygons(Vb, Fb, all_triangles=True)
    pr = ta.overlap(tb) if a != b else [(p_, q_) for p_, q_ in ta.overlap(ta) if p_ < q_ and not set(Fa[p_]) & set(Fa[q_])]
    cl = {}
    for p_, q_ in pr:
        c = sum((Va[k] for k in Fa[p_]), Vector()) / 3
        key = tuple(int(round(x * 100)) for x in c)
        cl[key] = cl.get(key, 0) + 1
    return sorted(cl.items(), key=lambda e: -e[1])[:10]


report["where"] = {f"HQM_Cravat|{b}": where("HQM_Cravat", b) for b in names}
def tri(pp):
    return [tuple(pp.verts[k] for k in (f[0], f[i], f[i + 1])) for f in pp.faces for i in range(1, len(f) - 1)]


def as_mesh(pp):
    V, F = [], []
    for t in tri(pp):
        F.append((len(V), len(V) + 1, len(V) + 2))
        V += list(t)
    return V, F


_pm = {"band": as_mesh(band), "knot": as_mesh(knot), "tail_r": as_mesh(tail_parts[0]), "tail_l": as_mesh(tail_parts[1])}
_o, _p0 = ml.crossings(_pm)
_pm.update({n: meshes[n] for n in names[1:]})
_, _p = ml.crossings(_pm, against=names[1:])
_p.update(_p0)
report["crossings_by_part"] = dict(own={k: v for k, v in _o.items() if v},
                                   pairs={f"{a}|{b}": v for (a, b), v in _p.items() if v and a not in names[1:]})
def where_own(V, F):
    t = BVHTree.FromPolygons(V, F, all_triangles=True)
    sets = ml.keyed(V, F)
    cl = {}
    for p_, q_ in t.overlap(t):
        if p_ < q_ and not (sets[p_] & sets[q_]):
            c = sum((V[k] for k in F[p_]), Vector()) / 3
            key = tuple(int(round(x * 200)) * 5 for x in c)
            cl[key] = cl.get(key, 0) + 1
    return sorted(cl.items(), key=lambda e: -e[1])[:10]


report["where_band_own_mm"] = where_own(*_pm["band"])
report["triangles"] = ntri
cV = meshes["HQM_Cravat"][0]
_nc = min(((nf.clearance(p), p) for p in cV if 1.57 < p.z < 1.71), key=lambda e: e[0])
report["neck_clearance_mm_min"] = dict(mm=round(_nc[0] / MM, 2), at_cm=[round(c * 100, 1) for c in _nc[1]])
report["tail_lowest_z"] = round(min(p.z for p in cV), 4)
report["band_z_back"] = [round(lines[N_BAND // 2][0], 4), round(lines[N_BAND // 2][2], 4)]
print("OUT", json.dumps(report))
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
# every piece of the top: weights summing to 1 (blending left a few at 0.9987-0.999; the export gate wants 1e-3)
renormed = {}
for _c in ("HQM_Top", "HQM_Neck"):
    for _o in bpy.data.collections[_c].objects:
        _k = 0
        for _v in _o.data.vertices:
            _t = sum(g.weight for g in _v.groups)
            if _t > 0 and abs(_t - 1.0) > 1e-5:
                for g in _v.groups:
                    g.weight /= _t
                _k += 1
        renormed[_o.name] = _k
print("OUT renormalised", renormed)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
