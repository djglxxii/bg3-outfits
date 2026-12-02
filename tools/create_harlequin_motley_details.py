"""Harlequin Outfit, stage 3b: the Motley's overlaid band and gold piping (HUM_F).

Run after tools/create_harlequin_motley.py (it reads HQ_Motley and the outline that script saves).

What it builds [layout measured on the approved painted front, reference/game/harlequin/refpack/out/front.png, at
1.3 px/mm, then drawn as clean lines: mine]:
- HQ_Band: the pinstriped band laid over the black half (her right, x < 0), BAND_T proud of the shell. A strip
  BAND_W wide rising at BAND_DEG from her right hip to the centre, where it ends in a step: its lower part stops at
  the centre and its upper part runs STEP further (corners A, B, C, D below). At her right it ends under the leg
  line's piping.
- HQ_Piping: flat gold piping PIPE_W wide and PIPE_T proud, lying on the surface: round the neck line (one loop:
  V, cups, side openings, hip band, back), along each leg line above PIPE_LEG_Z (between the thighs the edge stays
  thin), round the band's free edges, the line across the purple half from the band's corner to the side opening,
  and the centre seams (front above and below the band, back).

Positions on the front are (a, z): a is the distance from the front midline along the shell at height z (so a is
x near the middle and grows round the side), z the height. Her left is +x (the workbench is mirror-handed).

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/create_harlequin_motley_details.py -- [--save]
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
# The band, its edging, the line across the purple half and the centre seams are painted in the Motley's texture
# (tools/texture_harlequin.py) since 1.0.0.5: as raised strips their ends stopped 2-3 mm short of each other and showed in
# game as "disconnected gold strands" (the user, 2026-12-01: "paint the interior lines and the band"). --raised builds
# them as geometry again. The piping round the outer edges stays geometry: the straps grow from it.
PAINT = "--raised" not in ARGS
MM = 0.001
T0 = time.time()
XLIM = 0.16

# --- the band [measured on the painted front, cleaned: mine] -----------------------------------------
BAND_DEG = 40.0                       # the band's rise toward the centre
A, B, C, D = (20, 1250), (43, 1222), (6, 1180), (27, 1155)     # the stepped end, (a mm, z mm), top to bottom
BAND_T = 0.8 * MM                     # the band's cloth over the shell [mine]
BAND_ROWS = 5.5 * MM
BAND_COLS = 40
EDGE_GAP = 4.6 * MM                   # the band stops this far inside the leg line, under its piping
# --- piping [mine] ------------------------------------------------------------------------------------
PIPE_W, PIPE_T = 4.0 * MM, 1.0 * MM
PIPE_OFFS = (-2.0 * MM, -0.9 * MM, 0.9 * MM, 2.0 * MM)
PIPE_THICK = [0.35 * MM, PIPE_T, PIPE_T, 0.35 * MM]
PIPE_LIFT = 0.4 * MM                  # off the cloth: at 0.15 the piping sank 0.5-1.2 mm into the shell in poses
PIPE_IN = 2.3 * MM                    # the piping's centre inside an edge
PIPE_STEP = 3.0 * MM
PIPE_LEG_Z = 1.00                     # the leg line's piping stops here, above the thin edge between the thighs
BUTT = 0.5 * MM                       # a piping that ends at another stops this short of it
CHEVRON_TO = (108, 1319)              # the purple half's line runs from A toward this point
SEAM_FRONT_Z = 0.985                  # the centre front seam's lower end
SEAM_BACK_Z = 1.000

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
motley = bpy.data.objects["HQ_Motley"]
SECTIONS = ml.BodySections(body)
_axis = {}


def torso_axis(z):
    key = round(z, 3)
    if key not in _axis:
        _axis[key] = ml.poly_centroid(SECTIONS.hull(key, XLIM))[1]
    return Vector((0.0, _axis[key], z))


# --- the Motley: its outer cloth (shell and binding band) and everything --------------------------------
me = motley.data
me.calc_loop_triangles()
MW = motley.matrix_world
MV = [MW @ v.co for v in me.vertices]
tag = me.attributes["HQ_Region"].data
all_tris = [tuple(t.vertices) for t in me.loop_triangles]
shell_tris = [tuple(t.vertices) for t in me.loop_triangles if tag[t.polygon_index].value in (1, 2)]
shell = BVHTree.FromPolygons(MV, shell_tris, all_triangles=True)
whole = BVHTree.FromPolygons(MV, all_tris, all_triangles=True)


def outward(p, n):
    return n if n.dot(p - torso_axis(min(max(p.z, 0.95), 1.5))) > 0 else -n


def surf(p, tree=None):
    loc, nrm, _, _ = (tree or shell).find_nearest(p)
    return loc, outward(loc, nrm)


_rows = {}


def arc_row(z):
    """The shell's left front at height z: (arc length from the midline, point) round from the front."""
    key = round(z, 4)
    if key not in _rows:
        o = torso_axis(z)
        pts, arcs = [], []
        for deg in np.arange(180.0, 60.0, -0.5):
            loc = shell.ray_cast(o, ml.pdir(math.radians(float(deg))), 0.6)[0]
            if loc is None:
                if pts:
                    break
                continue
            arcs.append(arcs[-1] + (loc - pts[-1]).length if pts else 0.0)
            pts.append(loc)
        _rows[key] = (np.array(arcs), pts)
    return _rows[key]


