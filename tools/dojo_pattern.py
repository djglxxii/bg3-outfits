"""Dojo Outfit, the dress: measure the body, draft the flat pattern by moulage, write it for Marvelous Designer and draw
the pattern sheet (stage 2b; references/pattern-drafting.md §3-5).

  tools\\bin\\blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1
      --python tools/dojo_pattern.py -- [map=1]

Writes projects/dojo/pattern/: measurements.json, dress.json (patternlib), outlines.json (md_outline per piece, for
MD's CreatePatternWithPoints), body_l.obj / body_r.obj (each body piece on the form, UVs = its flat pattern),
pattern-sheet.png.

Construction (the tailor's answer, pieces.json v6): a kimono-style bodice cut as a kimono's body panels are, each side
one piece from the front hem up over the shoulder and down the back to the hem, with no shoulder seam; a centre-back
seam; a side seam below the armhole; the fronts cross left over right; one collar band (eri) round the neck edge from
the lower end of one front to the other; a front panel sewn to the under (right) front only and a back panel sewn
across the back's lower edge (the inspector, 2026-12-16). Fitted, not a loose kimono: the source shows the bodice taut
over the bust, so each body piece has an under-bust dart.

Moulage: the dress form is the body's own torso surface with the cleavage and the under-bust hollow bridged (the tape
measure's path: cloth hangs from the apex to the obi) plus EASE; each piece's lines are cut on the form and the piece is
taken off flat (patternlib.flatten: darts, minimum-stretch unwrap at 400 iterations, grain, trued outline).

Numbers: [pieces] projects/dojo/reference/pack/pieces.json stations (source read at 1.98 mm/px), [body] measured here,
[mine] my choice. Axes: +x her left, +y front, z up, metres, the workbench's rest frame (sole at z 0).
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import patternlib as pl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a.split("=", 1) for a in ARGS if "=" in a)
OUT = ROOT / "projects/dojo/pattern"
OUT.mkdir(parents=True, exist_ok=True)

# --- design numbers -------------------------------------------------------------------------------------------------
Z_SEAM = 1.21          # bodice lower edge = panel seam, inside the obi (118.5-130) [pieces: panel_seam 121]
Z_SNP = 1.52           # the V edge meets the neck ring here (the side-neck point) [mine]
X_SNP = 0.065          # the side-neck point, where the V edge and the back neck meet the shoulder seam [mine; neck radius 49.5]
Z_CBN = 1.505          # the back neck at the centre back: the neck's base [mine]
X_CROSS_LOW = -0.10    # the over front's edge at the lower edge: about 112 mm round the form from the centre, the
                       # front panel's half width, so the panel hangs from the over front alone (mock wrap,
                       # 2026-12-16; at -0.1125 the edge is round her side, 145 mm) [mine]
ARM_SIDE = float(OPTS.get("arm_side", 0.06))        # the front/back armhole lines stop this far from the side seam; the U alone shapes the armpit [mine]
ARM_U = 5.0            # the armhole's bottom in side view: z = Z_ARMB + ARM_U (y - side)^2, lowest at the side seam [mine]
ARM_X_BUST = float(OPTS.get("arm_x", 0.0))   # armhole re-draft (2026-12-16, after the garment review: the edge
                       # stood off the breast's side): the front edge at least this far out at the bust, round the
                       # side of the bust onto the ribs (a2: 0.11, armb 1.345, arm_side 0.03) [mine]
APEX_CLEAR = 0.015     # the front armhole edge runs this far outside the bust apex, so the strip holds on the bust [mine]
Z_ARMB = float(OPTS.get("armb", 1.34))          # armhole bottom [pieces: armhole_bottom 134]
Z_VBOT = 1.41          # where the fronts cross [pieces: v_bottom 141]
Z_OBI_TOP = 1.30       # the obi's top edge [pieces: obi 118.5-130]
X_NECKPT = 0.075       # the neck point: where the V edge meets the level neck edge [mine; strap 3-4 cm + band 2.5]
STRIP = 0.115          # front strip at the bust line, V edge to armhole edge, band included [pieces: 115 mm]
BAND_W = 0.025         # collar band width, finished [pieces: 25 mm]
X_BACK_ARM = 0.130     # back armhole edge above the blades [mine; source back view, the red covers the blades]
Z_SHOULDER_ARM = 1.47  # the armhole edge reaches the back's line (X_BACK_ARM) here, over the shoulder [mine]
EASE = 0.003          # the form's ease off the skin [mine; Kunoichi 2-4 mm]
DART_STOP = 0.015      # the under-bust dart stops this far below the apex [mine; tailors 1.5-2.5 cm]
FRONT_PANEL = (0.225, 1.21 - 0.67)     # width, length [pieces: 225 mm; seam 121 to front hem 67]
BACK_PANEL = (0.230, 1.21 - 0.59)      # [pieces: 230 mm; seam 121 to back hem 59]
PANEL_NOTCH = FRONT_PANEL[0] / 2

M = {}
NOTE = {}

# --- the body ---------------------------------------------------------------------------------------------------------
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = body.find_armature()
assert rig.data.pose_position == "POSE"
BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
FLOOR = BV[:, 2].min()
arm_groups = {g.index for g in body.vertex_groups if any(n in g.name for n in ("Shoulder", "Elbow", "Wrist", "Finger"))}
ARMW = np.array([sum(g.weight for g in v.groups if g.group in arm_groups) for v in body.data.vertices])
assert abs(FLOOR) < .01, FLOOR
TORSO = (ARMW < .5) & (BV[:, 2] > 1.0) & (BV[:, 2] < 1.56)


def cy(z):
    """The torso section's middle (y) at height z: the front-back split of the side seam [body]."""
    sel = TORSO & (np.abs(BV[:, 2] - z) < .012)
    q = BV[sel]
    return float((q[:, 1].max() + q[:, 1].min()) / 2) if len(q) else 0.0


