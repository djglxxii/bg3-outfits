"""STUDY (2026-12-12, not production): controlled Marvelous Designer drapes of the Tangerine Tide knit tee, one change at
a time, every file under reference/game/tangerine-tide/md/tee-study/<tag>/. Wraps the tee's own tools unchanged
(tools/tangerine_tide_md_tee.py, tools/render_tangerine_tide_md_tee.py, tools/tangerine_tide_tee_form.py) by pointing
their folders at the study's; the pattern comes from tools/study_md_tee_pattern.py (draft tag=<tag>).

  tools\\bin\\blender.cmd --background reference/game/tangerine-tide/md/workbench-snapshot.blend --python-exit-code 1
      --python tools/study_md_tee_run.py -- form tag=E5 [bridge_in=1.0]
          a dress form (tangerine_tide_tee_form.py) into the tag's folder; bridge_in (m) behind the tape line (1.0 = none)
      --python tools/study_md_tee_run.py -- pieces tag=E1 [form=v5] [form_src=<tag or "tee">] [hold=1] ...
          the placed pieces (tangerine_tide_md_tee.pieces); the form's avatar copied in from md/tee or another tag
      --python tools/study_md_tee_run.py -- measure tag=E1 [form=v5] [frame=1200] [raking=0]
          render_tangerine_tide_md_tee.blender_main, then extra numbers (extra-<tag>.json)
  python tools/study_md_tee_run.py drape tag=E1 [form=v5] [fabric=interlock] [pd=7] [steps=...] [quality=0]
          [pd2=4 pd2_at=300] [grav=-29400 grav_from=600 grav_to=900] [selfcol=]
          tangerine_tide_md_tee.drape with the study's SIMULATE (the original's plus: simulation quality preset, a
          finer particle distance from a frame on, a gravity pulse between two frames)
  python tools/study_md_tee_run.py extra tag=E1 [frame=1200]
          the extra numbers alone (plain Python): V edge bow, bust profile between the apexes, small-scale noise
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
MDD = ROOT / "reference/game/tangerine-tide/md"
import os
STUDY = MDD / "tee-study" / os.environ.get("TEE_STUDY_ROUND", "")   # [round 2] TEE_STUDY_ROUND=round2
SOLE = -0.00676


def tagdir(opts):
    d = STUDY / opts["tag"]
    d.mkdir(parents=True, exist_ok=True)
    return d


def copy_form(d, opts):
    fv = opts.get("form", "")
    if not fv:
        return
    src = MDD / "tee" if opts.get("form_src", "tee") == "tee" else STUDY / opts["form_src"]
    for nm in (f"avatar-{fv}.obj", f"form-{fv}-body.obj"):
        if not (d / nm).exists():
            shutil.copy2(src / nm, d / nm)


def patch_tt(d):
    import tangerine_tide_md_tee as tt
    tt.D = d
    tt.pattern = lambda: json.loads((d / "tee.json").read_text(encoding="utf-8"))
    return tt


SIMULATE_STUDY = """
import pattern_api, fabric_api, utility_api, export_api, ApiTypes, time
log = {}
log["sewn"] = [pattern_api.AddSeamlinePairGroup(a, la, b, lb, True, same) for a, la, b, lb, same in PAIRS]
names = [fabric_api.GetFabricName(i) for i in range(fabric_api.GetFabricCount(False))]
stem = FABRIC.split("/")[-1][:-5]
if stem in names:
    fi = names.index(stem)
else:
    fabric_api.AddFabric(FABRIC); fi = fabric_api.GetFabricCount(False) - 1
log["fabric"] = fabric_api.GetFabricName(fi)
for p in range(pattern_api.GetPatternCount()):
    fabric_api.AssignFabricToPattern(fi, p, 1)
    pattern_api.SetParticleDistanceOfPattern(p, PD)
    pattern_api.SetPatternLayer(p, LAYER[p])
utility_api.SetSimulationLayerBasedCollisionDetection(True)
for p in FROZEN:
    pattern_api.SetPatternFreeze(p, True)
try:
    SHRINK
except NameError:
    SHRINK = []
