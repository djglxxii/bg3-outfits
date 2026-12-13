"""Tangerine Tide tee: the approved knit-block pattern sewn and draped in Marvelous Designer (stage 2b, 2026-12-12).

  tools\\bin\\blender.cmd --background reference/game/tangerine-tide/md/workbench-snapshot.blend --python-exit-code 1
      --python tools/tangerine_tide_md_tee.py -- pieces [off=10] [slide=25] [soff=6]
          each pattern piece as an OBJ placed round the body with its flat pattern as UVs (front and back on the dress
          form, the sleeves as cones round the arms), outlines.json for sewing by position, and true-body.obj: the
          workbench body's base mesh in the rest pose, bust NOT smoothed (for measuring; read-only, nothing saved)
  python tools/tangerine_tide_md_tee.py drape [tag=v1] [pd=7] [steps=...] [fabric=jersey] [dry=1] [mirror=1]
          MD: a clean project, put on (traced import), sew by position, fabric, settle on the CPU, export every step, save
  python tools/tangerine_tide_md_tee.py measure [tag=v1]
          mdsew's quick table (stretch, skin gap, moves, hull depth) per piece and frame

Everything MD reads and writes is under reference/game/tangerine-tide/md/tee/ (the skirt's project beside it is not
touched). The pattern is projects/tangerine-tide/pattern/tee.json (tools/tangerine_tide_tee_pattern.py draft): outer
layer only; front and back cut on the fold, two set-in sleeves; neck, sleeve hems and body hem free.

Placement (references/marvelous-designer.md section 8): each flat point is put on the dress form the draft was taken
off (the tape line, bridged under the bust; copied from the draft's own code) at its height (the pattern's guide rows:
flat y -> z) and at its share of the row's width between the piece's inner edge (the fold, the V, the back neck) and
its outer edge (the side seam, the armhole seam, the shoulder seam), pushed OFF mm out. Sewn outer edges stop GAP/2
short of their seam line, so the front and back start GAP apart and MD does not weld them. Each sleeve is a cone round
the arm's axis (shoulder joint to elbow) at the sleeve's own width + GAP, SOFF mm out, slid SLIDE mm down the arm so
the cap starts clear of the shoulder and the underarm; sewing draws it up into the armhole.

Axes: Blender metres, +x the rig's _L side (= her left; mirror-handed workbench), +y front, z up. Heights cm above the
sole. Numbers: [pattern] the approved draft; [brief] the orchestrator's brief; [mine] this drape's own choice.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
MDD = ROOT / "reference/game/tangerine-tide/md"
D = MDD / "tee"
PAT = ROOT / "projects/tangerine-tide/pattern"
SOLE = -0.00676                 # the workbench body's sole, world z (m) [tee-measurements.json]

OFF = 10.0                      # mm: front and back placed this far outside the form [mine; >= 12 off the skin wanted]
GAP = 8.0                       # mm between sewn edges as placed (touching edges weld) [skirt, Gladiatrix]
SLIDE = 25.0                    # mm the sleeves start further down the arm than sewn [mine]
SOFF = 6.0                      # mm the sleeve cone stands outside the sleeve's own radius [mine]
HOLD_Z = 115.9                  # cm: the hem holders' top edge (the hem's station) [pattern / brief]
HOLD_OFF = 4.5                  # mm the holders stand off the true body's torso (the hem's off-skin in v5i: p50 4.5) [mine]
HOLD_FRONT_SHARE = 407.0 / 805.7  # the front's share of the hem's worn length [measured, drape v5i: front 407.0, back 398.7 mm]
HOLD_H = 10.0                   # mm: the holders' height below the hem [mine]
MIN_CLEAR = 10.0                # mm: any placed point nearer the avatar than this is pushed out [mine]
STEP_IN = 8.0                   # mm between interior points of a placed piece [mine]
NOTCH = 0.8                     # mm a notch point moves into the piece, so the tracer breaks the line there [skirt]
#                                 (the corner is named by the edge that starts there: the 134 split is side_upper_R's
#                                 start on the front's +X side, side_lower_L's on its -X side)
ORDER = ["front", "back", "sleeve_L", "sleeve_R"]
NAMES = {"front": "Front", "back": "Back", "sleeve_L": "Sleeve L", "sleeve_R": "Sleeve R"}
MIRRORS = [("sleeve_R", "sleeve_L")]
NOTCHES = {"front": ["side_upper_R", "side_lower_L"], "back": ["side_upper_L", "side_lower_R"],
           "sleeve_L": ["cap_back"], "sleeve_R": ["cap_front"]}   # corners on a smooth run (the 134 split, the cap top)
FABDIR = "C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/"
FABRICS = {"jersey": "V2_Cut_Sew_Knit_Jersey_1", "ity": "V2_Cut_Sew_Knit_ITY_MatteJersey_1",
           "interlock": "V2_Cut_Sew_Knit_DoubleKnit_Interlock_1", "ponte": "V2_Cut_Sew_Knit_Ponte_1",
           "rib": "V2_Cut_Sew_Knit_Rib_1", "tricot": "V2_Cut_Sew_Knit_Tricot_1"}


def pattern():
    return json.loads((PAT / "tee.json").read_text(encoding="utf-8"))


def seams_spec(pat):
    """(piece A, corner, corner, piece B, corner, corner) for mdsew, A's first corner sewn to B's first. Corners are
    named by the edge that starts there; an edge runs from its own corner to the next edge's."""
    pieces = {p["name"]: p for p in pat["pieces"]}

    def ends(pc, edge):
        e = pieces[pc]["edges"]
        i, j = e[edge]
        nxt = next(k for k, (a, b) in e.items() if a == j)
        return edge, nxt
    out = []
    for s in pat["seams"]:
        a0, a1 = ends(*s["a"])
        b0, b1 = ends(*s["b"])
        if s.get("reverse", True):
            out.append((s["a"][0], a0, a1, s["b"][0], b1, b0))
        else:
            out.append((s["a"][0], a0, a1, s["b"][0], b0, b1))
    return out