_L = BV[TORSO & (BV[:, 0] > .03) & (BV[:, 0] < .16) & (BV[:, 2] > 1.30) & (BV[:, 2] < 1.46) & (BV[:, 1] > 0)]
APEX = _L[np.argmax(_L[:, 1])]
M["bust apex (her left), x y z cm"] = [round(100 * float(c), 1) for c in APEX]


def girth(z, keep=None):
    me = body.data
    V = BV
    F = [tuple(p.vertices) for p in me.polygons if all(TORSO[i] for i in p.vertices)]
    return 1000 * pl.girth(V, F, z)


for nm, z in (("bust (tape over the apexes)", APEX[2]), ("under-bust", APEX[2] - .085), ("natural waist", 1.24),
              ("panel seam / bodice lower edge", Z_SEAM), ("obi top", Z_OBI_TOP), ("armhole bottom", Z_ARMB)):
    M[f"girth: {nm} at {100 * z:.1f} cm (mm)"] = round(girth(z), 1)


_N = BV[(np.abs(BV[:, 2] - 1.555) < .006) & (np.abs(BV[:, 0]) < .08)]
NECK_C = _N.mean(0)
M["neck axis at 155.5 cm: y (cm), mean radius (mm)"] = [round(100 * float(NECK_C[1]), 1),
    round(1000 * float(np.hypot(_N[:, 0], _N[:, 1] - NECK_C[1]).mean()), 1)]

# --- the dress form: the torso's own surface, hollows bridged, plus ease --------------------------------------------
def column_y(x, z, tol=.008):
    sel = TORSO & (np.abs(BV[:, 0] - x) < tol) & (np.abs(BV[:, 2] - z) < tol) & (BV[:, 1] > 0)
    return float(BV[sel, 1].max()) if sel.any() else None


bm = bmesh.new()
bm.from_mesh(body.data)
bm.verts.ensure_lookup_table()
keep_v = {v for v in bm.verts if TORSO[v.index] and 1.17 < v.co.z < 1.575}
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v in keep_v for v in f.verts)], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
_nv = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0002)    # the body's split vertices (normal/UV seams)
NOTE["form weld"] = f"{_nv - len(bm.verts)} split body vertices welded"
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
bmesh.ops.triangulate(bm, faces=bm.faces[:])

# bridge the cleavage: between the apexes the cloth runs straight from one breast's front to the other's
moved = 0
for v in bm.verts:
    x, y, z = v.co
    if y > 0 and abs(x) < APEX[0] and APEX[2] - .07 < z < APEX[2] + .05:
        yl = column_y(APEX[0], z, .015)
        yr = column_y(-APEX[0], z, .015)
        if yl is None or yr is None:
            continue
        t = (x + APEX[0]) / (2 * APEX[0])
        yb = (1 - t) * yr + t * yl
        if yb > y:
            v.co.y = yb
            moved += 1
# under the bust: down each front column the cloth falls straight from the bust to the obi's top edge
for v in bm.verts:
    x, y, z = v.co
    if y > 0 and abs(x) < APEX[0] + .045 and Z_OBI_TOP < z < APEX[2]:
        yt = column_y(abs(x) * np.sign(x) if abs(x) > .02 else 0.0, APEX[2], .012)
        yb = column_y(x, Z_OBI_TOP, .012)
        if yt is None or yb is None:
            continue
        t = (z - Z_OBI_TOP) / (APEX[2] - Z_OBI_TOP)
        yl = (1 - t) * yb + t * max(yt, y)
        if yl > v.co.y:
            v.co.y = yl
            moved += 1
for _ in range(3):
    bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.co.y > 0 and 1.28 < v.co.z < 1.46 and abs(v.co.x) < .13],
                          factor=.5, use_axis_x=False, use_axis_y=True, use_axis_z=False)
bm.normal_update()
for v in bm.verts:
    v.co += v.normal * EASE
NOTE["form"] = f"torso surface + {1000 * EASE:.0f} mm ease; cleavage and under-bust bridged ({moved} points moved)"