for p, w in enumerate(SHRINK):
    if abs(w - 100) > .05:
        pattern_api.SetWidthShrinkagePercentage(p, w); pattern_api.SetHeightShrinkagePercentage(p, w)
log["shrink"] = SHRINK
if VSTAY:
    # [study E8] the V edges as elastic (a stay tape): rest length VSTAY x the edge's shrunk length
    import json as _j
    fp = [p for p in range(pattern_api.GetPatternCount()) if pattern_api.GetPatternPieceName(p) == "Front"][0]
    _d = _j.loads(pattern_api.GetPatternInputInformation(fp))["Pattern InputInformation"][0]
    _P = [(q["Point positionX"], q["Point positionY"]) for q in _d["PointList"][1:]]
    _L = [q["Line length"] for q in _d["LineList"][1:]]
    _cx = (min(p[0] for p in _P) + max(p[0] for p in _P)) / 2
    _ymax = max(p[1] for p in _P)
    _k = min((k for k, p in enumerate(_P) if abs(p[0] - _cx) < 20 and p[1] > 0.5 * _ymax), key=lambda k: _P[k][1])
    _w = (SHRINK[fp] if SHRINK else 100.0) / 100.0
    log["vstay"] = []
    for li in ((_k - 1) % len(_L), _k):
        pattern_api.SetPatternPieceElastic(fp, li, True)
        pattern_api.SetPatternPieceElasticTotalLength(fp, li, VSTAY * _w * _L[li])
        log["vstay"].append(dict(line=li, length=round(_L[li], 1), elastic_total=round(VSTAY * _w * _L[li], 1)))
utility_api.SetSimulationQuality(QUALITY, 0)
utility_api.SetSimulationGravity(-9800.0)
if SELFCOL:
    utility_api.SetSimulationSelfCollisionIterationCount(SELFCOL)
log["quality"] = str(utility_api.GetSimulationQuality())
def export(name):
    e = ApiTypes.ImportExportOption()
    e.bExportGarment = True; e.bExportAvatar = False; e.bThin = True; e.bSingleObject = False
    e.scale = 1.0; e.axisX = 0; e.axisY = 1; e.axisZ = 2
    export_api.ExportOBJ(DRAPE + name + ".obj", e)
def tris():
    return sum(int(pattern_api.GetMeshCountByType(p).get("Triangle", 0) or 0) for p in range(pattern_api.GetPatternCount()))
export("start")
done = 0
events = sorted(set(STEPS) | ({Q2_AT} if Q2_AT else set()) | ({PD2_AT} if PD2 else set()) | ({GRAV_FROM, GRAV_TO} if GRAV else set()))
for n in events:
    t = time.time(); utility_api.Simulate(n - done); log["sim_" + str(n) + "_s"] = round(time.time() - t, 1)
    done = n
    if Q2_AT and n == Q2_AT:
        # [study round 2] another simulation quality for the rest of the drape (2 = Fitting, the final settle)
        utility_api.SetSimulationQuality(Q2, 0); log["quality_from_" + str(n)] = str(utility_api.GetSimulationQuality())
    if PD2 and n == PD2_AT:
        for p in range(pattern_api.GetPatternCount()):
            if p not in FROZEN:
                pattern_api.SetParticleDistanceOfPattern(p, PD2)
        log["pd2_at"] = n
    if GRAV and n == GRAV_FROM:
        utility_api.SetSimulationGravity(GRAV); log["grav_on_at"] = n
    if GRAV and n == GRAV_TO:
        utility_api.SetSimulationGravity(-9800.0); log["grav_off_at"] = n
    if n in STEPS:
        export(str(n))
utility_api.SetSimulationGravity(-9800.0)
try:
    log["mesh_counts"] = [pattern_api.GetMeshCountByType(p) for p in range(pattern_api.GetPatternCount())]
except Exception as ex:
    log["mesh_counts"] = str(ex)
