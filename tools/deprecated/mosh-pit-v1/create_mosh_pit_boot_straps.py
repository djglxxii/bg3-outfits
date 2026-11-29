"""Mosh Pit Buckle Boots, stage 3 step 2: the four straps, their tails and buckles on the shell (HUM_F, camp boots,
projects/mosh-pit-boots). Runs tools/create_mosh_pit_boots.py first (the shell, saved to the workbench 2026-11-28).

What the references give, and what this script takes:
- Four straps, all buckling on the wearer's outer side [spec item 11; images 12-14]. Widths 34, 33, 32, 32 mm and centres
  32.3, 25.6, 18.9 and 11.9 cm over the bare sole, as the front view draws them [spec edge table]. 2.4 mm leather [spec].
- The upper three are level [01, images 12-14]. The lowest runs diagonally over the instep: high at the front, falling
  toward the back on both sides [spec "one diagonal across the vamp"; images 12-14, about 23 degrees in side view; plan 4.4
  follows the spec and image 14]. Diagram 01 draws it level. Its plane passes the front of the instep at h 119 [spec].
- Each strap starts on the inner side and crosses the front to its buckle. Straps 1-3 end on the inner side a quarter
  of the shaft's depth from its back; the lowest ends near the front of the inner side [image 13's inner view]. Nothing
  crosses the back [image 13's back view; 01's back view draws the straps' outlines through the shaft].
- Buckles: rounded rectangles 31 mm along the strap and 42 across, 3.5 mm rims, one prong [spec]. They sit 44 mm behind
  the shaft's front (the lowest 33) in side view [01's left view, traced]. The prong hinges on the front bar and runs 70%
  of the opening [01 draws it so]. Depth 3 mm, corners 5 mm round [mine; image 12].
- Tails run past the buckle to 84 mm behind the shaft's front (the lowest 74) [01; the spec says 1.2-1.7 cm past it,
  images 13-14 about 3]. They lie on the shaft. Holes are left to the texture [mine; spec "mostly covered"].

Method: each strap lies in its plane. Rays in the plane from the shaft's middle find the outermost surface (upper or
sole) for five rows across it. The rows are bridged over dips at 1 in 2, and ml.lay_strap settles the strap clear of the
shell. A buckle is rigid, in its own frame bent round the strap (ml.bent_frame, ml.buckle_frame), its back 0.3 mm over
whatever is highest under its rim.

Objects (collection MP_Boots, material MP_Boots, face attribute MP_Region), both boots each:
  MP_BootStraps   strap 66 (to the buckle's back edge), tail 67 (past it)
  MP_BootBuckles  frame 68, prong 69

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_boot_straps.py -- [--look=a|b|c] [--save]
"""
import json
import math
import runpy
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
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
sys.argv = ["blender", "--"] + [a for a in ARGS if a != "--save"]
G = runpy.run_path(str(ROOT / "tools/create_mosh_pit_boots.py"))
MM, H0, REGIONS = ml.MM, G["H0"], G["REGIONS"]
COLL, MAT, ATTR = G["COLL"], G["MAT"], G["ATTR"]
z_of, line = G["z_of"], G["line"]
REPORT = ROOT / "projects/mosh-pit-boots/review/stage3-boots-straps.json"

# ------------------------------------------------------------------------------------------------ design
# Looks: the user, 2026-11-28, of the first straps sheet: "I feel like the boot buckles should be thicker? The example
# images above make the straps look rather thin, almost tape-like". mm; bevel = (width in from the edge, drop).
#   a  as first shown: 2.4 mm straps [spec: leather ~0.24 cm], square edges; frames 3 mm deep, 3.5 mm rims [spec]
#   b  straps 4.2 mm, their tops at the spec's 4.5 mm over the boot [spec edge table: "0.45 over boot"], edges bevelled;
#      frames 4.5 mm deep, rounder bars, 3.5 mm rims [spec] [mine]
#   c  chunkier: straps 5.5 mm; frames 6 mm deep with 4.5 mm rims [image 12's frames, read at 6.1 px a mm] [mine]
#   The user picked c (the default).
LOOKS = dict(a=dict(strap_t=2.4, bevel=(0.0, 0.0), frame_t=3.0, bar=3.5, chamfer=0.8, prong=1.0),
             b=dict(strap_t=4.2, bevel=(1.6, 1.4), frame_t=4.5, bar=3.5, chamfer=1.3, prong=1.3),
             c=dict(strap_t=5.5, bevel=(2.0, 1.8), frame_t=6.0, bar=4.5, chamfer=1.7, prong=1.6))
