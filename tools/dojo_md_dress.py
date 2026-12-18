"""Dojo Outfit, the dress in Marvelous Designer (stage 2b; references/marvelous-designer.md §8, after the Kunoichi top
tools/kunoichi_md_made.py and the Gladiatrix mini tools/gladiatrix_md_mini.py).

  tools\\bin\\blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1
      --python tools/dojo_md_dress.py -- prep
          the avatar (the Kunoichi top's avatar above the hips, closed head and neck, + HUM_F's legs, no hands), the obi
          stand-in (frozen: the obi holds the dress at the waist), each piece as an OBJ on the body where it was drafted
          with its flat pattern as UVs, and outlines.json
  python tools/dojo_md_dress.py drape [tag=a] [pd=6] [steps=100,300,600] [dry=1] [alone=1]
  python tools/dojo_md_dress.py measure [tag=a] [steps=100,300,600]

MD 2025.2 open with the md-mcp listener (port 7421); CPU solver only. Pieces from projects/dojo/pattern/ (dojo_pattern.py).
OBJs for MD: (x, z, y) metres, faces reversed (the swap mirrors). Writes projects/dojo/md/.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
PAT = ROOT / "projects/dojo/pattern"
D = ROOT / "projects/dojo/md"
KUNOICHI_AVATAR = ROOT / "reference/game/kunoichi/md-top/avatar.obj"
FABRIC = "C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/V2_Woven_Satin_1.zfab"

ORDER = ["front_r", "front_l", "back_l", "back_r", "panel_front", "panel_back", "obi"]   # mock wrap: no collar piece
NAMES = {"front_r": "Front R (under)", "front_l": "Front L (over)", "back_l": "Back L", "back_r": "Back R",
         "collar": "Collar band", "panel_front": "Front panel", "panel_back": "Back panel", "obi": "Obi stand-in (frozen)"}
LAYER = {"front_r": 0, "front_l": 0, "back_l": 0, "back_r": 0, "collar": 1, "panel_front": 0, "panel_back": 0, "obi": 2}
OBI = (1.185, 1.30)             # the obi's band [pieces: obi 118.5-130]
OVER_LIFT = 0.0                # the over (left) front placed this far out, so the wrap's layers start apart [mine]
OBI_OFF = .007                  # the stand-in's inner face off the body's tape line: dress (3 mm on the form) + room [mine]
PANEL_CLEAR = .015              # the panels placed this far off the body, row by row [mine; method: >= 12 mm]
SEAMS = [("front_l", "snp_f", "sh_f", "back_l", "snp_b", "sh_b"),
         ("front_r", "snp_f", "sh_f", "back_r", "snp_b", "sh_b"),
         ("front_l", "sf_bot", "sf_top", "back_l", "sb_bot", "sb_top"),
         ("front_r", "sf_bot", "sf_top", "back_r", "sb_bot", "sb_top"),
         ("back_l", "cb_bot", "cb_top", "back_r", "cb_bot", "cb_top"),
         ("front_r", "v_x", "cross_bot", "front_l", "v_x", "cross_bot"),   # the mock wrap's seam
         ("panel_front", "tl", "tr", "front_l", "cross_bot", "n_side"),   # (with darts: replaced below)
         ("panel_back", "tm", "tl", "back_l", "cb_bot", "notch"),        # the back panel's u runs from her left
         ("panel_back", "tr", "tm", "back_r", "notch", "cb_bot")]


DART_SEAMS = [("panel_front", "tl", "pn1", "front_l", "cross_bot", "dart1_lo"),
              ("panel_front", "pn1", "pn2", "front_l", "dart1_hi", "dart2_lo"),
              ("panel_front", "pn2", "tr", "front_l", "dart2_hi", "n_side"),
              ("front_l", "dart1_lo", "dart1_tip", "front_l", "dart1_hi", "dart1_tip"),   # under-bust dart, her right
              ("front_l", "dart2_lo", "dart2_tip", "front_l", "dart2_hi", "dart2_tip")]   # under-bust dart, her left


DART_SEAM_1 = [("panel_front", "tl", "pn1", "front_l", "cross_bot", "dart_lo"),
               ("panel_front", "pn1", "tr", "front_l", "dart_hi", "n_side"),
               ("front_l", "dart_lo", "dart_tip", "front_l", "dart_hi", "dart_tip")]          # the under-bust dart


def seams_for(outl):
    """SEAMS, with the over front's darts (drape a5 on) when its outline has them."""
    if "dart_tip" in outl.get("front_l", {}).get("corners", []):
        return [x for x in SEAMS if x[0] != "panel_front"] + DART_SEAM_1
    if "dart1_tip" in outl.get("front_l", {}).get("corners", []):
        return [x for x in SEAMS if x[0] != "panel_front"] + DART_SEAMS
    return SEAMS