# --- cutting the form ------------------------------------------------------------------------------------------------
def smoothstep(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def x_v(z):
    """The left front's V edge in front view: from the neck point down to the crossing, on to her right side."""
    if z >= Z_VBOT:
        return min(X_SNP, X_SNP * (z - Z_VBOT) / (Z_SNP - Z_VBOT))
    return X_CROSS_LOW * (Z_VBOT - z) / (Z_VBOT - Z_SEAM)   # stays on the front: ends short of her right side


def x_arm_front(z):
    """The front armhole edge in front view: down the bust APEX_CLEAR outside the apex; above the bust it runs out to
    the back's line over the shoulder. (The source reads 105-125 mm from the V edge; the edge on the apex would slide.)"""
    x0 = max(x_v(APEX[2]) + STRIP - BAND_W / 2, APEX[0] + APEX_CLEAR, ARM_X_BUST)
    return x0 + (X_BACK_ARM - x0) * smoothstep(APEX[2], Z_SHOULDER_ARM, z)


def x_arm(y, z):
    wf = smoothstep(cy(z) - .02, cy(z) + .03, y)
    return wf * x_arm_front(z) + (1 - wf) * X_BACK_ARM


def arm_keep(q):
    """> 0 where the cloth stays: inside the strip's edge, or below the armhole's U-shaped bottom."""
    dy = abs(q.y - (SIDE_PLANE[0] + SIDE_PLANE[1] * q.z))
    zb = Z_ARMB + ARM_U * dy ** 2
    strip = x_arm(q.y, q.z) - q.x - max(0.0, ARM_SIDE - dy) * smoothstep(1.44, 1.40, q.z)   # the armpit: no strip near the side
    return max(strip, zb - q.z)


def cut(bm, field, eps=1e-9):
    """Split the mesh along field == 0 and delete the faces where field < 0."""
    val = {v: field(v.co) for v in bm.verts}
    new = set()
    for e in list(bm.edges):
        a, b = e.verts
        fa, fb = val[a], val[b]
        if (fa >= 0) != (fb >= 0):
            t = fa / (fa - fb)
            if t < 1e-4 or t > 1 - 1e-4:
                continue
            _, nv = bmesh.utils.edge_split(e, a, t)
            val[nv] = 0.0
            new.add(nv)
    for f in list(bm.faces):
        vs = [v for v in f.verts if v in new]
        if len(vs) == 2 and not any(v in vs for e in f.edges if False for v in e.verts):
            try:
                bmesh.ops.connect_verts(bm, verts=vs)
            except Exception:
                pass
    dead = [f for f in bm.faces if field(f.calc_center_median()) < 0]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=.0004)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])


def largest_part(bm):
    seen, parts = set(), []
    for f0 in bm.faces:
        if f0 in seen:
            continue
        stack, part = [f0], []
        seen.add(f0)
        while stack:
            f = stack.pop()
            part.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen:
                        seen.add(g)
                        stack.append(g)
        parts.append(part)
    parts.sort(key=len)
    for p in parts[:-1]:
        bmesh.ops.delete(bm, geom=p, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def rip_plane(b, faces, co, no):
    """Bisect the given faces along a plane and split the cut edges apart (a seam)."""
    geom = list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}) + list(faces)
    res = bmesh.ops.bisect_plane(b, geom=geom, plane_co=co, plane_no=no, dist=1e-6)
    rip = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and len(e.link_faces) == 2]
    bmesh.ops.split_edges(b, edges=rip)
    return len(rip)


def parts(b):
    seen, out = set(), []
    for f0 in b.faces:
        if f0 in seen:
            continue
        stack, part = [f0], []
        seen.add(f0)
        while stack:
            f = stack.pop()
            part.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen:
                        seen.add(g)
                        stack.append(g)
        out.append(part)
    return out


def as_lists(faces):
    vs = sorted({v for f in faces for v in f.verts}, key=lambda v: v.index)
    ix = {v: i for i, v in enumerate(vs)}
    return [tuple(v.co) for v in vs], [[ix[v] for v in f.verts] for f in faces]


# the shoulder seam: along the shoulder's ridge (the body's highest point at each x over the strap), a vertical plane
_R = [BV[TORSO & (np.abs(BV[:, 0] - x) < .006) & (BV[:, 2] > 1.42)] for x in (.08, .10, .12)]
Y_SH = float(np.mean([r[np.argmax(r[:, 2]), 1] for r in _R if len(r)]))
M["shoulder ridge (seam line) y cm"] = round(100 * Y_SH, 2)
_S = BV[(BV[:, 2] > 1.45) & (np.abs(BV[:, 0] - X_SNP) < .008) & (np.abs(BV[:, 1] - Y_SH) < .015)]
Z_SNP_LIM = float(_S[:, 2].max()) + EASE + .001             # the back neck's curve meets the shoulder seam at the snp
M["side-neck point height cm"] = round(100 * (Z_SNP_LIM - EASE - .001), 1)


_zs = np.linspace(Z_SEAM, Z_ARMB, 8)
_kz, _ky = np.polyfit(_zs, [cy(z) for z in _zs], 1)
SIDE_PLANE = [float(_ky), float(_kz)]                   # the side seam: y = SIDE_PLANE[0] + SIDE_PLANE[1] z