def S(a, z):
    """The shell point at (a, z) in metres, or None past the shell's edge."""
    arcs, pts = arc_row(z)
    aa = abs(a)
    if not pts or aa > arcs[-1]:
        return None
    i = min(int(np.searchsorted(arcs, aa)), len(pts) - 1)
    if i == 0:
        p = pts[0].copy()
    else:
        w = (aa - arcs[i - 1]) / max(arcs[i] - arcs[i - 1], 1e-9)
        p = pts[i - 1].lerp(pts[i], w)
    if a < 0:
        p.x = -p.x
    return p


def cast(a, z, front=True):
    s = 1.0 if front else -1.0
    return shell.ray_cast(Vector((a, 0.6 * s, z)), Vector((0.0, -s, 0.0)), 1.2)[0]


# --- the outline (both halves), for distances to the edge ------------------------------------------------
OUT = json.loads((ROOT / "reference/game/workbench/build-harlequin/motley-outline.json").read_text(encoding="utf-8"))
NECK = [Vector(p) for p in OUT["neck"]]
LEG = [Vector(p) for p in OUT["leg"]]


def dense(pts, closed, step=1.0 * MM):
    out = []
    src = pts + [pts[0]] if closed else pts
    for p, q in zip(src, src[1:]):
        n = max(1, int((q - p).length / step))
        out += [p.lerp(q, k / n) for k in range(n)]
    return out


edge_pts = dense(NECK, False) + dense(LEG, True)
edge_pts += [Vector((-p.x, p.y, p.z)) for p in edge_pts]
ekd = KDTree(len(edge_pts))
for i, p in enumerate(edge_pts):
    ekd.insert(p, i)
ekd.balance()


def edge_dist(p):
    return ekd.find(p)[2]


# =============================================================================== the band
K = math.tan(math.radians(BAND_DEG))
CS, SN = math.cos(math.radians(BAND_DEG)), math.sin(math.radians(BAND_DEG))
O_BAND = np.array(D, float)


# The band runs toward her right (a falling) and down. Its frame: p along the band toward the centre and up
# (+a, +z at BAND_DEG... on her right half a is negative, so p grows as a grows), q across it, up and to her right.
def pq_of(az):
    d = np.array(az, float) - O_BAND
    return np.array([d[0] * CS + d[1] * SN, -d[0] * SN + d[1] * CS])


def az_of(p, q):
    return O_BAND + np.array([p * CS - q * SN, p * SN + q * CS])


# The picture's band is on her right: mirror the corners' a (the picture's x is the workbench's x; her right is x < 0).
# In the picture the band rises toward the centre from the picture's left, so along +a. A-D above are picture mm.
PA, PB, PC, PD = (pq_of(v) for v in (A, B, C, D))
BAND_W = float(PA[1])
END = [PD, PC, PB, PA]                 # the stepped end, by rising q


def p_right(q):
    qs = [v[1] for v in END]
    ps = [v[0] for v in END]
    return float(np.interp(q, qs, ps))


def band_point(p, q):
    """(shell point, normal) at band coordinates (mm), or None off the shell."""
    a, z = az_of(p, q)
    pt = S(a * MM, z * MM)
    if pt is None:
        return None
    return surf(pt)


