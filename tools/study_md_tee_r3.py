"""STUDY round 3 (copy of study_md_tee_r2.py pointed at round3) (2026-12-12, not production): the extra numbers for the round-2 drapes under
reference/game/tangerine-tide/md/tee-study/round2/<tag>/: round 1's REF-band fold metric (tee-study/cmpfold.py, the same
functions, imported unchanged) and the front/back stretch across the bust from measure-<tag>.json.

  python tools/study_md_tee_r2.py R0 R1 ...      -> round2/fold-same-metric.json, round2/table.json, a table on stdout
"""
import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "reference/game/tangerine-tide/md/tee-study"
R2 = STUDY / "round3"
sys.path.insert(0, str(ROOT / "tools"))
os.environ["TEE_STUDY_ROUND"] = "round3"


def cmpfold():
    """cmpfold.py's functions without running its main block (it would rewrite round 1's json)."""
    src = (STUDY / "cmpfold.py").read_text(encoding="utf-8")
    head = src.split("\nres = {}")[0]
    mod = type(sys)("cmpfold_r2")
    exec(compile(head, str(STUDY / "cmpfold.py"), "exec"), mod.__dict__)
    return mod


def refband(cf, tag):
    from study_md_tee_mdblock import read
    import numpy as np
    d = R2 / tag
    A2, G2 = read(str(d / "avatar-v5.obj"))
    A2 = A2 * 1000.0
    V2, H2 = read(str(d / f"drape-{tag}-1200.obj"))
    body2 = sorted({i for g in H2 if g in ("Front", "Back") for f in H2[g] for i in f})
    ap2 = cf.seam_low(V2, H2, ("Sleeve L", "Sleeve R"), ("Front", "Back"))
    c2 = A2[np.abs(A2[:, 2] - (ap2 - 60)) < 5]
    c2 = c2[np.abs(c2[:, 0]) < 150][:, :2]
    c2 = (c2.min(0) + c2.max(0)) / 2
    return dict(armpit_z=ap2, axis=c2.round(1).tolist(), folds=cf.folds(V2[body2], ap2, *c2))


def main(tags):
    import study_md_tee_run as sr
    sr.STUDY = R2
    cf = cmpfold()
    fsm = json.loads((R2 / "fold-same-metric.json").read_text()) if (R2 / "fold-same-metric.json").exists() else {}
    rows = json.loads((R2 / "table.json").read_text()) if (R2 / "table.json").exists() else []
    rows = [r for r in rows if r["tag"] not in tags]
    for t in tags:
        fsm[t] = refband(cf, t)
        r = sr.row(t)
        M = json.loads((R2 / t / f"measure-{t}.json").read_text())
        st = {x["region"]: x for x in M["stretch"]}
        f_, b_ = st["front, underbust to underarm"], st["back, underbust to underarm"]
        r["REF_band_L/R_max/p95"] = "{:.1f}/{:.1f} {:.1f}/{:.1f}".format(fsm[t]["folds"]["her_left"][0], fsm[t]["folds"]["her_left"][1],
                                                                         fsm[t]["folds"]["her_right"][0], fsm[t]["folds"]["her_right"][1])
        r["bust_stretch_area_F/B"] = f"{f_['area_pct']}/{b_['area_pct']}"
        r["bust_stretch_across_F/B"] = f"{f_['across_p50_pct']}/{b_['across_p50_pct']}"
        r["bust_stretch_along_F/B"] = f"{f_['along_p50_pct']}/{b_['along_p50_pct']}"
        sf, sb = st["front, stripe zone"], st["back, stripe zone"]
        r["stripe_across_F/B"] = f"{sf['across_p50_pct']}/{sb['across_p50_pct']}"
        r["sleeve_area_L/R"] = f"{st['sleeve L, all']['area_pct']}/{st['sleeve R, all']['area_pct']}"
        rows.append(r)
    order = {t: k for k, t in enumerate(["R0", "R0b", "R1", "R2", "R3", "R3b", "R4", "R5", "R6", "MDB"])}
    rows.sort(key=lambda r: order.get(r["tag"], 99))
    (R2 / "fold-same-metric.json").write_text(json.dumps(fsm, indent=1))
    (R2 / "table.json").write_text(json.dumps(rows, indent=1))
    keys = list(rows[0])
    for k in keys:
        print(f"{k:26s}" + "".join(f"{str(r.get(k)):>20s}" for r in rows))


if __name__ == "__main__":
    main(sys.argv[1:])