def body_pieces(mock=False):
    """Her left front (with the crossing to her right side) and the back's left half, cut on the form: lower edge,
    neckline (V in front, a ring round the neck's base at the back), armholes, centre back; split at the side seam
    (front/back split, lower edge to the armhole) and the shoulder seam (the ridge).
    mock=True: the mock wrap's under front, cut on her left side and mirrored to her right afterwards: the V edge
    mirrored above the crossing, and below it the line the over front's edge covers (|x_v|), a seam to the over
    front. One layer of cloth where a real kimono has two (2026-12-16)."""
    b = bm.copy()
    cut(b, lambda q: q.z - Z_SEAM)

    def neck_v(q):
        if q.y > (Y_SH if q.z > 1.44 else cy(q.z)):            # front: the V edge, up to the side-neck point
            return q.x - (abs(x_v(q.z)) if mock else x_v(q.z))
        zlim = Z_CBN + (Z_SNP_LIM - Z_CBN) * (q.x / X_SNP) ** 4
        return min(q.x, max(zlim - q.z, q.x - X_SNP))                            # back: the centre back, the back neck's curve
    cut(b, neck_v)
    cut(b, arm_keep)
    big = max(parts(b), key=len)
    bmesh.ops.delete(b, geom=[f for f in b.faces if f not in set(big)], context="FACES")
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    ky, kz = SIDE_PLANE
    side = [f for f in b.faces if f.calc_center_median().x > .06 and f.calc_center_median().z < Z_ARMB + .06]
    n_side = rip_plane(b, side, Vector((0.0, ky + kz * Z_ARMB, Z_ARMB)), Vector((0.0, 1.0, -kz)).normalized())
    top = [f for f in b.faces if f.calc_center_median().z > 1.43]
    n_sh = rip_plane(b, top, Vector((0.0, Y_SH, 1.5)), Vector((0.0, 1.0, 0.0)))
    NOTE["seams"] = f"side seam ripped along the front/back split ({n_side} edges); shoulder seam on the ridge y {100 * Y_SH:.1f} cm ({n_sh} edges)"
    # true the cut lines (V, necks, armholes) as a cutter would: their points slide towards their neighbours along
    # the edge; seam lines (lower edge, centre back, side, shoulder) and their ends stay put
    on_seam = lambda v: (v.co.z < Z_SEAM + .003 or abs(v.co.x) < .0015 or abs(v.co.y - Y_SH) < .0005 and v.co.z > 1.42
                         or abs(v.co.y - ky - kz * v.co.z) < .0005 and v.co.z < Z_ARMB + .06)
    bnd = [v for v in b.verts if v.is_boundary and not on_seam(v)]
    for _ in range(int(OPTS.get("true_rounds", 30))):
        new = {}
        for v in bnd:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new[v] = v.co * .5 + (nb[0].co + nb[1].co) * .25
        for v, c in new.items():
            v.co = c
    ps = [p for p in parts(b) if len(p) > 20]
    assert len(ps) == 2, [len(p) for p in ps]
    front = max(ps, key=lambda p: np.mean([f.calc_center_median().y for f in p]))
    back = min(ps, key=lambda p: np.mean([f.calc_center_median().y for f in p]))
    out = {"front": as_lists(front), "back": as_lists(back)}
    b.free()
    return out


BODY = body_pieces()
BODY["under"] = body_pieces(mock=True)["front"]
for k, (V_, F_) in BODY.items():
    M[f"{k} piece on the form: points, faces"] = [len(V_), len(F_)]


def boundary_pts(V, F):
    return np.array(V)[pl.boundary_loop(F)]


def pick(B, key):
    """A boundary point: the one minimising key(point)."""
    return tuple(B[int(np.argmin([key(q) for q in B]))])


def corners_front(V, F):
    B = boundary_pts(V, F)
    on_sh = lambda q: abs(q[1] - Y_SH) < .0003 and q[2] > 1.42
    on_side = lambda q: q[0] > .06 and q[2] < Z_ARMB + .06 and abs(q[1] - SIDE_PLANE[0] - SIDE_PLANE[1] * q[2]) < .0005
    big = 9.0
    v_x = lambda q: abs(q[0]) + abs(q[2] - Z_VBOT) + (0 if (q[2] > Z_SEAM + .01 and q[1] > .05) else big)
    return [("v_x", pick(B, v_x)),                               # where the V edges cross (the mock wrap's seam end)
            ("cross_bot", pick(B, lambda q: q[0] + (0 if q[2] < Z_SEAM + .003 else big))),
            ("sf_bot", pick(B, lambda q: -q[0] + (0 if q[2] < Z_SEAM + .003 else big))),
            ("sf_top", pick(B, lambda q: -q[2] + (0 if on_side(q) else big))),
            ("sh_f", pick(B, lambda q: -q[0] + (0 if on_sh(q) else big))),
            ("snp_f", pick(B, lambda q: q[0] + (0 if on_sh(q) else big)))]


def corners_back(V, F):
    B = boundary_pts(V, F)
    on_sh = lambda q: abs(q[1] - Y_SH) < .0003 and q[2] > 1.42
    on_side = lambda q: q[0] > .06 and q[2] < Z_ARMB + .06 and abs(q[1] - SIDE_PLANE[0] - SIDE_PLANE[1] * q[2]) < .0005
    on_cb = lambda q: abs(q[0]) < .002
    big = 9.0
    return [("cb_bot", pick(B, lambda q: q[2] + (0 if on_cb(q) else big))),
            ("cb_top", pick(B, lambda q: -q[2] + (0 if on_cb(q) else big))),
            ("snp_b", pick(B, lambda q: q[0] + (0 if on_sh(q) else big))),
            ("sh_b", pick(B, lambda q: -q[0] + (0 if on_sh(q) else big))),
            ("sb_top", pick(B, lambda q: -q[2] + (0 if on_side(q) else big))),
            ("sb_bot", pick(B, lambda q: -q[0] + (0 if q[2] < Z_SEAM + .003 else big)))]