def write_obj(path, V, F, UV, name):
    """V in Blender metres -> MD's frame (x, z, y); the swap mirrors, so faces are reversed (as the skirt)."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    if UV is not None:
        lines += [f"vt {u:.6f} {v:.6f}" for u, v in UV]
        lines += ["f " + " ".join(f"{i + 1}/{i + 1}" for i in f[::-1]) for f in F]
    else:
        lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in F]
    path.write_text("\n".join(lines) + "\n")


# ==================================================================================================== the dress form
class Form:
    """The draft's dress form and seam lines (tools/tangerine_tide_tee_pattern.py, draft(): the same code, condensed):
    radii R[z][theta] of each section's torso hull about (0, YC), the front's hollows bridged vertically, left and right
    averaged; TT_Tee's seams on the skin for the armhole, shoulder and back neck; the side seam as a share of the arc."""

    def __init__(self, st):
        import patternlib as pl
        S = json.loads((PAT / "tee-body-sections.json").read_text(encoding="utf-8"))
        self.sole = sole = S["sole_world_z_m"] * 1000.0
        self.DTH, self.YC = 0.5, -10.0
        TH = self.TH = np.arange(0, 360, self.DTH)
        DIR = self.DIR = np.c_[np.sin(np.radians(TH)), np.cos(np.radians(TH))]
        C = self.C = np.array([0.0, self.YC])
        self.NA = NA = int(round(180 / self.DTH)) + 1

        def seam_pts(key):
            A = np.array(S["tt_seams"][key])
            Pc, Ps = np.r_[A[:, 0:3], A[:, 3:6]], np.r_[A[:, 6:9], A[:, 9:12]]
            for P in (Pc, Ps):
                P[:, 0] = np.abs(P[:, 0])
                P[:, 2] = (P[:, 2] - sole) / 10
            return Pc, Ps

        def by_z(P):
            P = P[np.argsort(P[:, 2])]
            _, idx = np.unique(np.round(P[:, 2], 3), return_index=True)
            return P[idx]
        sh_c, sh_s = seam_pts("60|61")
        sh_s = sh_s[sh_s[:, 2] > 145]
        _, af_s = seam_pts("60|62")
        _, ab_s = seam_pts("61|62")
        _, bn_s = seam_pts("61|71")
        bn_s = bn_s[bn_s[:, 2] > 150]
        self.SH, self.AF, self.AB, self.BN = by_z(sh_s), by_z(af_s), by_z(ab_s), by_z(bn_s)
        self.z_ua = float(min(self.AF[0, 2], self.AB[0, 2]))
        self.UA = (self.AF[0] if self.AF[0, 2] <= self.AB[0, 2] else self.AB[0]).copy()
        self.z_sp = float(self.SH[0, 2])
        self.z_np, self.NP = float(self.SH[-1, 2]), self.SH[-1].copy()
        self.z_bn = float(self.BN[0, 2])
        self.z_v = float(st["v_point"])
        secs = [s for s in S["sections"] if s["z"] <= self.z_np + 0.6]
        self.ZS = ZS = np.array([s["z"] for s in secs])

        def ray_hull(H):
            P0 = np.asarray(H, float)
            Ev = np.roll(P0, -1, 0) - P0
            q = P0 - C
            out = np.zeros(len(DIR))
            for k, d in enumerate(DIR):
                den = -d[0] * Ev[:, 1] + d[1] * Ev[:, 0]
                with np.errstate(divide="ignore", invalid="ignore"):
                    r = (-q[:, 0] * Ev[:, 1] + q[:, 1] * Ev[:, 0]) / den
                    u = (d[0] * q[:, 1] - d[1] * q[:, 0]) / den
                ok = (np.abs(den) > 1e-12) & (r > 0) & (u >= -1e-9) & (u <= 1 + 1e-9)
                out[k] = r[ok].max() if ok.any() else np.nan
            bad = np.isnan(out)
            if bad.any():
                out[bad] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), out[~bad], period=len(out))
            return out

        def torso_points(s):
            P = np.array(s["pts"])
            z = s["z"]
            xy, w = P[:, :2], P[:, 2]
            if z <= self.z_ua:
                return xy[(w < 0.5) & (np.abs(xy[:, 0]) < 200)]
            keep = np.abs(xy[:, 0]) < 260
            extra = []
            for sx in (1.0, -1.0):
                side = xy[:, 0] * sx > 0
                if z <= self.z_sp:
                    f, b = self.seam_xy(self.AF, z) * [sx, 1], self.seam_xy(self.AB, z) * [sx, 1]
                    e = b - f
                    cr = lambda p: e[0] * (p[..., 1] - f[1]) - e[1] * (p[..., 0] - f[0])   # noqa: E731
                    keep &= ~side | (np.sign(cr(xy)) == np.sign(cr(C)))
                    extra += [f, b]
                else:
                    qq = self.seam_xy(self.SH, min(z, self.z_np)) * [sx, 1]
                    keep &= ~side | (np.abs(xy[:, 0]) <= abs(qq[0]))
                    extra += [qq]
            return np.r_[xy[keep], np.array(extra)]
        R0 = np.array([ray_hull(pl.hull(torso_points(s))) for s in secs])
        R0 = (R0 + R0[:, (-np.arange(len(TH))) % len(TH)]) / 2
        R = R0.copy()
        iz = np.flatnonzero((ZS >= 123.0) & (ZS <= 153.0))
        for k, t in enumerate(TH):
            tt = min(t, 360 - t)
            if tt > 100.0:
                continue
            wgt = 1.0 if tt <= 80.0 else 1 - (tt - 80.0) / 20.0
            pts = np.c_[ZS[iz] * 10, R0[iz, k]]
            up = []
            for p in pts:
                while len(up) >= 2 and ((up[-1][0] - up[-2][0]) * (p[1] - up[-2][1]) -
                                        (up[-1][1] - up[-2][1]) * (p[0] - up[-2][0])) >= 0:
                    up.pop()
                up.append(p)
            up = np.array(up)
            line = np.interp(pts[:, 0], up[:, 0], up[:, 1])
            R[iz, k] = R0[iz, k] + wgt * (line - R0[iz, k])
        Rs = np.apply_along_axis(lambda r: np.convolve(np.r_[r[-3:], r, r[:3]], np.ones(7) / 7, "valid"), 1, R)
        Rs = np.apply_along_axis(lambda c_: np.convolve(np.pad(c_, 1, mode="edge"), np.ones(3) / 3, "valid"), 0, Rs)
        self.R = np.maximum(Rs, R)
        self.R0 = R0
        HEM = 115.9
        q_hem, a_hem = self.row_arc(HEM, R0)
        self.f_hem = float(a_hem[np.argmax(q_hem[:, 0])] / a_hem[-1])
        q_ua, a_ua = self.row_arc(self.z_ua)
        self.f_ua = float(a_ua[np.argmin(np.linalg.norm(q_ua - self.UA[:2], axis=1))] / a_ua[-1])
        self.HEM = HEM

    @staticmethod
    def seam_xy(P, z):
        return np.array([np.interp(z, P[:, 2], P[:, 0]), np.interp(z, P[:, 2], P[:, 1])])

    def theta_of(self, xy):
        xy = np.asarray(xy, float)
        return np.degrees(np.arctan2(xy[..., 0] - self.C[0], xy[..., 1] - self.C[1])) % 360

    def seam_theta(self, P, z):
        return float(self.theta_of(self.seam_xy(P, z)))

    def row_R(self, z, Rm=None):
        Rm = self.R if Rm is None else Rm
        ZS = self.ZS
        i = int(np.clip(np.searchsorted(ZS, z) - 1, 0, len(ZS) - 2))
        f = np.clip((z - ZS[i]) / (ZS[i + 1] - ZS[i]), 0, 1)
        return Rm[i] * (1 - f) + Rm[i + 1] * f

    def row_arc(self, z, Rm=None):
        q = self.C + self.row_R(z, Rm)[:self.NA, None] * self.DIR[:self.NA]
        return q, np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]

    def P3(self, z, theta, off=0.0):
        r = np.interp(theta, self.TH, self.row_R(z), period=360) + off
        t = math.radians(theta)
        return np.array([self.C[0] + r * math.sin(t), self.C[1] + r * math.cos(t), z * 10])

    def side_theta(self, z):
        f = self.f_hem + (self.f_ua - self.f_hem) * (z - self.HEM) / (self.z_ua - self.HEM)
        q, a = self.row_arc(z)
        return float(np.interp(f * a[-1], a, self.TH[:self.NA]))

    def v_line(self, z):
        Pv = self.P3(self.z_v, 0.0)
        u = (z - self.z_v) / (self.z_np - self.z_v)
        return float(self.theta_of(Pv[:2] + u * (self.NP[:2] - Pv[:2])))

    def outer_theta(self, z, front):
        if z <= self.z_ua + 1e-9:
            return self.side_theta(z)
        if z <= self.z_sp + 1e-9:
            return self.seam_theta(self.AF if front else self.AB, z)
        return self.seam_theta(self.SH, min(z, self.z_np - 0.01))