def p_left(q):
    """The band's end toward her right hip at row q: EDGE_GAP inside the outline."""
    p = p_right(q) - 4.0
    last = p
    while True:
        r = band_point(p, q)
        if r is None or edge_dist(r[0]) < EDGE_GAP:
            break
        last = p
        p -= 2.0
        assert p > -400, "the band's row never reaches the outline"
    lo, hi = p, last                   # lo fails, hi holds
    for _ in range(12):
        m = 0.5 * (lo + hi)
        r = band_point(m, q)
        if r is None or edge_dist(r[0]) < EDGE_GAP:
            lo = m
        else:
            hi = m
    return hi


qs = sorted(set([0.0, float(PC[1]), float(PB[1]), BAND_W]
                + list(np.linspace(0.0, float(PC[1]), max(2, round(PC[1] * MM / BAND_ROWS) + 1)))
                + list(np.linspace(float(PC[1]), float(PB[1]), 13))
                + list(np.linspace(float(PB[1]), BAND_W, max(2, round((BAND_W - PB[1]) * MM / BAND_ROWS) + 1)))))
qs = [q for i, q in enumerate(qs) if i == 0 or q - qs[i - 1] > 1e-6]
grid_top, grid_bot = [], []
LEFT = {}
for q in qs:
    pl, pr = p_left(q), p_right(q)
    LEFT[q] = pl
    row_t, row_b = [], []
    for j in range(BAND_COLS + 1):
        pt, n = band_point(pl + (pr - pl) * j / BAND_COLS, q)
        row_t.append(pt + n * BAND_T)
        row_b.append(pt + n * 0.45 * MM)
    grid_top.append(row_t)
    grid_bot.append(row_b)
band = ml.Part()
nr, nc = len(qs), BAND_COLS + 1
bv = [p for row in grid_top for p in row]
bf = []
for i in range(nr - 1):
    for j in range(nc - 1):
        bf.append((i * nc + j, i * nc + j + 1, (i + 1) * nc + j + 1, (i + 1) * nc + j))
cen = sum(bv, Vector()) / len(bv)
out_n = outward(cen, Vector((0, 1, 0)))
if ml.newell(bv, list(bf[0])).dot(out_n) < 0:
    bf = [tuple(reversed(f)) for f in bf]
band.add(bv, bf, [1] * len(bf))
ring_t = ([grid_top[0][j] for j in range(nc)] + [grid_top[i][nc - 1] for i in range(1, nr)]
          + [grid_top[nr - 1][j] for j in range(nc - 2, -1, -1)] + [grid_top[i][0] for i in range(nr - 2, 0, -1)])
ring_b = ([grid_bot[0][j] for j in range(nc)] + [grid_bot[i][nc - 1] for i in range(1, nr)]
          + [grid_bot[nr - 1][j] for j in range(nc - 2, -1, -1)] + [grid_bot[i][0] for i in range(nr - 2, 0, -1)])
m_ = len(ring_t)
wv = ring_t + ring_b
wf = []
for i in range(m_):
    k = (i + 1) % m_
    f = [i, k, m_ + k, m_ + i]
    mid_ = (wv[i] + wv[k]) / 2
    if ml.newell(wv, f).dot(mid_ - cen) < 0:
        f.reverse()
    wf.append(tuple(f))
band.add(wv, wf, [2] * len(wf))
band_obj, band_tris = ml.make_object("HQ_Band", band, "HQ_Motley", "HQ_Motley", tag_attr="HQ_Region", sharp_tags=((1, 2),))
BVb, BFb = ml.world_mesh(band_obj, triangles=True)
band_tree = BVHTree.FromPolygons(BVb, BFb, all_triangles=True)
band_top = BVHTree.FromPolygons(bv, [f for q_ in bf for f in ((q_[0], q_[1], q_[2]), (q_[0], q_[2], q_[3]))], all_triangles=True)
print(f"OUT band: {nr} rows x {nc}, width {BAND_W:.1f} mm, step {PB[0] - PC[0]:.1f} mm, left end p {min(LEFT.values()):.0f}"
      f"..{max(LEFT.values()):.0f} mm; {band_tris} triangles ({time.time() - T0:.0f} s)")

# =============================================================================== piping
TREES = [whole] if PAINT else [whole, band_tree]
PIPES = ml.Part()
LIFTS = {}


def add_pipe(name, secs, mirror=False):
    V, F, lift, _ = ml.lay_strap(secs, TREES, PIPE_THICK, lift=PIPE_LIFT, rounds=30)
    part = ml.Part()
    part.add(V, F, [3] * len(F))
    PIPES.extend(part)
    if mirror:
        PIPES.extend(part.mirrored())
    LIFTS[name] = lift