CORN = {"front": corners_front(*BODY["front"])}
CORN["under"] = corners_front(*BODY["under"])
CORN["back"] = corners_back(*BODY["back"])
def notch_arc(V, F, half, side=1):
    """The lower edge's point `half` along the edge (walked in the boundary loop's order) from the centre (x = 0),
    towards +x (side 1) or -x."""
    Vn = np.array(V)
    loop = pl.boundary_loop(F)
    n = len(loop)
    low = [k for k in range(n) if Vn[loop[k], 2] < Z_SEAM + .003]
    k0 = min(low, key=lambda k: abs(Vn[loop[k], 0]))
    for step in (1, -1):
        if Vn[loop[(k0 + step) % n], 2] < Z_SEAM + .003 and np.sign(Vn[loop[(k0 + step) % n], 0] - Vn[loop[k0], 0]) == side:
            break
    L, k = 0.0, k0
    while True:
        k2 = (k + step) % n
        if Vn[loop[k2], 2] >= Z_SEAM + .003:
            raise ValueError(f"lower edge shorter than {half}")
        L += float(np.linalg.norm(Vn[loop[k2]] - Vn[loop[k]]))
        k = k2
        if L >= half:
            return tuple(Vn[loop[k]])


NOTCH = {"front": [notch_arc(*BODY["front"], FRONT_PANEL[0] / 2, 1)],      # the panel's other corner is cross_bot
         "under": [],
         "back": [notch_arc(*BODY["back"], BACK_PANEL[0] / 2)]}
for k, cs in CORN.items():
    print("CORNERS", k, {n: [round(100 * c, 1) for c in q] for n, q in cs})

DART_TOP = APEX[2] - DART_STOP
dart = pl.Dart("under-bust", "x", float(APEX[0]), lambda q, tol: q[2] <= DART_TOP + tol)
# the over front crosses to her right side, so it takes a dart under each apex (2026-12-16, drape a5: the fronts cut
# out round the bust's side (a4) gathered into a roll under the V); her right one stops DART_R_TOP, below where the
# V edge crosses its line (~128 cm). The under front lies under the over front and takes none.
DART_R_TOP = float(OPTS.get("dart_r_top", 1.26))
DART_DX = float(OPTS.get("dart_dx", 0.0013))   # off the form's grid lines: the cut met the lower edge beside a point,
                                                # whose sliver was dissolved, and the slit stopped short of the edge