LOOK_NAME = OPT.get("look", "c")                # the user, 2026-11-28: "go with C"
LOOK = LOOKS[LOOK_NAME]
STRAP_T = LOOK["strap_t"] * MM
BEVEL_W, BEVEL_D = LOOK["bevel"][0] * MM, LOOK["bevel"][1] * MM
BRIDGE = 0.5                    # over a dip the strap rises at most 1 in 2 [Sock Hop's strap]
STEP = 4.5 * MM                 # stations along a strap: 0.05 mm sag on the shaft's 50 mm front [mine]


def across_rows(width):
    """Offsets across a strap and the thickness at each: five rows (an 8 mm chord over the shaft dips 0.2 mm), and with a
    bevel an edge row each side, thinner by its drop."""
    w2 = width * MM / 2
    if BEVEL_W <= 0:
        return np.linspace(-w2, w2, 5), [STRAP_T] * 5
    rows = np.concatenate([[-w2], np.linspace(-w2 + BEVEL_W, w2 - BEVEL_W, 5), [w2]])
    return rows, [STRAP_T - BEVEL_D] + [STRAP_T] * 5 + [STRAP_T - BEVEL_D]


# (name, centre h over the bare sole at the front, width mm, tilt deg, buckle y mm, tail end y mm, inner end y mm)
# Inner ends: a quarter of the depth from the back for 1-3 [image 13], near the front for the lowest [image 13].
def _quarter(h):
    return line(G["SH_BACK"], h) / MM + 0.25 * (line(G["SH_FRONT"], h) - line(G["SH_BACK"], h)) / MM


STRAPS = [("S1", 323.0, 34.0, 0.0, -44.0, -84.0, _quarter(323.0)),
          ("S2", 256.0, 33.0, 0.0, -44.0, -84.5, _quarter(256.0)),
          ("S3", 189.0, 32.0, 0.0, -44.0, -84.5, _quarter(189.0)),
          ("S4", 119.0, 32.0, 23.0, -33.0, -74.0, -5.0)]
FRAME_HU, FRAME_HV = 15.5 * MM, 21.0 * MM       # half the frame's outer size along and across the strap [spec 3.1 x 4.2]
BAR = LOOK["bar"] * MM                          # the rims [spec 0.35 cm; look c: image 12]
FRAME_T, FRAME_RC, FRAME_CH = LOOK["frame_t"] * MM, 5.0 * MM, LOOK["chamfer"] * MM   # depth, outer corners, bars' corners
OVER_GAP = 0.3 * MM                             # metal over leather [the belt's]
PRONG_R = LOOK["prong"] * MM                    # [mine]
PRONG_F = 0.70                                  # the prong's length as a share of the opening [01]
FRAME_STEP, FRAME_CORNER = 8.0 * MM, 4          # sections on the straight bars and round each corner [mine]

# ------------------------------------------------------------------------------------------------ the shell (left boot)
upper, sole, solid = G["upper"], G["sole"], G["solid"]
UP_TREE = ml.tree_any(upper.verts, upper.faces)[0]
SOLE_TREE = ml.tree_any(sole.verts, sole.faces)[0]
ENV_V = list(upper.verts) + list(sole.verts)
ENV_F = list(upper.faces) + [tuple(i + len(upper.verts) for i in f) for f in sole.faces]
ENV = BVHTree.FromPolygons(ENV_V, ENV_F)
X_AXIS = Vector((1, 0, 0))


def centre_at(z):
    """The shaft's section centroid nearest height z (inside the boot)."""
    i = min(range(len(G["sl"].SHAFT_Z)), key=lambda k: abs(G["sl"].SHAFT_Z[k] - z))
    return solid.c[i]