export_api.ExportZPrjW(ZPRJ, False)
result = log
"""


def drape(opts):
    import mdsew
    d = tagdir(opts)
    copy_form(d, opts)
    tt = patch_tt(d)
    extra = mdsew.md_vars(QUALITY=int(opts.get("quality", 0)), PD2=float(opts.get("pd2", 0)), PD2_AT=int(opts.get("pd2_at", 0)),
                          GRAV=float(opts.get("grav", 0)), GRAV_FROM=int(opts.get("grav_from", 0)),
                          GRAV_TO=int(opts.get("grav_to", 0)), SELFCOL=int(opts.get("selfcol", 0)),
                          VSTAY=float(opts.get("vstay", 0)), Q2=int(opts.get("q2", 0)),
                          Q2_AT=int(opts.get("q2_at", 0)))
    mdsew.SIMULATE = extra + SIMULATE_STUDY
    tt.drape(opts)
    (d / f"drape-{opts['tag']}-opts.json").write_text(json.dumps(opts, indent=1))


def blender(cmd, opts):
    d = tagdir(opts)
    if cmd == "form":
        import tangerine_tide_tee_form as tf
        tf.D = d
        if not (d / "true-body.obj").exists():
            shutil.copy2(MDD / "tee" / "true-body.obj", d / "true-body.obj")
        tf.BRIDGE_IN = float(opts.get("bridge_in", tf.BRIDGE_IN))
        tf.main()
    elif cmd == "pieces":
        copy_form(d, opts)
        tt = patch_tt(d)
        tt.pieces(opts)
    elif cmd == "measure":
        copy_form(d, opts)
        import render_tangerine_tide_md_tee as rt
        rt.D = d
        rt.PAT = d                                    # its tee.json; sheets() would also write here, not the project
        rt.blender_main(opts)
        extra(opts)


# ---------------------------------------------------------------------------------------------- extra numbers
def read_obj(path):
    V, UV, groups, cur = [], [], {}, None
    for line in open(path):
        if line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("g ") or line.startswith("o "):
            cur = line.split(None, 1)[1].strip()
        elif line.startswith("f "):
            groups.setdefault(cur, []).append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
    V = np.array(V)[:, [0, 2, 1]] * 0.001             # MD's OBJ (mm, y up) -> Blender metres (x, y front, z up)
    return V, groups


def extra(opts):
    """Numbers the tee's measure does not give: V edge bow (front view), the bust's profile between the apexes, small-
    scale noise. All in mm; heights cm above the sole. [measured, this study's own definitions]"""
    d = STUDY / opts["tag"]
    frame = opts.get("frame", "1200")
    V, G = read_obj(d / f"drape-{opts['tag']}-{frame}.obj")
    out = {"drape": f"drape-{opts['tag']}-{frame}.obj"}
    front = [g for g in G if g.lower().startswith("front")]
    back = [g for g in G if g.lower().startswith("back")]

    def piece(names):
        F = [f for g in names for f in G[g]]
        used = sorted({i for f in F for i in f})
        return F, np.array(used)
    zc = lambda z: (z - SOLE) * 100                    # noqa: E731
    # ---- V edge: boundary of the front between the neck points and the V point, |x| < 90, in front view (x, z)
    Ff, uf = piece(front)
    ec = {}
    for f in Ff:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            ec[k] = ec.get(k, 0) + 1
    bnd = np.array(sorted({v for e, c in ec.items() if c == 1 for v in e}))
    P = V[bnd]
    m = (zc(P[:, 2]) > 144.0) & (zc(P[:, 2]) < 157.5) & (np.abs(P[:, 0]) < 0.085) & (P[:, 1] > -0.02)
    Ve = P[m]
    if len(Ve) > 10:
        vpt = Ve[np.argmin(Ve[:, 2])]
        res = {}
        for side, sgn in (("her_left(+x)", 1), ("her_right(-x)", -1)):
            S_ = Ve[(Ve[:, 0] * sgn) >= -1e-4]
            top = S_[np.argmax(S_[:, 2])]
            a, b = np.array([vpt[0], vpt[2]]), np.array([top[0], top[2]])
            e = (b - a) / np.linalg.norm(b - a)
            q = S_[:, [0, 2]] - a
            t = q @ e
            inner = (t > 0.1 * np.linalg.norm(b - a)) & (t < 0.9 * np.linalg.norm(b - a))
            dev = (q[:, 0] * e[1] - q[:, 1] * e[0]) * 1000 * sgn          # + = bowed outward (away from the CF)
            res[side] = dict(bow_out_max_mm=round(float(dev[inner].max()), 2), bow_in_max_mm=round(float(-dev[inner].min()), 2),
                             chord_mm=round(float(np.linalg.norm(b - a) * 1000), 1), points=int(inner.sum()),
                             top_z_cm=round(float(zc(top[2])), 2))
        out["v_edge_front_view"] = dict(v_point_z_cm=round(float(zc(vpt[2])), 2), v_point_x_mm=round(float(vpt[0] * 1000), 2), **res,
                                        about="the front's free edge from the V point to the neck point seen from the front "
                                              "(x, z); deviation from the chord over its middle 80 %; + outward")
    # ---- the bust between the apexes: horizontal sections of the front, cloth y against x
    Pf = V[uf]
    bust = {}
    for z in (137.0, 139.6, 142.0):
        s = Pf[np.abs(zc(Pf[:, 2]) - z) < 0.25]
        s = s[(np.abs(s[:, 0]) < 0.12) & (s[:, 1] > 0.0)]
        if len(s) < 20:
            continue
        xs = np.arange(-0.11, 0.1101, 0.005)
        ys = np.array([s[np.abs(s[:, 0] - x) < 0.004, 1].max() if (np.abs(s[:, 0] - x) < 0.004).any() else np.nan for x in xs])
        ok = ~np.isnan(ys)
        iL, iR = np.nanargmax(np.where(xs > 0, ys, np.nan)), np.nanargmax(np.where(xs < 0, ys, np.nan))
        chord = ys[iR] + (ys[iL] - ys[iR]) * (xs - xs[iR]) / (xs[iL] - xs[iR])
        mid = (xs > xs[iR]) & (xs < xs[iL]) & ok
        dip = (chord - ys)[mid] * 1000
        bust[f"{z}"] = dict(apex_x_mm=[round(float(xs[iR] * 1000)), round(float(xs[iL] * 1000))],
                            apex_y_mm=[round(float(ys[iR] * 1000), 1), round(float(ys[iL] * 1000), 1)],
                            centre_dip_below_chord_mm=round(float(dip.max()), 2) if len(dip) else None,
                            profile_y_mm_every_10=[round(float(y_ * 1000), 1) if not np.isnan(y_) else None for y_ in ys[::2]])
    out["bust_between_apexes"] = dict(by_z_cm=bust, about="front sections at each height; the dip is how far the cloth "
                                      "at the centre lies behind the straight line between its two most forward points (0 = a bar)")
    # ---- small-scale noise: front belly (|x|<70, z 118-130, y>0) and lower back (|x|<70, z 118-130, y<0): the cloth's
    # radius about the torso axis minus its Gaussian-smoothed self (sigma 8 mm) on a (theta, z) grid
    def noise(Pp, front_side):
        Pp = Pp[(zc(Pp[:, 2]) > 118) & (zc(Pp[:, 2]) < 130) & (np.abs(Pp[:, 0]) < 0.07)]
        Pp = Pp[(Pp[:, 1] > 0.0) if front_side else (Pp[:, 1] < -0.03)]
        if len(Pp) < 50:
            return None
        r = np.hypot(Pp[:, 0], Pp[:, 1] + 0.010)
        res_ = []
        for p, rr in zip(Pp, r):
            dx, dz = (Pp[:, 0] - p[0]) * 1000, (Pp[:, 2] - p[2]) * 1000
            w = np.exp(-(dx ** 2 + dz ** 2) / (2 * 8.0 ** 2))
            k = w > 1e-3
            A = np.c_[np.ones(k.sum()), dx[k], dz[k], dx[k] ** 2, dx[k] * dz[k], dz[k] ** 2] * np.sqrt(w[k])[:, None]
            c = np.linalg.lstsq(A, r[k] * np.sqrt(w[k]), rcond=None)[0]
            res_.append(rr - c[0])
        res_ = np.array(res_) * 1000
        return dict(points=len(Pp), rms_mm=round(float(np.sqrt(np.mean(res_ ** 2))), 3),
                    p95_abs_mm=round(float(np.percentile(np.abs(res_), 95)), 3), max_abs_mm=round(float(np.abs(res_).max()), 3))
    out["noise_sigma8mm"] = dict(front_belly=noise(Pf, True), lower_back=noise(V[piece(back)[1]], False),
                                 about="radius about the torso axis minus a local quadratic in (x, z), Gaussian-weighted "
                                       "(sigma 8 mm), |x| < 70 mm, z 118-130")
    (d / f"extra-{opts['tag']}.json").write_text(json.dumps(out, indent=1))
    print("EXTRA", json.dumps(out)[:3000], flush=True)


def row(tag, src=None):
    """The study's key numbers for one drape (measure-<tag>.json + extra-<tag>.json)."""
    d = src or (STUDY / tag)
    M = json.loads((d / f"measure-{tag}.json").read_text())
    E = json.loads((d / f"extra-{tag}.json").read_text())
    f = M["stripe_zone_folds_mm"]
    st = {r["region"]: r for r in M["stretch"]}
    b = E["bust_between_apexes"]["by_z_cm"]
    ve = E["v_edge_front_view"]
    return {
        "tag": tag,
        "underarm_L_max/p95": f"{f['under the arm, her left']['max_abs_mm']:.2f}/{f['under the arm, her left']['p95_abs_mm']:.2f}",
        "underarm_R_max/p95": f"{f['under the arm, her right']['max_abs_mm']:.2f}/{f['under the arm, her right']['p95_abs_mm']:.2f}",
        "fold_z_L/R": f"{f['under the arm, her left']['at_z_cm']}/{f['under the arm, her right']['at_z_cm']}",
        "back_fold_max": f["back 120-240"]["max_abs_mm"], "front_fold_max": f["front +-60"]["max_abs_mm"],
        "bust_dip_137/139.6": f"{b.get('137.0', {}).get('centre_dip_below_chord_mm')}/{b.get('139.6', {}).get('centre_dip_below_chord_mm')}",
        "V_bow_L/R": f"{ve['her_left(+x)']['bow_out_max_mm']:.1f}/{ve['her_right(-x)']['bow_out_max_mm']:.1f}",
        "V_point/band_cm": f"{M['v_neck']['v_point_cm']}/{M['v_neck']['band_point_cm']}",
        "hem_mean/spread": f"{M['hem']['all']['mean_cm']}/{M['hem']['all']['spread_mm']}",
        "LR_p95/max": f"{M['left_right_mm']['p95']}/{M['left_right_mm']['max']}",
        "noise_front/back_rms": f"{E['noise_sigma8mm']['front_belly']['rms_mm']}/{E['noise_sigma8mm']['lower_back']['rms_mm']}",
        "crossings_self/true/avatar": f"{M['self_crossing_face_pairs']}/{M['true_body_crossing_face_pairs']}/{M['avatar_crossing_face_pairs']}",
        "front_bust_stretch_area%": st.get("front, underbust to underarm", {}).get("area_pct"),
        "sleeve_s_top/under_L": f"{M['sleeves']['sleeve_L']['s_top_mm']}/{M['sleeves']['sleeve_L']['s_under_mm']}",
        "underarm_z_front/back": f"{M['guides']['underarm']['front_mean_spread'][0]}/{M['guides']['underarm']['back_mean_spread'][0]}",
        "triangles": M["triangles"],
    }


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "table":
    _o = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)
    rows = []
    for t in _o["tags"].split(","):
        src = None
        rows.append(row(t, src))
    keys = list(rows[0])
    for k in keys:
        print(f"{k:28s}" + "".join(f"{str(r[k]):>22s}" for r in rows))
    (STUDY / "table.json").write_text(json.dumps(rows, indent=1))
    sys.exit(0)

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cmd = args[0] if args else ""
    opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
    if cmd == "drape":
        drape(opts)
    elif cmd == "extra":
        extra(opts)
    elif cmd in ("form", "pieces", "measure"):
        blender(cmd, opts)
    else:
        raise SystemExit(__doc__)