dart_r = pl.Dart("under-bust right", "x", -float(APEX[0]) - DART_DX, lambda q, tol: q[2] <= DART_R_TOP + tol)
dart_l = pl.Dart("under-bust", "x", float(APEX[0]) + DART_DX, lambda q, tol: q[2] <= DART_TOP + tol)
# her right dart barely opened (its legs lay together flat: no intake) and MD would not import the piece: one dart
DARTS = {"front": [dart_l, dart_r] if OPTS.get("dart_r") == "1" else [dart_l]} if OPTS.get("dart") == "1" else {}
ONE_DART = len(DARTS.get("front", [])) == 1
FLAT = {}
MOCK_LEN = {}
SHORT = float(OPTS.get("short", 0)) / 1000      # mm taken out of the fronts' length under the bust (a7: 15) [mine]
SHORT_TOP = 1.34                                # from the under-bust on the form [mine; apex 136.9]
SHORT_X0, SHORT_X1 = 0.09, 0.125                # full across the front, none at the side seam (~13 cm) [mine]
for k in ("front", "under", "back"):
    V_, F_ = BODY[k]
    FLAT[k] = pl.flatten(k.capitalize(), V_, F_, darts=DARTS.get(k, []), grain="z",
                         iterations=int(OPTS.get("iters", 400)), corners=[c for _, c in CORN[k]], notches=NOTCH[k],
                         # the mock wrap's seam trued (a6): both its edges flat at their length on the form
                         # the under front's edge to the over front's flat edge (flattened first)
                         hold=[(dict(CORN[k])["v_x"], dict(CORN[k])["cross_bot"], MOCK_LEN.get("front"))]
                         if OPTS.get("true_mock") == "1" and k == "under" else [],
                         log=lambda s: print(s, flush=True))
    UV, P, F2, ST = FLAT[k]
    if SHORT and k in ("front", "under"):
        # shortened on the lengthen/shorten line (a7, 2026-12-16): the obi draws the dress in under the bust, and the
        # length the form gave it there (it bridges that hollow) rolled up under the V. SHORT mm taken out between the
        # under-bust (SHORT_TOP on the form) and the lower edge, evenly through that band; across the front, tapering
        # to none at the side seam (it still matches the back's)
        _P = np.asarray(P)
        _t = np.clip((SHORT_TOP - _P[:, 2]) / (SHORT_TOP - Z_SEAM), 0.0, 1.0)
        # the taper measured along the flat piece (round her side, the notch is 3 mm from the side seam on the form
        # and 39 mm flat: tapered by x on the form, the panel seam's edge bent there and MD traced no line to sew)
        def _u(q3):
            return float(UV[int(np.argmin(np.linalg.norm(_P - np.asarray(q3), axis=1))), 0])
        _ua = _u(NOTCH["front"][0] if k == "front" else dict(CORN[k])["cross_bot"])
        _ub = _u(dict(CORN[k])["sf_bot"])
        _sgn = 1.0 if _ub > _ua else -1.0
        _side = np.array([1.0 - smoothstep(_sgn * _ua, _sgn * _ub, _sgn * u) for u in UV[:, 0]])
        UV = UV.copy()
        UV[:, 1] += SHORT * _t * _side
        UV[:, 1] -= UV[:, 1].min()
        FLAT[k] = (UV, P, F2, ST)
        print(f"OUT {k}: shortened {1000 * SHORT:.0f} mm under the bust (lower edge raised up to {1000 * float((SHORT * _t * _side).max()):.1f} mm)", flush=True)
    if k == "front":            # the over front's lower V edge, flat: the mock wrap's seam length
        _lp = pl.boundary_loop(F2)
        _P = np.asarray(P)
        _ia = int(np.argmin([np.linalg.norm(_P[v] - np.asarray(dict(CORN[k])["v_x"])) for v in _lp]))
        _ib = int(np.argmin([np.linalg.norm(_P[v] - np.asarray(dict(CORN[k])["cross_bot"])) for v in _lp]))
        _n = len(_lp)
        _f = (_ib - _ia) % _n
        _path = [_lp[(_ia + j) % _n] for j in range(_f + 1)] if _f <= _n - _f else [_lp[(_ia - j) % _n] for j in range(_n - _f + 1)]
        MOCK_LEN["front"] = float(sum(np.linalg.norm(UV[_path[j + 1]] - UV[_path[j]]) for j in range(len(_path) - 1)))
        print(f"OUT over front's mock edge flat {1000 * MOCK_LEN['front']:.1f} mm", flush=True)
    if OPTS.get("debug_dart") and DARTS.get(k):
        _cnt = {}
        for f_ in F2:
            for a_, b_ in zip(f_, list(f_[1:]) + list(f_[:1])):
                kk = (min(a_, b_), max(a_, b_))
                _cnt[kk] = _cnt.get(kk, 0) + 1
        _bd = [e for e, c in _cnt.items() if c == 1]
        _lp = pl.boundary_loop(F2)
        _P = np.asarray(P)
        _onx = [i for i in set(v for e in _bd for v in e) if abs(abs(_P[i][0]) - APEX[0] - DART_DX) < 1e-5]
        print("DARTDBG", k, "dx", DART_DX, "holes edges", len(_bd) - len(_lp), "boundary edges", len(_bd), "outer loop", len(_lp), "boundary verts on the dart planes", len(_onx),
              "z", sorted(round(float(_P[i][2]), 3) for i in _onx)[:6], "...", flush=True)
    M[f"{k} flat: size cm"] = [round(100 * float(UV[:, 0].max()), 1), round(100 * float(UV[:, 1].max()), 1)]
    M[f"{k} flat: edge length off the form p5/p95 %"] = [round(100 * float(np.percentile(ST, q)), 1) for q in (5, 95)]
    if OPTS.get("map"):
        for line in pl.strain_table(UV, P, F2):
            print("MAP", k, line)


def write_obj(path, P, F, UV, name):
    with open(path, "w", newline="\n") as f:
        f.write(f"o {name}\n")
        for q in P:
            f.write(f"v {q[0]:.6f} {q[1]:.6f} {q[2]:.6f}\n")
        for q in UV:
            f.write(f"vt {q[0]:.6f} {q[1]:.6f}\n")
        for fc in F:
            f.write("f " + " ".join(f"{i + 1}/{i + 1}" for i in fc) + "\n")


OUTL = {}
for k, left, right in (("front", "front_l", None), ("under", None, "front_r"), ("back", "back_l", "back_r")):
    UV, P, F2, ST = FLAT[k]
    o = pl.md_outline(UV, P, F2, corners=CORN[k], notches=NOTCH[k], dart_across="x")
    print(f"OUT {k} corners:", " > ".join(o["corners"]), "ccw", o["ccw"])
    if left:
        OUTL[left] = o
        write_obj(OUT / f"{left}.obj", P, F2, UV, left)
    if right:
        OUTL[right] = pl.mirror_outline(o)
        Pm = np.asarray(P) * np.array([-1, 1, 1])
        UVm = UV.copy()
        UVm[:, 0] = UVm[:, 0].max() - UVm[:, 0]
        write_obj(OUT / f"{right}.obj", Pm, [f[::-1] for f in F2], UVm, right)
    (OUT / f"mesh_{k}.json").write_text(json.dumps(dict(uv=UV.tolist(), p=np.asarray(P).tolist(), f=F2)))
(OUT / "outlines.json").write_text(json.dumps(OUTL))


# --- the patternlib pattern: body pieces from the outlines, the band and the panels drafted -------------------------
def piece_from_outline(name, o):
    pts = [(q[0], q[1]) for q in o["points"]]
    names = o["corners"]
    ci = [i for i, q in enumerate(o["points"]) if q[2] == 0]
    if not o["ccw"]:
        n = len(pts)
        pts = [pts[0]] + pts[1:][::-1]
        ci = sorted({0} | {n - i for i in ci if i})
        names = [names[0]] + names[1:][::-1]
    lab = []
    count = {}
    for nm in names:
        count[nm] = count.get(nm, 0) + 1
        lab.append(nm if count[nm] == 1 else f"{nm}{count[nm]}")
    edges = {f"{lab[k]}>{lab[(k + 1) % len(ci)]}": (ci[k], ci[(k + 1) % len(ci)]) for k in range(len(ci))}
    return pl.Piece(name, pts, edges, notes={}), lab