# ==================================================================================================== Blender: pieces
def poly_hits(P, y):
    """x where the closed polygon P crosses the horizontal line y."""
    Q = np.roll(P, -1, 0)
    m = ((P[:, 1] - y) * (Q[:, 1] - y)) <= 0
    m &= P[:, 1] != Q[:, 1]
    t = (y - P[m, 1]) / (Q[m, 1] - P[m, 1])
    return P[m, 0] + t * (Q[m, 0] - P[m, 0])


def inside_poly(P, q):
    x, y = q
    Q = np.roll(P, -1, 0)
    c = ((P[:, 1] > y) != (Q[:, 1] > y))
    with np.errstate(divide="ignore", invalid="ignore"):
        xi = P[:, 0] + (y - P[:, 1]) * (Q[:, 0] - P[:, 0]) / (Q[:, 1] - P[:, 1])
    return bool(np.sum(c & (x < xi)) % 2)


def seg_dist(P, q):
    Q = np.roll(P, -1, 0)
    d = Q - P
    t = np.clip(((q - P) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1)
    return float(np.linalg.norm(P + d * t[:, None] - q, axis=1).min())


def triangulate(P):
    """The flat piece as triangles: its outline points (kept, in order) and an interior grid, constrained Delaunay."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    nb = len(P)
    lo, hi = P.min(0), P.max(0)
    inner = []
    for y in np.arange(lo[1] + STEP_IN / 2, hi[1], STEP_IN):
        for x in np.arange(lo[0] + STEP_IN / 2, hi[0], STEP_IN):
            q = np.array([x, y])
            if inside_poly(P, q) and seg_dist(P, q) > 0.6 * STEP_IN:
                inner.append(q)
    pts = [Vector((float(a), float(b))) for a, b in np.r_[P, np.array(inner).reshape(-1, 2)]]
    vo, eo, fo, ov, oe, of = delaunay_2d_cdt(pts, [], [list(range(nb))], 1, 1e-5)
    orig = [o[0] if len(o) else -1 for o in ov]
    assert all(o >= 0 for o in orig), "CDT made new points"
    UV = np.array([[pts[o].x, pts[o].y] for o in orig])
    F = [list(f) for f in fo]
    # each output vertex's index in the input: boundary ones are < nb
    return UV, F, np.array(orig)


def signed_dist(V, bvh):
    """mm from each point to the avatar, negative inside (the avatar's faces face out)."""
    from mathutils import Vector
    out = np.empty(len(V))
    for k, v in enumerate(V):
        loc, nrm, _, d = bvh.find_nearest(Vector(v))
        out[k] = d * 1000 * (1 if (Vector(v) - loc).dot(nrm) >= 0 else -1)
    return out


def fold_faces(V, F):
    """Faces turned against a face they share an edge with (a fold in the placed sheet)."""
    Fa = np.array(F)
    N3 = np.cross(V[Fa[:, 1]] - V[Fa[:, 0]], V[Fa[:, 2]] - V[Fa[:, 0]])
    N3 /= np.maximum(np.linalg.norm(N3, axis=1, keepdims=True), 1e-12)
    e2f = {}
    for fi, f in enumerate(F):
        for a_, b_ in zip(f, f[1:] + f[:1]):
            e2f.setdefault((min(a_, b_), max(a_, b_)), []).append(fi)
    return sorted({fi for fs in e2f.values() if len(fs) == 2 and N3[fs[0]] @ N3[fs[1]] < 0 for fi in fs})


def unfold(V, F, rounds=200):
    """Relax the vertices round each fold to their neighbours' mean (two rings) until no face is turned over."""
    V = V.copy()
    nb = {}
    for f in F:
        for a_, b_ in zip(f, f[1:] + f[:1]):
            nb.setdefault(a_, set()).add(b_)
            nb.setdefault(b_, set()).add(a_)
    for it in range(rounds):
        fl = fold_faces(V, F)
        if not fl:
            return V, it
        vs = {v for fi in fl for v in F[fi]}
        for _ in range(2):
            vs |= {w for v in vs for w in nb[v]}
        for v in vs:
            V[v] = 0.5 * V[v] + 0.5 * np.mean([V[w] for w in nb[v]], axis=0)
    return V, rounds


def inflate(V, F, bvh, clear, rounds=60, smooth=0.5):
    """Push the placed piece clear of the avatar as a smooth surface: each round, points nearer than `clear` (mm) move
    out along the avatar's normal to clear + 0.5, then the displacement field is smoothed over the mesh (one Laplacian
    pass), so a push spreads to its neighbours instead of standing one vertex out; a last round pushes without
    smoothing. Returns (V, rounds that moved anything)."""
    from mathutils import Vector
    V = V.copy()
    V0 = V.copy()
    E = np.array(sorted({(min(a, b), max(a, b)) for f in F for a, b in zip(f, f[1:] + f[:1])}))
    deg = np.bincount(E.ravel(), minlength=len(V)).astype(float)
    used = 0
    for it in range(rounds + 1):
        moved = 0
        for k, v in enumerate(V):
            loc, nrm, _, d = bvh.find_nearest(Vector(v))
            sd = d * 1000 * (1 if (Vector(v) - loc).dot(nrm) >= 0 else -1)
            if sd < clear:
                V[k] = np.array(loc + Vector(nrm) * (clear + 0.5) / 1000)
                moved += 1
        if not moved:
            break
        used += 1
        if it < rounds:
            disp = V - V0
            acc = np.zeros_like(disp)
            np.add.at(acc, E[:, 0], disp[E[:, 1]])
            np.add.at(acc, E[:, 1], disp[E[:, 0]])
            avg = acc / np.maximum(deg, 1)[:, None]
            V = V0 + (1 - smooth) * disp + smooth * avg
    return V, used


def pieces(opts):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import patternlib as pl
    global OFF, SLIDE, SOFF
    global NOTCH
    NOTCH = float(opts.get("notch", NOTCH))
    OFF = float(opts.get("off", OFF))
    SLIDE = float(opts.get("slide", SLIDE))
    SOFF = float(opts.get("soff", SOFF))
    D.mkdir(parents=True, exist_ok=True)
    pat = pattern()
    st = pat["notes"]["stations_cm"]
    form = Form(st)
    sole_mm = form.sole

    # ---------------------------------------------------------------- the true body (bust not smoothed), read-only
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    assert all(abs(body.matrix_world[i][j] - (i == j)) < 1e-9 for i in range(4) for j in range(4))
    TB = np.array([v.co[:] for v in body.data.vertices])
    TF = [tuple(p.vertices) for p in body.data.polygons]
    write_obj(D / "true-body.obj", TB, TF, None, "true_body")
    # against the smoothed avatar body (same topology)
    AVB = []
    fv = opts.get("form", "")                   # "" = tee-avatar.obj (drapes v1-v4); "v5" = tee/avatar-v5.obj (the bra form)
    for line in open(D / f"form-{fv}-body.obj" if fv else MDD / "tee-avatar-body.obj"):
        if line.startswith("v "):
            x, z, y = (float(t) for t in line.split()[1:4])
            AVB.append((x, y, z))
    AVB = np.array(AVB)
    dif = np.linalg.norm(AVB - TB, axis=1) * 1000 if len(AVB) == len(TB) else None
    print("OUT true body", len(TB), "vertices; sole", round(float(TB[:, 2].min()), 5),
          "; differs from tee-avatar-body.obj at", None if dif is None else int((dif > 0.01).sum()), "vertices, max",
          None if dif is None else round(float(dif.max()), 2), "mm", flush=True)

    # the avatar MD collides with: for the clearance check of the placement
    AV, AF = [], []
    for line in open(D / f"avatar-{fv}.obj" if fv else MDD / "tee-avatar.obj"):
        if line.startswith("v "):
            x, z, y = (float(t) for t in line.split()[1:4])
            AV.append(Vector((x, y, z)))
        elif line.startswith("f "):
            AF.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]][::-1])   # the swap back un-mirrors
    av_bvh = BVHTree.FromPolygons(AV, AF)

    built, report, outl = {}, {}, {}
    guides = pat["notes"]["guide_rows_flat_y_mm"]
    for pc in pat["pieces"]:
        name = pc["name"]
        P = np.array(pc["points"], float)
        edges = pc["edges"]
        corner_idx = {e: i for e, (i, j) in edges.items()}
        hem_mid = (edges["hem"][0] + edges["hem"][1]) // 2
        # notches: the point moves NOTCH mm into the piece
        for e in NOTCHES[name]:
            i = corner_idx[e]
            t = P[(i + 1) % len(P)] - P[i - 1]
            nrm = np.array([-t[1], t[0]]) / np.linalg.norm(t)          # CCW outline: left of the direction is inside
            P[i] = P[i] + nrm * NOTCH
        ins = float(opts.get("ins", 0))
        if ins > 0 and NOTCHES[name]:
            # an extra outline point `ins` mm beyond each of the notch's two neighbours (dry run v1: the tracer cut a
            # 6 mm line off next to a notch on one side of the front and the back; this tries to make that cut tiny)
            add = {}
            for e in NOTCHES[name]:
                i = corner_idx[e]
                n_ = len(P)
                for a_, b_ in ((i + 1, i + 2), (i - 1, i - 2)):
                    pa, pb = P[a_ % n_], P[b_ % n_]
                    add[(a_ % n_, b_ % n_)] = pa + (pb - pa) / np.linalg.norm(pb - pa) * ins
            newP, remap = [], {}
            n_ = len(P)
            for k in range(n_):
                remap[k] = len(newP)
                newP.append(P[k])
                for (a_, b_), q in add.items():
                    if a_ == k and b_ == (k + 1) % n_:
                        newP.append(q)
                    if b_ == k and a_ == (k + 1) % n_:
                        newP.append(q)
            P = np.array(newP)
            corner_idx = {e: remap[i] for e, i in corner_idx.items()}
        dense = [float(t) for t in opts.get("dense", "0.5,1.0").split(",") if t]
        if dense:
            # extra outline points 0.5 and 1.0 mm either side of every corner and notch: MD's tracer cuts a line off two
            # points from where it starts tracing (a corner or a notch; dry runs v1: 6-8 mm lines left unsewn) and
            # splits a notch into 3 mm lines either side of it. With points this close those lines are 0.5-1 mm,
            # under the 2 mm that sew_by_position drops [mine]
            n_ = len(P)
            add = {}
            for i in set(corner_idx.values()):
                for j in (i - 1, i + 1):
                    pa, pb = P[i], P[j % n_]
                    L_ = np.linalg.norm(pb - pa)
                    add[(i, j % n_)] = [pa + (pb - pa) * (d / L_) for d in dense if d < L_ / 2]
            newP, remap = [], {}
            for k in range(n_):
                remap[k] = len(newP)
                newP.append(P[k])
                k2 = (k + 1) % n_
                if (k, k2) in add:
                    newP += add[(k, k2)]
                if (k2, k) in add:
                    newP += add[(k2, k)][::-1]
            P = np.array(newP)
            corner_idx = {e: remap[i] for e, i in corner_idx.items()}
            hem_mid_in = remap[hem_mid]
        else:
            hem_mid_in = hem_mid
        UV, F, orig = triangulate(P)
        nb = len(P)
        if name in ("front", "back"):
            front = name == "front"
            g = guides[name]
            ys = [(g[k], st[k]) for k in ("hem", "tuck", "band_top", "waist", "stripe4", "stripe3", "stripe2",
                                          "underbust", "stripe1", "bust", "underarm")]
            ysp = P[corner_idx["shoulder_R" if front else "shoulder_L"], 1]
            ynp = P[corner_idx["v_R" if front else "neck"], 1]
            ys += [(ysp, form.z_sp), (ynp, form.z_np - 0.05)]
            ys = sorted(set((round(a, 3), b) for a, b in ys))
            yk, zk = np.array([a for a, _ in ys]), np.array([b for _, b in ys])
            V = []
            for x, y in UV:
                z = float(np.interp(y, yk, zk))
                side = 1.0 if x >= 0 else -1.0
                xs = poly_hits(P, y)
                xs_side = xs[xs * side >= -1e-6] * side
                x_out = float(xs_side.max()) if len(xs_side) else abs(x)
                # the inner edge counts only at the neck: in the lower half the rows run from the centre line even
                # where a hem curved up at the CB (the swayback of v6) leaves the centre outside the piece; measuring
                # from the hem there stretched those rows round the back and squeezed faces to 2 %, and MD traced the
                # back 51 % big
                x_in = 0.0 if (y < 0.5 * float(P[:, 1].max()) or inside_poly(P, (0.0, y + 1e-3))) else \
                    float(xs_side.min()) if len(xs_side) > 1 else 0.0
                u = float(np.clip((abs(x) - x_in) / max(x_out - x_in, 1e-6), 0, 1))
                q, a = form.row_arc(z)
                ths = form.TH[:form.NA]
                th_out = form.outer_theta(z, front)
                if front:
                    a_in = 0.0 if x_in == 0.0 else float(np.interp(form.v_line(max(z, form.z_v)), ths, a))
                    a_out = float(np.interp(th_out, ths, a))
                    arc = a_in + u * (a_out - a_in - GAP / 2)
                    th = float(np.interp(arc, a, ths))
                else:
                    A = a[-1] - a                                        # arc from the centre back
                    a_in = 0.0 if x_in == 0.0 else float(np.interp(form.seam_theta(form.BN, max(z, form.z_bn)), ths, A))
                    a_out = float(np.interp(th_out, ths, A))
                    arc = a_in + u * (a_out - a_in - GAP / 2)
                    th = float(np.interp(arc, A[::-1], ths[::-1]))
                p = form.P3(z, th, OFF)
                wsign = -side if front else side                         # front: flat +X is her right (world -x)
                V.append([wsign * p[0], p[1], p[2] + sole_mm])
            V = np.array(V) / 1000.0
            centre_of = lambda v: np.array([0.0, form.YC / 1000, v[2]])  # noqa: E731
        else:
            arm = json.loads((PAT / "tee-body-sections.json").read_text(encoding="utf-8"))["arm"]
            J, ax, up = np.array(arm["joint_mm"]), np.array(arm["axis"]), np.array(arm["up"])
            fw = -np.array(arm["side"])                                  # toward the front
            left = name == "sleeve_L"
            if not left:
                J, ax, up, fw = J * [-1, 1, 1], ax * [-1, 1, 1], up * [-1, 1, 1], fw * [-1, 1, 1]
            # the sleeve's width at each flat row between its underarm edges (the cap: the underarm line's)
            y_ua = float(P[corner_idx["cap_front" if left else "cap_back"], 1])
            def width(y):
                xs = poly_hits(P, min(y, y_ua - 1e-3))
                return float(xs.max() - xs.min())
            V = []
            for x, y in UV:
                rho = (width(y) + GAP) / (2 * math.pi)
                phi = x / rho
                s = SLIDE + 100.0 + 12.0 * (1 - math.cos(phi)) / 2 - y      # hem s 100 on top, 112 under [pattern]
                sg = 1.0 if left else -1.0                                # sleeve_L: flat +x to the front
                p = J + s * ax + (rho + SOFF) * (math.cos(phi) * up + sg * math.sin(phi) * fw)
                V.append(p)
            V = np.array(V) / 1000.0
            Jm, axm = J / 1000.0, ax
            centre_of = lambda v, Jm=Jm, axm=axm: Jm + axm * float((v - Jm) @ axm)   # noqa: E731
        # clearance: push any point nearer the avatar than MIN_CLEAR out, away from its nearest avatar point
        pushed = 0
        d0 = []
        for v in V:
            loc, nrm, _, d = av_bvh.find_nearest(Vector(v))
            d0.append(d * 1000 * (1 if (Vector(v) - loc).dot(nrm) >= 0 else -1))
        d0 = np.array(d0)
        bad = d0 < MIN_CLEAR
        print("DIAG", name, "before push: min %.1f p5 %.1f p50 %.1f; under %.0f mm: %d of %d" % (
            d0.min(), np.percentile(d0, 5), np.median(d0), MIN_CLEAR, bad.sum(), len(V)), flush=True)
        if bad.any():
            Z = V[bad, 2] * 100 - SOLE * 100
            hz, ed = np.histogram(Z, bins=np.arange(110, 162, 4))
            print("DIAG", name, "under-clear by height (cm):", {int(e): int(h) for e, h in zip(ed, hz) if h},
                  " worst at", np.round(V[np.argmin(d0)] * 1000, 1), flush=True)
            if name.startswith("sleeve"):
                UVb = UV[bad]
                print("DIAG", name, "under-clear flat y range", UVb[:, 1].min().round(1), UVb[:, 1].max().round(1),
                      "flat x", UVb[:, 0].min().round(1), UVb[:, 0].max().round(1), flush=True)
        unf = 0
        if opts.get("push", "1") == "1":
            for _ in range(6):
                V, k1 = unfold(V, F)
                V, pushed = inflate(V, F, av_bvh, MIN_CLEAR)
                unf += k1
                if not fold_faces(V, F):
                    break
        sd = signed_dist(V, av_bvh)
        dmin = float(sd.min())
        # orientation: UV winding against the outward normal (the avatar's normal at the nearest point)
        nflip = 0
        for f in F:
            a_, b_, c_ = V[f[0]], V[f[1]], V[f[2]]
            n3 = np.cross(b_ - a_, c_ - a_)
            outw = np.array(av_bvh.find_nearest(Vector((a_ + b_ + c_) / 3))[1])
            n2 = (UV[f[1]][0] - UV[f[0]][0]) * (UV[f[2]][1] - UV[f[0]][1]) - (UV[f[1]][1] - UV[f[0]][1]) * (UV[f[2]][0] - UV[f[0]][0])
            if (n3 @ outw > 0) != (n2 > 0):
                nflip += 1
                if nflip <= 400 and opts.get("diag") == "1":
                    print("FLIP", name, np.round(UV[f].mean(0), 1).tolist(), np.round(V[f].mean(0) * 1000, 1).tolist())
        folds = fold_faces(V, F)
        if opts.get("diag") == "1":
            for fi in folds[:40]:
                print("FOLD", name, np.round(UV[F[fi]].mean(0), 1).tolist(), np.round(V[F[fi]].mean(0) * 1000, 1).tolist())
        built[name] = dict(V=V, UV=UV, F=F, orig=orig, nb=nb, P=P, corner_idx=corner_idx, hem_mid=hem_mid_in)
        report[name] = dict(vertices=len(V), faces=len(F), push_rounds=pushed, min_to_avatar_mm=round(dmin, 1),
                            faces_wound_inward=nflip, folded_faces=len(folds),
                            unfold_rounds=unf)
        print("OUT", name, report[name], flush=True)

    # ---------------------------------------------------------------- the hem holders (hold=1): the hem held at its station
    # The finished tee's hem is tucked into the skirt's waistband, which holds it at z 115.9 close to the body and pulls
    # it down (the user, 2026-12-12: "tug on the bottom of the shirt"). MD's API has no pin creation, so each body
    # piece's hem is sewn to a narrow frozen strip (HOLD_H mm tall) placed on a ring HOLD_OFF mm off the true body's
    # torso, its top edge at z HOLD_Z (hold_z=) [mine; the skirt's frozen waistband is the model]. The strip's flat
    # top edge is the hem itself, so each hem point is held at the angle round the body its own placed point has.
    pieces_out = list(ORDER)
    if opts.get("hold") == "1":
        hz = float(opts.get("hold_z", HOLD_Z))
        armk = ("Shoulder", "Elbow", "Wrist", "Finger", "Hand")
        armg = {g.index for g in body.vertex_groups if any(k in g.name for k in armk)}
        armw = np.array([sum(e.weight for e in v.groups if e.group in armg) for v in body.data.vertices])
        torso_f = [f for f in TF if all(armw[i] < 0.5 for i in f)]
        tb_bvh = BVHTree.FromPolygons([Vector(v) for v in TB], torso_f)
        # the side seams' angle: where the ring at the hem splits in v5i's worn front : back hem lengths (407 : 399 mm)
        tt_ = np.radians(np.arange(0.0, 180.0001, 0.25))
        rp = []
        for t_ in tt_:
            d = np.array([math.sin(t_), math.cos(t_), 0.0])
            o = np.array([0.0, form.YC / 1000, SOLE + hz / 100])
            hit = tb_bvh.ray_cast(Vector(o + d * 0.5), Vector(-d), 0.6)
            rp.append(np.array(hit[0]) + d * HOLD_OFF / 1000)
        rp = np.array(rp)
        sl_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rp, axis=0), axis=1))]
        seam_deg = float(np.degrees(np.interp(HOLD_FRONT_SHARE * sl_[-1], sl_, tt_)))
        report["hold_ring"] = dict(half_girth_mm=round(sl_[-1] * 1000, 1), seam_deg=round(seam_deg, 1),
                                   front_share=HOLD_FRONT_SHARE)
        print("OUT hold ring", report["hold_ring"], flush=True)
        for name in ("front", "back"):
            b = built[name]
            P, ci = b["P"], b["corner_idx"]
            out_of = {int(o): k for k, o in enumerate(b["orig"])}
            i0 = ci["hem"]
            i1 = min(i for i in ci.values() if i > i0)
            H = P[i0:i1 + 1]                                          # the hem, flat, x rising (CCW)
            th = np.array([math.atan2(b["V"][out_of[i], 0], b["V"][out_of[i], 1] - form.YC / 1000) for i in range(i0, i1 + 1)])
            th = np.unwrap(th)
            # the placed points within 5 mm of the corners were moved by the unfolding (one read -166 deg at the back's
            # corner): the angles are taken from the hem's interior and carried to the ends
            keep = (H[:, 0] - H[0, 0] > 5) & (H[-1, 0] - H[:, 0] > 5)
            th = np.interp(H[:, 0], H[keep, 0], th[keep])
            # the ends onto the side seams (the pieces are placed GAP short of them and unfolded, 14-26 deg short at
            # the hem): an affine stretch of the angles so the hem's two ends sit at +-HOLD_SEAM_DEG
            sgn0 = 1.0 if th[0] > th[-1] else -1.0                    # front: +78 -> -78; back: -78 -> -282
            sd_ = seam_deg + (0.4 if name == "back" else -0.4)         # 1-2 mm apart at the seam: touching edges weld
            t0 = math.radians(sd_) * np.sign(math.sin(th[0]))
            t1 = t0 - sgn0 * (math.radians(360 - 2 * sd_) if name == "back" else math.radians(2 * sd_))
            th = t0 + (th - th[0]) * (t1 - t0) / (th[-1] - th[0])
            # the strip's outline: bottom (x rising), end_R (up), top (the hem, x falling), end_L (down); 3 mm apart,
            # and points 0.5 and 1 mm from each corner (the tracer, as `dense`)
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]
            ts = sorted(set(np.r_[np.arange(0, L[-1], 3.0), [0.5, 1.0, L[-1] - 1.0, L[-1] - 0.5]]) | {L[-1]})
            top = np.c_[np.interp(ts, L, H[:, 0]), np.interp(ts, L, H[:, 1])]
            bot = top - [0, HOLD_H]
            side_pts = lambda a, c: [a + (c - a) * f for f in (0.5 / HOLD_H, 1.0 / HOLD_H, 0.5, 1 - 1.0 / HOLD_H, 1 - 0.5 / HOLD_H)]  # noqa: E731
            Ph = [*bot[:-1], bot[-1], *side_pts(bot[-1], top[-1]), *top[::-1][:-1], top[0], *side_pts(top[0], bot[0])]
            Ph = np.array(Ph)
            nbot = len(bot)
            cih = {"bottom": 0, "end_R": nbot - 1, "top": nbot + 5, "end_L": nbot + 4 + len(top)}
            UVh, Fh, origh = triangulate(Ph)
            # 3D: the ring HOLD_OFF mm off the torso at each height, between the two seam angles, by arc length (the
            # flat hem's x maps evenly onto it; angles read off the placed hem jumped up to 9 deg at the back)
            rings = {}

            def ring(zmm):
                key = round(zmm, 2)
                if key not in rings:
                    tt = np.linspace(t0, t1, 721)
                    pts_ = []
                    for t_ in tt:
                        d = np.array([math.sin(t_), math.cos(t_), 0.0])
                        o = np.array([0.0, form.YC / 1000, SOLE + zmm / 1000])
                        hit = tb_bvh.ray_cast(Vector(o + d * 0.5), Vector(-d), 0.6)
                        assert hit[0] is not None, ("holder ray missed", name, zmm, t_)
                        pts_.append(np.array(hit[0]) + d * HOLD_OFF / 1000)
                    pts_ = np.array(pts_)
                    sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts_, axis=0), axis=1))]
                    rings[key] = (pts_, sl)
                return rings[key]
            Vh = []
            for x, y in UVh:
                yt = float(np.interp(x, H[:, 0], H[:, 1]))
                pts_, sl = ring(hz * 10 + (y - yt))
                u_ = (x - H[0, 0]) / (H[-1, 0] - H[0, 0])
                sv = u_ * sl[-1]
                Vh.append(np.array([np.interp(sv, sl, pts_[:, k]) for k in range(3)]))
            Vh = np.array(Vh)
            hname = "hold_" + name
            nflip = 0
            for f in Fh:
                a_, b_, c_ = Vh[f[0]], Vh[f[1]], Vh[f[2]]
                n3 = np.cross(b_ - a_, c_ - a_)
                outw = np.r_[(a_ + b_ + c_)[:2] / 3 - [0, form.YC / 1000], 0]
                n2 = (UVh[f[1]][0] - UVh[f[0]][0]) * (UVh[f[2]][1] - UVh[f[0]][1]) - (UVh[f[1]][1] - UVh[f[0]][1]) * (UVh[f[2]][0] - UVh[f[0]][0])
                nflip += (n3 @ outw > 0) != (n2 > 0)
            built[hname] = dict(V=Vh, UV=UVh, F=Fh, orig=origh, nb=len(Ph), P=Ph, corner_idx=cih, hem_mid=nbot // 2)
            report[hname] = dict(vertices=len(Vh), faces=len(Fh), faces_wound_inward=int(nflip), top_z_cm=hz,
                                 off_true_body_mm=HOLD_OFF, height_mm=HOLD_H,
                                 min_to_avatar_mm=round(float(signed_dist(Vh, av_bvh).min()), 1))
            print("OUT", hname, report[hname], flush=True)
            pieces_out.append(hname)

    # ---------------------------------------------------------------- piece against piece (as placed)
    bvhs = {n: BVHTree.FromPolygons([Vector(v) for v in b["V"]], b["F"]) for n, b in built.items()}
    for i, a in enumerate(pieces_out):
        for b in pieces_out[i + 1:]:
            ov = bvhs[a].overlap(bvhs[b])
            dmin = min(bvhs[b].find_nearest(Vector(v))[3] for v in built[a]["V"]) * 1000
            report[f"{a}|{b}"] = dict(crossing_face_pairs=len(ov), min_gap_mm=round(dmin, 1))
            print("OUT", a, b, report[f"{a}|{b}"], flush=True)

    # ---------------------------------------------------------------- write: OBJ starting mid-hem, outlines
    for name in pieces_out:
        b = built[name]
        V, UV, F, orig, nb, P = b["V"], b["UV"], b["F"], b["orig"], b["nb"], b["P"]
        ci = b["corner_idx"]
        mid = b["hem_mid"]                                            # input index of the hem's middle point
        out_of = {int(o): k for k, o in enumerate(orig)}
        st_, st2 = out_of[mid], out_of[mid + 1]
        perm = [st_, st2] + [v for v in range(len(V)) if v not in (st_, st2)]
        inv = {o: n for n, o in enumerate(perm)}
        V2, UV2 = V[perm], UV[perm]
        F2 = [[inv[v] for v in f] for f in F]
        k = next(j for j, f in enumerate(F2) if 0 in f and 1 in f)
        f0 = F2[k]
        r = f0.index(0)
        f0 = f0[r:] + f0[:r]
        F2 = [f0] + F2[:k] + F2[k + 1:]
        UVm = UV2 - P.min(0)
        write_obj(D / f"{name}.obj", V2, F2, UVm / 1000.0, name)
        # outline in the UVs' frame, from the hem's start corner round (CCW), corners named by their edge
        names = sorted(ci, key=lambda nm: ci[nm])
        Pm = P - P.min(0)
        rev = {i: nm for nm, i in ci.items()}
        pts, cn = [], []
        for i in range(len(Pm)):
            if i in rev:
                pts.append([float(Pm[i, 0]), float(Pm[i, 1]), 0])
                cn.append(rev[i])
            else:
                pts.append([float(Pm[i, 0]), float(Pm[i, 1]), 2])
        outl[name] = dict(points=pts, corners=cn)
        # placed area against the cut area
        def area(Q):
            return sum(np.linalg.norm(np.cross(Q[f[1]] - Q[f[0]], Q[f[2]] - Q[f[0]])) / 2 for f in F2)
        U3 = np.c_[UVm, np.zeros(len(UVm))]
        report[name]["placed_over_cut_area"] = round(area(V2 * 1000) / area(U3), 4)
        report[name]["flat_mm"] = np.round(np.ptp(P, 0), 1).tolist()
        print("OUT wrote", name, report[name], flush=True)
    (D / "outlines.json").write_text(json.dumps(outl))
    (D / "pieces-report.json").write_text(json.dumps(dict(off=OFF, gap=GAP, slide=SLIDE, soff=SOFF, hold=opts.get("hold") == "1",
                                                          pieces_written=pieces_out, pieces=report),
                                                     indent=1))


# ==================================================================================================== MD: drape
def dialogs_now():
    return sorted(p.name for p in (MDD / "dialogs").glob("*"))


def md_call(code, timeout, log):
    import mdsew
    before = set(dialogs_now())
    r = mdsew.md(code, timeout, watch=False)
    new = sorted(set(dialogs_now()) - before)
    if new:
        log.setdefault("dialogs", []).extend(new)
        print("DIALOGS closed by the watcher:", new, flush=True)
    if isinstance(r, dict) and r.get("dialogs"):
        log.setdefault("dialogs", []).extend(r["dialogs"])
    return r


NEW_PROJECT = """
import utility_api, export_api, pattern_api
log = dict(was=utility_api.GetProjectFilePathW(), patterns=pattern_api.GetPatternCount())
try:
    log["dirty"] = bool(utility_api.CheckZPRJForUnsavedChanges())
except Exception as ex:
    log["dirty"] = "unknown: " + str(ex)
if log["dirty"] is True:
    export_api.ExportZPrjW(BACKUP, False)
    log["saved_open_project_to"] = BACKUP
utility_api.NewProject()
log["now"] = utility_api.GetProjectFilePathW()
log["patterns_after"] = pattern_api.GetPatternCount()
result = log
"""


def seam_runs_mid(lines, total, corners, c1, c2, slack=4.0):
    """mdsew.seam_runs, but each traced line goes to the one seam its middle lies on (a local wrap; the library is
    unchanged). The tracer cuts a notch into two 3 mm lines, one each side of it; with mdsew's slack both seams that
    meet at the notch claimed the same bit (dry run v1). Lines under 2 mm sew nothing and are dropped (the skirt)."""
    a, b = corners[c1], corners[c2]
    fwd = (b - a) % total
    if fwd > total / 2:
        L, sign = (a - b) % total, -1
    else:
        L, sign = fwd, 1

    def t_of(s_):
        d = ((s_ - a) * sign) % total
        if d > total - 5:
            d -= total
        return d / L
    out = []
    for i, n, s0, s1 in lines:
        t0, t1 = t_of(s0), t_of(s1)
        if abs(t1 - t0) > 0.5 + 1e-9 and n < L * 0.6:               # a short line read across the wrap: not this seam
            continue
        tm = (t0 + t1) / 2
        if n >= 2.0 and 0.0 < tm < 1.0 and abs(abs(t1 - t0) * L - n) < max(3.0, .05 * n):
            out.append((i, n, t0, t1))
    return out, L


def find_stray(O, fit, order, seams, pairs, most=12.0):
    """The first traced line under `most` mm that lies on a seam, is left unsewn, and has a neighbour on the same seam:
    (piece, the point they share, its length)."""
    import mdsew
    sewn = set()
    for a, la, b, lb, _ in pairs:
        sewn.add((order[a], la))
        sewn.add((order[b], lb))
    for a, a1, a2, b, b1, b2 in seams:
        for pc, c1, c2 in ((a, a1, a2), (b, b1, b2)):
            runs, L = seam_runs_mid(fit[pc]["lines"], fit[pc]["total"], mdsew.edge_params(O[pc])[2], c1, c2)
            idx = {r[0] for r in runs}
            n = len(fit[pc]["lines"])
            for i, ln, t0, t1 in runs:
                if (pc, i) in sewn or ln >= most:
                    continue
                if (i - 1) % n in idx:
                    return pc, i, ln
                if (i + 1) % n in idx:
                    return pc, (i + 1) % n, ln
    return None


def drape(opts):
    import mdsew
    log = {}
    tag = opts.get("tag", "v1")
    O = json.loads((D / "outlines.json").read_text())
    pat = pattern()
    seams = seams_spec(pat)
    rep = json.loads((D / "pieces-report.json").read_text())
    hold = bool(rep.get("hold"))
    pcs = rep.get("pieces_written", ORDER) if hold else ORDER
    if hold:
        # each body piece's hem (its "hem" corner, x lowest, to the next corner) to its holder's top (end_L to top)
        for name in ("front", "back"):
            e = {k: v for k, v in next(p_ for p_ in pat["pieces"] if p_["name"] == name)["edges"].items()}
            nxt = next(k for k, (a, b) in e.items() if a == e["hem"][1])
            seams.append((name, "hem", nxt, "hold_" + name, "end_L", "top"))
    names = dict(NAMES, hold_front="Hold front", hold_back="Hold back")
    r = md_call(mdsew.md_vars(BACKUP=f"{D.as_posix()}/open-project-before-{tag}.zprj") + NEW_PROJECT, 120, log)
    print("new project", r, flush=True)
    if r.get("error"):
        raise SystemExit(r["error"])
    log["new_project"] = r["result"]
    mirrors = [] if opts.get("mirror", "1") == "0" else MIRRORS
    order = mdsew.placed_order(pcs, mirrors)
    r = md_call(mdsew.md_vars(CLEAN="", AVATAR=(D / f"avatar-{opts['form']}.obj" if opts.get("form") else MDD / "tee-avatar.obj").as_posix(),
                              OBJS=[f"{D.as_posix()}/{n}.obj" for n in pcs], ORDER=pcs, MIRRORS=mirrors,
                              NAMES=[names[n] for n in order]) + mdsew.PLACE, 900, log)
    if r.get("error"):
        raise SystemExit(r["error"])
    placed = r["result"]["pieces"]
    (D / f"placed-{tag}.json").write_text(json.dumps(placed))
    mdsew.seam_runs = seam_runs_mid
    pairs, fit, report = mdsew.sew_by_position(O, placed, order, seams, by=opts.get("by", "box"),
                                                slack=float(opts.get("slack", 6)))
    # merge=1 (dead end, dry run v1): merge a stray traced line into its neighbour with pattern_api.DeletePoint. MD
    # redraws the merged line as its chord (the back's curved side 224.9 -> 205.8 mm) and on a mirrored pair deletes on
    # both and shifts the line numbering by one; the strays are kept short by `dense` in `pieces` instead.
    merged = []
    for _ in range(12 if opts.get("merge") == "1" else 0):
        stray = find_stray(O, fit, order, seams, pairs)
        if not stray:
            break
        n, pt, ln = stray
        r = md_call(mdsew.md_vars(P=order.index(n), K=pt) + "import pattern_api\npattern_api.DeletePoint(P, K)\n"
                    + mdsew.READ_LINES, 120, log)
        if r.get("error"):
            raise SystemExit(r["error"])
        placed = r["result"]
        merged.append((n, pt, round(ln, 1)))
        pairs, fit, report = mdsew.sew_by_position(O, placed, order, seams, by=opts.get("by", "box"),
                                                    slack=float(opts.get("slack", 6)))
    print("stray lines merged (piece, point, mm):", merged, flush=True)
    log["merged_strays"] = merged
    (D / f"placed-{tag}-merged.json").write_text(json.dumps(placed))
    shrink = mdsew.shrinkage(fit, order)
    frozen = [order.index(n) for n in order if n.startswith("hold_")]
    for k in frozen:
        shrink[k] = 100.0                                            # frozen where placed
    print("shrinkage back to the cut size, % per piece:", dict(zip(order, shrink)))
    for n in order:
        f, sc = fit[n], fit[n]["scale"]
        print(f"{n}: {len(f['lines'])} traced lines; MD's piece {100 * (1 / sc[0] - 1):+.2f}% across, "
              f"{100 * (1 / sc[1] - 1):+.2f}% up; points within {f['worst']:.1f} mm of the draft")
    print("\n".join(report), flush=True)
    log.update(order=order, shrink=dict(zip(order, shrink)), sewing=report, pairs=pairs,
               traced={n: [round(l[1], 1) for l in fit[n]["lines"]] for n in order})
    if opts.get("dry") == "1":
        (D / f"drape-{tag}-log.json").write_text(json.dumps(log, indent=1, default=str))
        return
    fab = FABDIR + FABRICS[opts.get("fabric", "jersey")] + ".zfab"
    steps = [int(s) for s in opts.get("steps", "100,300,600,900,1200").split(",")]
    head = mdsew.md_vars(DRAPE=f"{D.as_posix()}/drape-{tag}-", ZPRJ=f"{D.as_posix()}/tangerine-tee-{tag}.zprj",
                         FABRIC=fab, PAIRS=pairs, LAYER=[0] * len(order), SHRINK=shrink,
                         FROZEN=frozen, PD=float(opts.get("pd", 7)), STEPS=steps)
    r = md_call(head + mdsew.SIMULATE, 3000, log)
    print("MD", r.get("error") or r["result"], flush=True)
    log["simulate"] = r.get("error") or r["result"]
    r = md_call("import fabric_api, pattern_api, utility_api\n"
                "result = dict(fabric=[fabric_api.GetFabricName(fabric_api.GetFabricIndexForPattern(p)) for p in range(pattern_api.GetPatternCount())],"
                " quality=str(utility_api.GetSimulationQuality()), path=utility_api.GetProjectFilePathW())", 120, log)
    log["state"] = r.get("error") or r["result"]
    print("state", log["state"])
    log["settings"] = dict(fabric=opts.get("fabric", "jersey"), pd=float(opts.get("pd", 7)), steps=steps, hold=hold,
                           frozen=[order[k] for k in frozen])
    (D / f"drape-{tag}-log.json").write_text(json.dumps(log, indent=1, default=str))


def measure(opts):
    import mdsew
    tag = opts.get("tag", "v1")
    steps = opts.get("steps", "100,300,600,900,1200").split(",")
    frames = [(fr, D / f"drape-{tag}-{fr}.obj") for fr in ["start"] + steps]
    frames = [f for f in frames if f[1].exists()]
    print("\n".join(mdsew.measure_lines(mdsew.measure_drape(frames, D / "true-body.obj"), frames,
                                        height_offset_cm=-SOLE * 100)))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cmd = args[0] if args else ""
    opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
    if cmd == "pieces":
        pieces(opts)
    elif cmd == "drape":
        drape(opts)
    elif cmd == "measure":
        measure(opts)
    else:
        raise SystemExit(__doc__)