def write_obj(path, V, F, UV, name):
    """V in Blender metres -> MD frame (x, z, y); the swap mirrors, so faces are reversed."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    if UV is not None:
        lines += [f"vt {u:.6f} {v:.6f}" for u, v in UV]
        lines += ["f " + " ".join(f"{i + 1}/{i + 1}" for i in f[::-1]) for f in F]
    else:
        lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in F]
    Path(path).write_text("\n".join(lines) + "\n")


def outline_of(pts_mm, corners, step=4.0):
    """An md_outline-style dict from a polygon (mm, ccw) whose every vertex is a named corner: spline points every
    `step` mm between them."""
    out = []
    n = len(pts_mm)
    for k in range(n):
        a, b = np.array(pts_mm[k], float), np.array(pts_mm[(k + 1) % n], float)
        out.append([a[0], a[1], 0])
        m = int(np.linalg.norm(b - a) // step)
        for j in range(1, m):
            q = a + (b - a) * j / m
            out.append([q[0], q[1], 2])
    return dict(points=out, corners=list(corners), ccw=True)


# =================================================================================================== prep (Blender) ===
def prep():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import patternlib as pl
    D.mkdir(parents=True, exist_ok=True)
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    dg = bpy.context.evaluated_depsgraph_get()
    arm_groups = {g.index for g in body.vertex_groups if any(k in g.name for k in (
        "Arm", "Elbow", "Wrist", "Hand", "Finger", "Thumb", "Index", "Middle", "Ring", "Pinky"))}
    armw = np.array([sum(g.weight for g in v.groups if g.group in arm_groups) for v in body.data.vertices])
    e = body.evaluated_get(dg)
    m = e.to_mesh()
    BV = np.array([tuple(body.matrix_world @ v.co) for v in m.vertices])
    BF = [tuple(p.vertices) for p in m.polygons]
    e.to_mesh_clear()
    tree = BVHTree.FromPolygons([Vector(q) for q in BV], BF)

    # --- the avatar: the Kunoichi top's (HUM_F above the hips with its neck field and closed head) + legs ---------------
    KV, KF = [], []
    for line in open(KUNOICHI_AVATAR):
        if line.startswith("v "):
            x, y, z = (float(t) for t in line.split()[1:4])
            KV.append((x, z, y))                                   # back to Blender axes
        elif line.startswith("f "):
            KF.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]][::-1])
    KV = np.array(KV)
    d_ = [tree.find_nearest(Vector(q))[3] for q in KV[(KV[:, 2] > 1.0) & (KV[:, 2] < 1.4)][::20]]
    print(f"OUT Kunoichi avatar against this body, 1.0-1.4 m: median {1000 * np.median(d_):.2f} mm, p95 "
          f"{1000 * np.percentile(d_, 95):.2f} mm", flush=True)
    LEGF = [f for f in BF if all(.40 <= BV[i, 2] <= 1.00 for i in f) and max(armw[i] for i in f) < .3]
    used = sorted({i for f in LEGF for i in f})
    re_ = {o: k + len(KV) for k, o in enumerate(used)}
    AV = np.vstack([KV, BV[used]])
    AF = KF + [[re_[i] for i in f] for f in LEGF]
    write_obj(D / "avatar.obj", AV, AF, None, "avatar")
    print(f"OUT avatar: {len(AV)} vertices, {len(AF)} faces, z {AV[:, 2].min():.3f}-{AV[:, 2].max():.3f}", flush=True)

    TF = [f for f in BF if max(armw[i] for i in f) < .3]

    def slice_(z, dz=None):
        """The body's section at height z (the plane cut through its faces, arms and hands left out)."""
        return np.array(pl.slice_points(BV, TF, z))

    # --- the body pieces: their OBJs again in MD's frame, outlines with the notches named ------------------------------
    O = json.loads((PAT / "outlines.json").read_text())
    outl = {}
    mesh3d = {}
    for kind, sides in (("front", ("l",)), ("under", ("r",)), ("back", ("l", "r"))):
        M_ = json.loads((PAT / f"mesh_{kind}.json").read_text())
        UV, P, F = np.array(M_["uv"]), np.array(M_["p"]), M_["f"]
        for side in sides:
            key = f"{'front' if kind == 'under' else kind}_{side}"
            if side == "l":
                Pk, UVk, Fk = P, UV, F
            else:
                Pk = P * [-1, 1, 1]
                UVk = UV.copy()
                UVk[:, 0] = UVk[:, 0].max() - UVk[:, 0]
                Fk = [f[::-1] for f in F]
            if key == "front_l":                                    # the over front laid on top of the under one
                Pk = np.array([q + np.array(tree.find_nearest(Vector(q))[1]) * OVER_LIFT for q in Pk])
            write_obj(D / f"{key}.obj", Pk, Fk, UVk, key)
            mesh3d[key] = (Pk, UVk, Fk)
            o = json.loads(json.dumps(O[key]))
            cn = o["corners"]
            ci = [i for i, q in enumerate(o["points"]) if q[2] == 0]
            if kind == "front" and cn.count("notch") == 1:          # the mock wrap's over front: the panel's corner
                cn[cn.index("notch")] = "n_side"
            elif kind == "front":                                   # name the two notches by their neighbours
                n_ = len(cn)
                for k in range(n_):
                    if cn[k] == "notch":
                        nb = {cn[(k - 1) % n_], cn[(k + 1) % n_]}
                        cn[k] = "n_cross" if "cross_bot" in nb else "n_side"
                # a notch within 6 mm of the crossing's end is no corner: the panel sews to the end itself
                kc = cn.index("cross_bot")
                kn = cn.index("n_cross")
                pa, pb = o["points"][ci[kc]], o["points"][ci[kn]]
                if math.dist(pa[:2], pb[:2]) < 6:
                    o["points"][ci[kn]][2] = 2
                    del cn[kn]
            o["corners"] = cn
            outl[key] = o
            print(f"OUT {key}: corners {' > '.join(cn)}", flush=True)

    def corner_3d(key, name):
        Pk, UVk, _ = mesh3d[key]
        o = outl[key]
        ci = [i for i, q in enumerate(o["points"]) if q[2] == 0]
        q = np.array(o["points"][ci[o["corners"].index(name)]][:2]) / 1000
        return int(np.argmin(np.linalg.norm(UVk - q, axis=1)))

    # the over front's crossing point lies on a smooth line: a 0.8 mm notch there, or MD's tracer keeps one line and
    # the mock wrap's seam has nothing to sew to
    Pk, UVk, Fk = mesh3d["front_l"]
    iv = corner_3d("front_l", "v_x")
    c_ = UVk.mean(0)
    UVk = UVk.copy()
    UVk[iv] += (c_ - UVk[iv]) / np.linalg.norm(c_ - UVk[iv]) * .0008
    mesh3d["front_l"] = (Pk, UVk, Fk)
    write_obj(D / "front_l.obj", Pk, Fk, UVk, "front_l")

    def path(key, a, b):
        """The piece's boundary from corner a to corner b (3D), the way that passes no other corner."""
        Pk, UVk, Fk = mesh3d[key]
        loop = pl.boundary_loop(Fk)
        cs = {corner_3d(key, nm) for nm in outl[key]["corners"]}
        ia, ib = loop.index(corner_3d(key, a)), loop.index(corner_3d(key, b))
        for step in (1, -1):
            run, k = [loop[ia]], ia
            while True:
                k = (k + step) % len(loop)
                run.append(loop[k])
                if k == ib or loop[k] in cs:
                    break
            if k == ib:
                return Pk[run], Pk
        raise ValueError((key, a, b))

    plan = json.loads((PAT / "dress.json").read_text())
    pc = {p["name"]: p for p in plan["pieces"]}
    if "collar" in pc:                                              # drapes a-b; the mock wrap has no collar piece
        # --- the collar band: a ribbon on the neck edge, rising off the body and leaning onto the garment -----------------
        plan = json.loads((PAT / "dress.json").read_text())
        pc = {p["name"]: p for p in plan["pieces"]}
        seg = [("front_r", "cross_bot", "snp_f"), ("back_r", "snp_b", "cb_top"), ("back_l", "cb_top", "snp_b"),
               ("front_l", "snp_f", "cross_bot")]
        cpts = pc["collar"]["points"]
        xs = [q[0] for q in cpts if q[1] == 0.0]                         # c0..c4 along the bottom, mm
        W = max(q[1] for q in cpts)
        rows_P, rows_u = [], []
        for k, (key, a, b) in enumerate(seg):
            Pp, Pall = path(key, a, b)
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))]
            n_ = max(int(L[-1] / .004), 2)
            for j in range(n_ + (1 if k == 3 else 0)):
                s = L[-1] * j / n_
                i = min(int(np.searchsorted(L, s, side="right")) - 1, len(Pp) - 2)
                t = (s - L[i]) / max(L[i + 1] - L[i], 1e-9)
                q = Pp[i] + (Pp[i + 1] - Pp[i]) * t
                tan = Pp[i + 1] - Pp[i]
                tan = tan / np.linalg.norm(tan)
                _, nrm, _, _ = tree.find_nearest(Vector(q))
                nrm = np.array(nrm)
                near = Pall[np.linalg.norm(Pall - q, axis=1) < .04]
                g = near.mean(0) - q
                g -= nrm * g.dot(nrm) + tan * g.dot(tan)
                g = g / (np.linalg.norm(g) or 1)
                acr = nrm + .5 * g
                acr /= np.linalg.norm(acr)
                rows_P.append([q + nrm * .002 + acr * (W / 1000) * r / 6 for r in range(7)])
                rows_u.append(xs[k] + (xs[k + 1] - xs[k]) * j / n_)
        CV, CUV, CF = [], [], []
        for i, (rp, u) in enumerate(zip(rows_P, rows_u)):
            for r, q in enumerate(rp):
                CV.append(q)
                notch = r == 0 and any(abs(u - x) < 1e-6 for x in xs[1:-1])
                CUV.append((u / 1000, .0008 if notch else W / 1000 * r / 6))   # a notch: the tracer splits the line there
        for i in range(len(rows_P) - 1):
            for r in range(6):
                a = i * 7 + r
                CF.append([a, a + 7, a + 8, a + 1])
        write_obj(D / "collar.obj", CV, CF, CUV, "collar")
        outl["collar"] = outline_of([(x, .8 if 0 < k < 4 else 0) for k, x in enumerate(xs)] + [(xs[-1], W), (xs[0], W)], ["c0", "c1", "c2", "c3", "c4", "e_l", "e_r"])

    # --- the panels: flat across, row by row PANEL_CLEAR off the body in front of / behind them ------------------------
    for key, sgn in (("panel_front", 1), ("panel_back", -1)):
        pts = pc[key]["points"]
        Wp, Lp = max(q[0] for q in pts), max(q[1] for q in pts)
        z_top = 1.21
        zs = np.linspace(z_top - Lp / 1000, z_top, int(Lp / 8) + 1)
        ys = []
        for z in zs:
            s_ = slice_(z)
            s_ = s_[np.abs(s_[:, 0]) < Wp / 2000 + .01]
            ys.append(sgn * (sgn * s_[:, 1]).max() + sgn * PANEL_CLEAR)
        ys = np.array(ys)
        xs_ = np.linspace(-Wp / 2000, Wp / 2000, int(Wp / 8) + 1)
        PV, PUV, PF = [], [], []
        top_u = (pc[key].get("notes") or {}).get("top_u_mm") if key == "panel_front" else None
        # the front panel's top meets the over front's lower edge in three lengths between its darts (a5): a 0.8 mm
        # notch at the grid column nearest each mouth, as the back panel's middle
        notch_j = [int(np.argmin(np.abs(xs_ + Wp / 2000 - u / 1000))) for u in top_u] if top_u else []
        for i, z in enumerate(zs):
            for j, x in enumerate(xs_):
                PV.append((x, ys[i], z))
                v = z - zs[0]
                if sgn > 0 and i == len(zs) - 1 and j in notch_j:
                    v -= .0008
                if sgn < 0 and i == len(zs) - 1 and abs(x) < 1e-9:
                    v -= .0008                                     # a notch at the top's middle: two seams meet there
                PUV.append(((x + Wp / 2000) if sgn > 0 else (Wp / 2000 - x), v))
        nc = len(xs_)
        for i in range(len(zs) - 1):
            for j in range(nc - 1):
                a = i * nc + j
                PF.append([a, a + 1, a + nc + 1, a + nc] if sgn > 0 else [a, a + nc, a + nc + 1, a + 1])
        write_obj(D / f"{key}.obj", PV, PF, PUV, key)
        if key == "panel_front" and len(notch_j) == 1:
            u1 = 1000 * (xs_[notch_j[0]] + Wp / 2000)
            outl[key] = outline_of([(0, 0), (Wp, 0), (Wp, Lp), (u1, Lp - .8), (0, Lp)], ["bl", "br", "tr", "pn1", "tl"])
        elif key == "panel_front" and notch_j:
            u1, u2 = sorted(1000 * (xs_[j] + Wp / 2000) for j in notch_j)
            outl[key] = outline_of([(0, 0), (Wp, 0), (Wp, Lp), (u2, Lp - .8), (u1, Lp - .8), (0, Lp)],
                                   ["bl", "br", "tr", "pn2", "pn1", "tl"])
        elif key == "panel_front":
            outl[key] = outline_of([(0, 0), (Wp, 0), (Wp, Lp), (0, Lp)], ["bl", "br", "tr", "tl"])
        else:
            outl[key] = outline_of([(0, 0), (Wp, 0), (Wp, Lp), (Wp / 2, Lp - .8), (0, Lp)], ["bl", "br", "tr", "tm", "tl"])
        print(f"OUT {key}: {Wp:.0f} x {Lp:.0f} mm, y {ys.min():.3f}..{ys.max():.3f}", flush=True)

    # --- the obi stand-in: the tape line (each slice's convex hull) + OBI_OFF, a ring with a 3 mm gap at the CB ------
    zs = np.arange(OBI[0], OBI[1] + 1e-9, .005)
    angs = np.radians(np.arange(-88.5, 271.5 - 1e-9, 2.0))         # from just past the CB round to just before it
    cy0 = float(np.mean([(slice_(z)[:, 1].max() + slice_(z)[:, 1].min()) / 2 for z in zs]))
    OV, rows = [], []
    for z in zs:
        s_ = slice_(z)
        H = pl.hull(s_[np.abs(s_[:, 0]) < .20][:, :2])               # the torso only: the elbows reach in at 130
        H = np.asarray(H)
        row = []
        for t in angs:
            d = np.array([math.cos(t), math.sin(t)])
            best = 0.0
            for a_, b_ in zip(H, np.roll(H, -1, 0)):
                e_ = b_ - a_
                den = d[0] * e_[1] - d[1] * e_[0]
                if abs(den) < 1e-12:
                    continue
                tt = (a_[0] * e_[1] - (a_[1] - cy0) * e_[0]) / den
                uu = (a_[0] * d[1] - (a_[1] - cy0) * d[0]) / den
                if tt > 0 and -1e-9 <= uu <= 1 + 1e-9:
                    best = max(best, tt)
            row.append((d[0] * (best + OBI_OFF), cy0 + d[1] * (best + OBI_OFF), z))
        rows.append(row)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(rows[len(rows) // 2])[:, :2], axis=0), axis=1))]
    OUV = []
    for i, row in enumerate(rows):
        for j, q in enumerate(row):
            OV.append(q)
            OUV.append((arc[j], zs[i] - zs[0]))
    na = len(angs)
    OF = []
    for i in range(len(zs) - 1):
        for j in range(na - 1):
            a = i * na + j
            OF.append([a, a + na, a + na + 1, a + 1])
    write_obj(D / "obi.obj", OV, OF, OUV, "obi")
    outl["obi"] = outline_of([(0, 0), (arc[-1] * 1000, 0), (arc[-1] * 1000, (zs[-1] - zs[0]) * 1000),
                              (0, (zs[-1] - zs[0]) * 1000)], ["o_bl", "o_br", "o_tr", "o_tl"])
    print(f"OUT obi stand-in: {1000 * arc[-1]:.0f} x {1000 * (zs[-1] - zs[0]):.0f} mm, {OBI_OFF * 1000:.0f} mm off the "
          "tape line", flush=True)
    (D / "outlines.json").write_text(json.dumps(outl))
    print("OUT wrote", D, flush=True)


# ======================================================================================== MD: drape and measure ===
def drape(opts):
    import mdsew
    from mdsew import md
    O = json.loads((D / "outlines.json").read_text())
    drop = set(opts.get("drop", "").split(",")) - {""}                  # leave pieces out (a test: drop=collar)
    order = [n for n in ORDER if not (opts.get("alone") == "1" and n == "obi") and n not in drop]
    r = md("import utility_api\nutility_api.NewProject()\nresult = 1", watch=False)
    if r.get("error"):
        raise SystemExit(r["error"])
    r = md(mdsew.md_vars(CLEAN="", AVATAR=(D / opts.get("avatar", "avatar.obj")).as_posix(), OBJS=[f"{D.as_posix()}/{n}.obj" for n in order],
                         ORDER=order, MIRRORS=[], NAMES=[NAMES[n] for n in order]) + mdsew.PLACE, 900, watch=False)
    if r.get("error"):
        raise SystemExit(r["error"])
    pieces = r["result"]["pieces"]
    seams = [s for s in seams_for(O) if s[0] in order and s[3] in order]
    pairs, fit, report = mdsew.sew_by_position(O, pieces, order, seams)
    shrink = mdsew.shrinkage(fit, order)
    if "obi" in order:
        shrink[order.index("obi")] = 100.0                           # frozen: it holds where it was placed
    print("shrinkage back to the cut size, % per piece:", dict(zip(order, shrink)))
    for n in order:
        f, sc = fit[n], fit[n]["scale"]
        print(f"{n}: {len(f['lines'])} traced lines; MD's piece {100 * (1 / sc[0] - 1):+.2f}% across, "
              f"{100 * (1 / sc[1] - 1):+.2f}% up; points within {f['worst']:.1f} mm of the draft")
    print("\n".join(report))
    if opts.get("dry") == "1":
        return
    tag = opts.get("tag", "a")
    head = mdsew.md_vars(DRAPE=f"{D.as_posix()}/drape-{tag}-", ZPRJ=f"{D.as_posix()}/dojo-dress-{tag}.zprj",
                         FABRIC=FABRIC, PAIRS=pairs, LAYER=[LAYER[n] for n in order], SHRINK=shrink,
                         COLL=[float(opts.get("coll_" + n, 0)) for n in order],
                         FROZEN=[order.index("obi")] if "obi" in order else [], PD=float(opts.get("pd", 6)),
                         STEPS=[int(s) for s in opts.get("steps", "100,300,600").split(",")])
    r = md(head + mdsew.SIMULATE, 3000, watch=False)
    print("MD", r.get("error") or r["result"])


def measure(opts):
    import mdsew
    tag = opts.get("tag", "a")
    frames = [(fr, D / f"drape-{tag}-{fr}.obj") for fr in ["start"] + opts.get("steps", "100,300,600").split(",")]
    print("\n".join(mdsew.measure_lines(mdsew.measure_drape(frames, D / "avatar.obj"), frames)))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cmd = argv[0] if argv else ""
    opts = dict(a.split("=", 1) for a in argv[1:] if "=" in a)
    if cmd == "prep":
        prep()
    elif cmd == "drape":
        drape(opts)
    elif cmd == "measure":
        measure(opts)
    else:
        raise SystemExit(__doc__)