SEMANTIC = {"front": {frozenset({"snp_f", "v_x"}): "v_edge", frozenset({"v_x", "cross_bot"}): "v_low",
                       frozenset({"cross_bot", "notch"}): "low_panel", frozenset({"notch", "sf_bot"}): "low_side",
                       frozenset({"sf_bot", "sf_top"}): "side", frozenset({"sf_top", "sh_f"}): "armhole",
                       frozenset({"sh_f", "snp_f"}): "shoulder"},
            "under": {frozenset({"snp_f", "v_x"}): "v_edge", frozenset({"v_x", "cross_bot"}): "mock",
                      frozenset({"cross_bot", "sf_bot"}): "low",
                       frozenset({"sf_bot", "sf_top"}): "side", frozenset({"sf_top", "sh_f"}): "armhole",
                       frozenset({"sh_f", "snp_f"}): "shoulder"},
            "back": {frozenset({"cb_top", "cb_bot"}): "cb", frozenset({"cb_bot", "notch"}): "low_panel",
                     frozenset({"notch", "sb_bot"}): "low_side", frozenset({"sb_bot", "sb_top"}): "side",
                     frozenset({"sb_top", "sh_b"}): "armhole", frozenset({"sh_b", "snp_b"}): "shoulder",
                     frozenset({"snp_b", "cb_top"}): "neck"}}


if DARTS and ONE_DART:   # the over front's lower edge in two, the dart's legs between (a5)
    SEMANTIC["front"].update({frozenset({"cross_bot", "dart_lo"}): "low_panel_a",
                              frozenset({"dart_lo", "dart_tip"}): "dart_a", frozenset({"dart_tip", "dart_hi"}): "dart_b",
                              frozenset({"dart_hi", "notch"}): "low_panel_b"})
elif DARTS:   # the over front's lower edge in three, the darts' legs between
    SEMANTIC["front"].update({frozenset({"cross_bot", "dart1_lo"}): "low_panel_a",
                              frozenset({"dart1_lo", "dart1_tip"}): "dart1_a", frozenset({"dart1_tip", "dart1_hi"}): "dart1_b",
                              frozenset({"dart1_hi", "dart2_lo"}): "low_panel_b",
                              frozenset({"dart2_lo", "dart2_tip"}): "dart2_a", frozenset({"dart2_tip", "dart2_hi"}): "dart2_b",
                              frozenset({"dart2_hi", "notch"}): "low_panel_c"})


def body_piece(key):
    """A patternlib Piece from an md_outline, its edges named by what they are (SEMANTIC)."""
    pc, lab = piece_from_outline(key, OUTL[key])
    kind = {"front_l": "front", "front_r": "under"}.get(key, key.split("_")[0])
    edges = {}
    for e, ij in pc.edges.items():
        a_, b_ = (x.rstrip("0123456789") for x in e.split(">"))
        edges[SEMANTIC[kind][frozenset({a_, b_})]] = ij
    return pl.Piece(key, pc.points, edges, grain=(0.0, 1.0), notes={"from": "moulage on HUM_F, tools/dojo_pattern.py"})


PCS = {k: body_piece(k) for k in ("front_l", "front_r", "back_l", "back_r")}
V_LEN = PCS["front_l"].edge_length("v_edge")
N_LEN = PCS["back_l"].edge_length("neck")

# the collar band (eri) is not a pattern piece: it is made apart on the draped edge (tools/dojo_collar_band.py)
# and laid on the one layer of the mock wrap. In MD, a sewn band gathered the fronts (drape b).

# the panels: flat rectangles, their tops as wide as the bodice edge they hang from (the flat edge, see notes)
FP_W = 1000 * FRONT_PANEL[0]
BP_HALF = 1000 * BACK_PANEL[0] / 2
L_F, L_B = 1000 * FRONT_PANEL[1], 1000 * BACK_PANEL[1]
if DARTS and ONE_DART:
    _la, _lb = (PCS["front_l"].edge_length(e) for e in ("low_panel_a", "low_panel_b"))
    _u1 = FP_W * _la / (_la + _lb)
    PANEL_TOP_U = (_u1,)
    PCS["panel_front"] = pl.Piece("panel_front", [(0, 0), (FP_W, 0), (FP_W, L_F), (_u1, L_F), (0, L_F)],
                                  {"hem": (0, 1), "side_l": (1, 2), "top_b": (2, 3), "top_a": (3, 4), "side_r": (4, 0)},
                                  notes={"width_mm": round(FP_W, 1), "length_mm": L_F, "top_u_mm": [round(_u1, 1)],
                                         "source": "pieces: 225 wide, seam 121 to hem 67 cm; its top in two at the dart"})