report = dict(look=LOOK_NAME, look_mm=LOOK, straps={}, buckles={})
print("OUT look", LOOK_NAME, LOOK)
straps, buckles = ml.Part(), ml.Part()
laid = []                                   # the straps' own trees, for the buckles' feet
for name, h_c, width, tilt, y_b, y_t, y_in in STRAPS:
    th = math.radians(tilt)
    n = Vector((0.0, -math.sin(th), math.cos(th)))       # the plane's normal: rising toward the front
    b = n.cross(X_AXIS)                                  # in the plane: forward (and up, when tilted)
    zc = z_of(h_c)
    cx, cy = centre_at(zc)
    hit = ENV.ray_cast(Vector((cx, 0.3, zc)), Vector((0, -1, 0)), 0.5)      # the front, at the strap's centre height
    F_ = hit[0]
    O = Vector((cx, cy, F_.z + math.tan(th) * (cy - F_.y)))                  # the plane's middle over the section's centre

    def dir_of(ph):
        return b * math.cos(ph) + X_AXIS * math.sin(ph)
    phis = np.radians(np.arange(-179.5, 179.51, 0.5))
    across, thick = across_rows(width)
    ACROSS = len(across)
    dist = np.full((len(phis), ACROSS), np.nan)
    for i, ph in enumerate(phis):
        d = dir_of(ph)
        for k, t in enumerate(across):
            r = ENV.ray_cast(O + n * t + d * 0.25, -d, 0.30)
            if r[0] is not None:
                dist[i, k] = r[3]
    assert not np.isnan(dist).any(), f"{name}: a ray missed the boot"
    C_ = [O + dir_of(ph) * (0.25 - dc) for ph, dc in zip(phis, dist[:, ACROSS // 2])]
    s_c = np.concatenate([[0.0], np.cumsum([(q - p).length for p, q in zip(C_, C_[1:])])])
    i0 = int(np.argmin(np.abs(phis)))                    # the front

    def s_at_y(y, outer):
        """Arc length where the centre row reaches side-view y, going back from the front on one side."""
        rng = range(i0, len(phis) - 1) if outer else range(i0, 0, -1)
        step_ = 1 if outer else -1
        for i in rng:
            y0, y1 = C_[i].y, C_[i + step_].y
            if y0 >= y > y1:
                f = (y0 - y) / (y0 - y1)
                return s_c[i] + (s_c[i + step_] - s_c[i]) * f
        raise SystemExit(f"{name}: y {y * 1000:.0f} mm not reached on the {'outer' if outer else 'inner'} side")
    s_in, s_b, s_t = s_at_y(y_in * MM, False), s_at_y(y_b * MM, True), s_at_y(y_t * MM, True)
    bridged = np.array([[np.min(dist[:, k] + BRIDGE * np.abs(s_c - s)) for k in range(ACROSS)] for s in s_c])
    nst = max(2, int(round((s_t - s_in) / STEP)) + 1)
    stations = np.linspace(s_in, s_t, nst)
    secs, st_phi = [], []
    for s in stations:
        ph = float(np.interp(s, s_c, phis))
        d = dir_of(ph)
        secs.append([(O + n * t + d * (0.25 - float(np.interp(s, s_c, bridged[:, k]))), d)
                     for k, t in enumerate(across)])
        st_phi.append(ph)
    SV, SF, lift, tops = ml.lay_strap(secs, [UP_TREE, SOLE_TREE], thick)
    # strap faces up to the buckle's back edge, tail past it (by the nearest station of each face's centre)
    s_edge = s_b + FRAME_HU
    st_pts = [sum((p for p, _ in sec), Vector()) / ACROSS for sec in secs]
    tags = []
    for f in SF:
        c = sum((SV[i] for i in f), Vector()) / len(f)
        k = min(range(len(st_pts)), key=lambda j: (st_pts[j] - c).length)
        tags.append(REGIONS["tail"] if stations[k] > s_edge else REGIONS["strap"])
    straps.add(SV, SF, tags)
    strap_tree = BVHTree.FromPolygons(SV, SF)
    laid.append(ml.tree_any(SV, SF)[0])

    # -------------------------------------------------------------------------------------- the buckle
    def top_mid(s):
        k = float(np.interp(s, stations, np.arange(len(stations))))
        k0 = min(int(k), len(stations) - 2)
        f = k - k0
        a = sum((p for p, _ in tops[k0]), Vector()) / ACROSS
        b_ = sum((p for p, _ in tops[k0 + 1]), Vector()) / ACROSS
        return a.lerp(b_, f)
    c0 = top_mid(s_b)
    t0 = (top_mid(s_b + 2 * MM) - top_mid(s_b - 2 * MM)).normalized()
    acr = tops[int(np.argmin(np.abs(stations - s_b)))]
    w_dir = (acr[-1][0] - acr[0][0]).normalized()
    n0 = t0.cross(w_dir).normalized()
    if n0.dot(dir_of(float(np.interp(s_b, s_c, phis)))) < 0:
        n0 = -n0
    w_dir = n0.cross(t0).normalized()
    t0 = w_dir.cross(n0).normalized()

    def _flat(p):
        q = p - c0
        return q.dot(t0), q.dot(n0)
    RC = ml.bend_radius([_flat(top_mid(s_b + ds)) for ds in (-14 * MM, 0.0, 14 * MM)])
    place, out, w0 = ml.bent_frame(c0, t0, n0, RC, up=n)
    under = [strap_tree, ENV]

    def height_under(u, w):
        o = place(u, w, 0.03)
        best = -1.0
        for tr in under:
            loc, _, _, _ = tr.ray_cast(o, -out(u), 0.06)
            if loc is not None:
                best = max(best, 0.03 - (loc - o).length)
        return best
    hx, hy = FRAME_HU - BAR / 2, FRAME_HV - BAR / 2
    foot = [height_under(float(u), float(w)) for u in np.linspace(-FRAME_HU, FRAME_HU, 16)
            for w in np.linspace(-FRAME_HV, FRAME_HV, 21)
            if abs(u) >= hx - BAR / 2 - 0.5 * MM or abs(w) >= hy - BAR / 2 - 0.5 * MM]
    HB = max(foot) + OVER_GAP
    fv, ff = ml.buckle_frame(place, FRAME_HU, FRAME_HV, BAR, FRAME_T, FRAME_RC, FRAME_CH, HB, step=FRAME_STEP,
                             corner_steps=FRAME_CORNER)
    buckles.add(fv, ff, [REGIONS["buckle"]] * len(ff))
    # the prong: from the front bar's inner face (toward the strap's start, -u) along the strap's centre, down onto it
    u_a = -(hx - BAR / 2) + 0.3 * MM + PRONG_R * 0.5
    u_b = u_a + PRONG_F * 2 * (hx - BAR / 2)
    h_a = HB + FRAME_T / 2
    sts = []
    for t in np.linspace(0, 1, 9):
        u = u_a + (u_b - u_a) * float(t)
        h_lin = h_a + (height_under(u_b, 0.0) + PRONG_R + ml.LIFT - h_a) * float(t)
        h_ = max(h_lin, max(height_under(u, dw) for dw in (-PRONG_R, 0.0, PRONG_R)) + PRONG_R + ml.LIFT)
        sts.append((place(u, 0.0, h_), out(u)))
    st_out = []
    for i, (c, o_) in enumerate(sts):
        along = (sts[min(i + 1, len(sts) - 1)][0] - sts[max(i - 1, 0)][0]).normalized()
        o2 = (o_ - along * o_.dot(along)).normalized()
        st_out.append(dict(c=c, out=o2, side=along.cross(o2).normalized(), along=along))
    pv, pf = ml.tube(st_out, PRONG_R, 8, tip=0.5)
    buckles.add(pv, pf, [REGIONS["prong"]] * len(pf))

    hw = lambda p: (p.z + H0) / MM                                    # noqa: E731
    report["straps"][name] = dict(
        width_mm=width, tilt_deg=tilt, length_cm=round((s_t - s_in) * 100, 1), stations=nst, lift_mm=lift,
        front_h=round(hw(top_mid(float(s_c[i0]))), 1),
        buckle_h=round(hw(c0), 1), buckle_y_mm=round(c0.y / MM, 1), tail_end_y_mm=round(top_mid(s_t).y / MM, 1),
        inner_end_y_mm=round(top_mid(s_in).y / MM, 1), tail_past_frame_mm=round((s_t - s_edge) / MM, 1))
    report["buckles"][name] = dict(bend_radius_mm=round(RC / MM, 1), back_over_strap_top_mm=round(HB / MM, 2),
                                   front_over_strap_top_mm=round((HB + FRAME_T) / MM, 2))
    print(f"OUT {name}: {report['straps'][name]}; buckle {report['buckles'][name]}")

# ================================================================================================ objects and checks
PIECES = {"MP_BootStraps": (straps, 60), "MP_BootBuckles": (buckles, 50)}
tris = {}
for name, (part, sharp) in PIECES.items():
    print("OUT tidy", name, "unused vertices, flat triangles:", ml.tidy(part))
    _, tris[name] = ml.make_object(name, ml.pair(part), COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)
ALL = ("MP_BootUpper", "MP_BootSole", "MP_BootStraps", "MP_BootBuckles")
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in ALL}
own, pairs = ml.crossings(meshes)
shell_tris = sum(G["tris"].values())
print("OUT tris", tris, "with the shell", shell_tris + sum(tris.values()), "crossings: self", own, "pairs",
      {f"{a} x {b}": v for (a, b), v in pairs.items()})
for (a, b_) in pairs:
    ta, tb = (BVHTree.FromPolygons(*meshes[q], all_triangles=True) for q in (a, b_))
    Va, Fa = meshes[a]
    cen = sorted({tuple(round(c, 4) for c in sum((Va[k] for k in Fa[i]), Vector()) / 3) for i, _ in ta.overlap(tb)})
    print(f"OUT   {a} x {b_} at", [c for c in cen if c[0] > 0][:20])
through = {n: len(BVHTree.FromPolygons(*meshes[n], all_triangles=True).overlap(G["shown_tree"]))
           for n in ("MP_BootStraps", "MP_BootBuckles")}
print("OUT crossing the body (its drawn regions)", through)
report.update(tris=tris, total_tris_with_shell=shell_tris + sum(tris.values()), crossings_self=own,
              crossings_pairs={f"{a} x {b}": v for (a, b), v in pairs.items()}, crossing_body=through)
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