def resample2(poly, step):
    """A 2D polyline's points every ~step, its corners kept. Returns [(point, is_corner)]."""
    out = []
    for i, (p, q) in enumerate(zip(poly, poly[1:])):
        p, q = np.array(p, float), np.array(q, float)
        n = max(1, int(round(np.linalg.norm(q - p) / step)))
        for k in range(n):
            out.append(p + (q - p) * k / n)
    out.append(np.array(poly[-1], float))
    return out


def sections2(poly, to3d, step=PIPE_STEP / MM):
    """Sections of a piping along a 2D polyline (mm), mitred at its corners; to3d maps a 2D point to
    (surface point, normal) or None."""
    pts = resample2(poly, step)
    secs = []
    for i, p in enumerate(pts):
        d0 = pts[i] - pts[i - 1] if i > 0 else pts[1] - pts[0]
        d1 = pts[i + 1] - pts[i] if i < len(pts) - 1 else d0
        d0, d1 = d0 / np.linalg.norm(d0), d1 / np.linalg.norm(d1)
        t = d0 + d1
        t /= np.linalg.norm(t)
        side = np.array([t[1], -t[0]])                    # right of travel
        scale = 1.0 / max(0.45, float(t @ d0))
        sec = []
        for off in PIPE_OFFS:
            r = to3d(p + side * (off / MM) * scale)
            if r is None:
                sec = None
                break
            sec.append(r)
        if sec is None:
            break
        secs.append(sec)
    return secs


def inset_right(poly, d):
    """An open 2D polyline moved d to the right of travel, its corners where the moved lines meet."""
    lines = []
    for p, q in zip(poly, poly[1:]):
        p, q = np.array(p, float), np.array(q, float)
        t = (q - p) / np.linalg.norm(q - p)
        n = np.array([t[1], -t[0]])
        lines.append((p + n * d, t))
    out = [lines[0][0]]
    for (p0, t0), (p1, t1) in zip(lines, lines[1:]):
        m = np.array([t0, -t1]).T
        s = np.linalg.solve(m, p1 - p0)
        out.append(p0 + t0 * s[0])
    last_p, last_t = lines[-1]
    end = np.array(poly[-1], float)
    out.append(last_p + last_t * float((end - last_p) @ last_t))
    return out


def on_band(pq):
    a, z = az_of(pq[0], pq[1])
    pt = S(a * MM, z * MM)
    if pt is None:
        return None
    loc, nrm, _, _ = band_top.find_nearest(pt)
    return loc, outward(loc, nrm)


def on_shell_az(az):
    pt = S(az[0] * MM, az[1] * MM)
    return None if pt is None else surf(pt)


# The band's free edges: along its top from her right, round the stepped end, back along its bottom.
q_top, q_bot = BAND_W, 0.0
band_edge = [(LEFT[q_top] + 0.4, q_top), tuple(PA), tuple(PB), tuple(PC), tuple(PD), (LEFT[q_bot] + 0.4, q_bot)]
if not PAINT:
    add_pipe("band", sections2(inset_right(band_edge, PIPE_IN / MM), on_band))

# The line across the purple half, from just off the band's corner A toward the side opening, stopping short of the
# neck line's piping.
a0, a1 = np.array(A, float), np.array(CHEVRON_TO, float)
dir_ = (a1 - a0) / np.linalg.norm(a1 - a0)
chev = [a0 + dir_ * (PIPE_W / MM)]
s_ = PIPE_W / MM
while True:
    s_ += 1.0
    r = on_shell_az(a0 + dir_ * s_)
    if r is None or edge_dist(r[0]) < PIPE_IN + PIPE_W + BUTT:      # clear of the neck line's piping
        break
chev.append(a0 + dir_ * (s_ - 1.0))
if not PAINT:
    add_pipe("chevron", sections2(chev, on_shell_az))


# The centre seams: straight down the midline, each section cast on the shell from the front or the back.
def seam(z_hi, z_lo, front):
    secs = []
    n = max(2, round((z_hi - z_lo) / PIPE_STEP))
    for i in range(n + 1):
        z = z_hi + (z_lo - z_hi) * i / n
        sec = []
        for off in PIPE_OFFS:
            pt = cast(off, z, front)
            sec.append(surf(pt))
        secs.append(sec)
    return secs


def band_z(a_mm, edge):
    """Height (m) of the band's top (A's line) or bottom (D's line) edge at a."""
    ref = A if edge == "top" else D
    return (ref[1] + K * (a_mm - ref[0])) * MM