elif DARTS:
    # the panel's top sews to the over front's lower edge in three lengths, between the darts' mouths: two points on
    # it where the mouths fall (its u runs from the crossing's end, cross_bot)
    _la, _lb, _lc = (PCS["front_l"].edge_length(e) for e in ("low_panel_a", "low_panel_b", "low_panel_c"))
    _u1, _u2 = FP_W * _la / (_la + _lb + _lc), FP_W * (_la + _lb) / (_la + _lb + _lc)
    PANEL_TOP_U = (_u1, _u2)
    PCS["panel_front"] = pl.Piece("panel_front", [(0, 0), (FP_W, 0), (FP_W, L_F), (_u2, L_F), (_u1, L_F), (0, L_F)],
                                  {"hem": (0, 1), "side_l": (1, 2), "top_c": (2, 3), "top_b": (3, 4), "top_a": (4, 5),
                                   "side_r": (5, 0)},
                                  notes={"width_mm": round(FP_W, 1), "length_mm": L_F, "top_u_mm": [round(_u1, 1), round(_u2, 1)],
                                         "source": "pieces: 225 wide, seam 121 to hem 67 cm; its top in three between the darts"})
else:
  PCS["panel_front"] = pl.Piece("panel_front", [(0, 0), (FP_W, 0), (FP_W, L_F), (0, L_F)],
                              {"hem": (0, 1), "side_l": (1, 2), "top": (2, 3), "side_r": (3, 0)},
                              notes={"width_mm": round(FP_W, 1), "length_mm": L_F,
                                     "source": "pieces: 225 wide, seam 121 to hem 67 cm; eased onto the flat edge, which is 1.7% short of the form"})
PCS["panel_back"] = pl.Piece("panel_back", [(0, 0), (2 * BP_HALF, 0), (2 * BP_HALF, L_B), (BP_HALF, L_B), (0, L_B)],
                             {"hem": (0, 1), "side_l": (1, 2), "top_l": (2, 3), "top_r": (3, 4), "side_r": (4, 0)},
                             notes={"width_mm": round(2 * BP_HALF, 1), "length_mm": L_B,
                                    "source": "pieces: 230 wide, seam 121 to hem 59 cm; eased onto the flat edge, which is 6% short of the form"})

S = pl.Seam
SEAMS = [S(("front_l", "shoulder"), ("back_l", "shoulder"), name="shoulder L (back eased)"),
         S(("front_r", "shoulder"), ("back_r", "shoulder"), name="shoulder R (back eased)"),
         S(("front_l", "side"), ("back_l", "side"), name="side L"),
         S(("front_r", "side"), ("back_r", "side"), name="side R (the under front eased, 2.4 mm)"),
         S(("back_l", "cb"), ("back_r", "cb"), name="centre back"),
         S(("front_r", "mock"), ("front_l", "v_low"), name="mock wrap: the under front to the over front's edge (eased, 2.5 mm)"),
         *(([S(("panel_front", "top_a"), ("front_l", "low_panel_a"), name="front panel to the over front, to the dart"),
            S(("panel_front", "top_b"), ("front_l", "low_panel_b"), name="front panel to the over front, past the dart"),
            S(("front_l", "dart_a"), ("front_l", "dart_b"), name="under-bust dart")] if ONE_DART else
           [S(("panel_front", "top_a"), ("front_l", "low_panel_a"), name="front panel to the over front, her right"),
            S(("panel_front", "top_b"), ("front_l", "low_panel_b"), name="front panel to the over front, between the darts"),
            S(("panel_front", "top_c"), ("front_l", "low_panel_c"), name="front panel to the over front, her left"),
            S(("front_l", "dart1_a"), ("front_l", "dart1_b"), name="under-bust dart, her right"),
            S(("front_l", "dart2_a"), ("front_l", "dart2_b"), name="under-bust dart, her left")]) if DARTS else
           [S(("panel_front", "top"), ("front_l", "low_panel"), name="front panel to the over (left) front (eased)")]),
         S(("panel_back", "top_l"), ("back_l", "low_panel"), name="back panel L (eased)"),
         S(("panel_back", "top_r"), ("back_r", "low_panel"), name="back panel R (eased)")]
PAT = pl.Pattern("dojo_dress", [PCS[k] for k in ("front_l", "front_r", "back_l", "back_r", "panel_front",
                                                 "panel_back")], SEAMS,
                 notes={"wrap": "mock wrap: the left front's V crosses to her right side; the right front is cut "
                                "where it is not covered and seamed to the left front's edge below the crossing "
                                "(one layer; the collar band is laid on it afterwards)",
                        "ease": f"form = body + {1000 * EASE:.0f} mm; bust cleavage and under-bust bridged",
                        "armhole": f"front edge {1000 * APEX_CLEAR:.0f} mm outside the apex; U bottom at "
                                   f"{100 * Z_ARMB:.0f} cm at the side seam [mine]",
                        "neck": f"side-neck point x {100 * X_SNP:.1f} cm; back neck {100 * Z_CBN:.1f} cm at CB [mine]"})
PROB, ROWS = PAT.check()
for r in ROWS:
    print("SEAM", r)
for m in PROB:
    print("PROBLEM", m)
pl.to_json(PAT, OUT / "dress.json")
print("OUT wrote", OUT / "dress.json")
(OUT / "measurements.json").write_text(json.dumps(dict(M=M, notes=NOTE), indent=1))
for k, v in M.items():
    print("MEAS", k, "=", v)