v_z = NECK[0].z
seam_hi = v_z - (PIPE_IN + PIPE_W / 2) / math.sin(math.radians(28)) - BUTT        # under the V's mitred piping
seam_mid_hi = max(band_z(-2, "top"), band_z(2, "top")) + BUTT + 0.6 * MM
seam_mid_lo = min(band_z(-2, "bottom"), band_z(2, "bottom")) - BUTT - 0.6 * MM
back_top = NECK[-1].z
if not PAINT:
    add_pipe("seam front upper", seam(seam_hi, seam_mid_hi, True))
    add_pipe("seam front lower", seam(seam_mid_lo, SEAM_FRONT_Z, True))
    add_pipe("seam back", seam(back_top - 2 * PIPE_IN - BUTT - 0.4 * MM, SEAM_BACK_Z, False))


# The outline's piping, PIPE_IN inside the edge, following the shell.
def sections3(chain, closed):
    n = len(chain)
    secs = []
    for i, p in enumerate(chain):
        prev = chain[i - 1] if (i > 0 or closed) else None
        nxt = chain[(i + 1) % n] if (i < n - 1 or closed) else None
        d0 = (p - prev).normalized() if prev is not None else (nxt - p).normalized()
        d1 = (nxt - p).normalized() if nxt is not None else d0
        t = (d0 + d1).normalized()
        nrm = surf(p)[1]
        w = nrm.cross(t).normalized()
        da = (shell.find_nearest(p + w * 3 * MM)[0] - (p + w * 3 * MM)).length
        db = (shell.find_nearest(p - w * 3 * MM)[0] - (p - w * 3 * MM)).length
        inward = w if da < db else -w
        scale = 1.0 / max(0.45, t.dot(d0))
        c = p + inward * PIPE_IN * scale
        sec = [surf(c + inward * off * scale) for off in PIPE_OFFS]
        secs.append(sec)
    return secs


neck_loop = [Vector((-p.x, p.y, p.z)) for p in NECK[:0:-1]] + NECK           # back midline, her right, V, her left
neck_secs = sections3(neck_loop[:-1], closed=True)
neck_secs.append([(p + Vector((0, 0, 0)), n) for p, n in neck_secs[0]])     # closed: the last section is the first
add_pipe("neck", neck_secs)
leg_hi = [i for i, p in enumerate(LEG) if p.z >= PIPE_LEG_Z]
runs, cur = [], [leg_hi[0]]
for i in leg_hi[1:]:
    if i == cur[-1] + 1:
        cur.append(i)
    else:
        runs.append(cur)
        cur = [i]
runs.append(cur)
if len(runs) == 2 and runs[0][0] == 0 and runs[1][-1] == len(LEG) - 1:      # the loop's start falls inside the run
    runs = [runs[1] + runs[0]]
assert len(runs) == 1, f"the leg line is above {PIPE_LEG_Z} in {len(runs)} runs"
add_pipe("leg", sections3([LEG[i] for i in runs[0]], closed=False), mirror=True)

pipe_obj, pipe_tris = ml.make_object("HQ_Piping", PIPES, "HQ_Motley", "HQ_Motley", tag_attr="HQ_Region", sharp_angle=50)

# =============================================================================== checks
if PAINT:
    bpy.data.objects.remove(band_obj)
    band_tris = 0
meshes = {o.name: ml.world_mesh(o, triangles=True) for o in ((motley, pipe_obj) if PAINT else (motley, band_obj, pipe_obj))}
own, between = ml.crossings(meshes)
info = {"band": {"width_mm": round(BAND_W, 1), "rise_deg": BAND_DEG, "thick_mm": BAND_T / MM, "triangles": band_tris},
        "piping": {"width_mm": PIPE_W / MM, "thick_mm": PIPE_T / MM, "triangles": pipe_tris, "largest_lift_mm": LIFTS},
        "self_crossings": own, "crossings_between": {f"{a}|{b}": n for (a, b), n in between.items()} if isinstance(between, dict) else between}
out_json = ROOT / "projects/harlequin/review/stage3b-motley-details.json"
out_json.write_text(json.dumps(info, indent=1, default=str), encoding="utf-8")
print("OUT piping lifts mm", LIFTS)
print(f"OUT band {band_tris} tris, piping {pipe_tris} tris; self crossings {own}; between {info['crossings_between']}")
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
