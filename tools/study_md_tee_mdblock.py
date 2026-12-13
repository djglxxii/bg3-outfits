"""STUDY (2026-12-12, not production): Marvelous Designer's own women's set-in T-shirt block (New Assets/Modular
Library/Style Presets/Women/Basic Shirts, Set-In_Front Body, Set-In_Back Body, Set-In_Sleeves_1, Set-In_Collar; loaded
read-only with import_api.ImportFile) draped unmodified on MD's own avatar (FV2.1_Mia.avt, her default pose), as a
reference for how MD's own tee hangs. The pattern numbers were read with GetPatternInputInformation (q3 in the study).

  python tools/study_md_tee_mdblock.py measure
      Mia's girths and arm angle from mia-avatar.obj; the drape's fold depth under each arm (the same definition as the
      tee's measure: radius about the torso axis minus a local quadratic over 25 mm, z band under the arm) ->
      reference/game/tangerine-tide/md/tee-study/mdblock/mdblock-measure.json
  tools\\bin\\blender.cmd --background --factory-startup is NOT used; renders: tools/study_md_tee_sheet.py
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "reference/game/tangerine-tide/md/tee-study/mdblock"


def read(path, by_material=False):
    V, G, cur, mtl = [], {}, None, None
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line[:2] in ("o ", "g "):
            cur = line.split(None, 1)[1].strip()
        elif line.startswith("usemtl "):
            mtl = line.split(None, 1)[1].strip()
        elif line.startswith("f "):
            G.setdefault((cur, mtl) if by_material else cur, []).append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
    V = np.array(V)[:, [0, 2, 1]]           # mm: x, y (front +), z up
    return V, G


def hull_perimeter(P):
    P = np.unique(np.round(P, 3), axis=0)
    P = P[np.lexsort((P[:, 1], P[:, 0]))]

    def half(pts):
        h = []
        for p in pts:
            while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0])) <= 0:
                h.pop()
            h.append(p)
        return h
    H = np.array(half(P)[:-1] + half(P[::-1])[:-1]).reshape(-1, 2)
    if len(H) < 3:
        return 0.0, H
    return float(np.linalg.norm(np.roll(H, -1, 0) - H, axis=1).sum()), H


def measure():
    A, GA = read(D / "mia-avatar.obj", by_material=True)
    torso_i = sorted({i for (g, m), F in GA.items() if g == "body" and m.endswith("body3") for f in F for i in f})
    body_i = sorted({i for (g, m), F in GA.items() if g == "body" for f in F for i in f})
    shoe_i = sorted({i for (g, m), F in GA.items() if g.startswith("shoes") for f in F for i in f})
    # the avatar's front: +y or -y? the nose is the most forward point near the top
    # the face looks forward: the face material's vertices lie forward of the head's centre
    face_i = sorted({i for (g, m), F in GA.items() if g == "body" and m.endswith("face2") for f in F for i in f})
    front_sign = 1.0 if A[face_i, 1].mean() > 0 else -1.0
    A[:, 1] *= front_sign
    floor = float(A[shoe_i, 2].min())
    out = dict(avatar_height_mm=round(float(A[body_i, 2].max() - floor), 1), front_sign=front_sign,
               note="height: the body's top above the shoes' sole (the heels lift her); girths: the torso material only")
    TA = A[torso_i]
    rows = []
    for z in np.arange(floor + 900, floor + 1500, 5):
        T = TA[np.abs(TA[:, 2] - z) < 2.5]
        if len(T) < 20:
            continue
        per, _ = hull_perimeter(T[:, :2])
        rows.append((float(z - floor), per, float(np.abs(T[:, 0]).max())))
    rows = np.array(rows)
    # bust: the largest girth between 65 and 80 % of the height; waist: the smallest between 55 and 68 %
    H = out["avatar_height_mm"]
    b = rows[(rows[:, 0] > 0.68 * H) & (rows[:, 0] < 0.78 * H)]
    w = rows[(rows[:, 0] > 0.58 * H) & (rows[:, 0] < 0.66 * H)]
    out["bust"] = dict(z_mm=round(float(b[np.argmax(b[:, 1]), 0]), 1), girth_mm=round(float(b[:, 1].max()), 1))
    out["waist"] = dict(z_mm=round(float(w[np.argmin(w[:, 1]), 0]), 1), girth_mm=round(float(w[:, 1].min()), 1))
    # arm: vertices far out to her side at mid-arm (|x| > 250), a line fit: angle below horizontal
    arm = A[(A[:, 0] > 230) & (A[:, 0] < 420) & (A[:, 2] > 0.55 * H)]
    if len(arm) > 50:
        c = arm.mean(0)
        u = np.linalg.svd(arm - c)[2][0]
        u = u if u[0] > 0 else -u
        out["arm_axis_below_horizontal_deg"] = round(float(np.degrees(np.arcsin(-u[2]))), 1)
    # the drape: fold depth under each arm
    Vd, G = read(D / "drape-mdblock-1200.obj")
    Vd[:, 1] *= front_sign
    body = [g for g in G if not g.lower().startswith("sleeve") and not g.lower().startswith("rib")]
    used = sorted({i for g in body for f in G[g] for i in f})
    P = Vd[used]
    z0 = floor
    # the underarm: the lowest drape point of the sleeve seam region ~ the torso's armpit: use the bust height + 40 mm as
    # the top of the band, and 130 mm below it (the tee's band: z 128-138 under an underarm at 140.65)
    zb = out["bust"]["z_mm"] + z0
    res = {}
    for side, sg in (("her_left", 1), ("her_right", -1)):
        R = P[(P[:, 0] * sg > 0)]
        th = np.degrees(np.arctan2(R[:, 0] * sg, R[:, 1]))          # 0 front, 90 her side
        m = (th > 55) & (th < 125) & (R[:, 2] > zb - 110) & (R[:, 2] < zb + 15)
        Q = R[m]
        r = np.hypot(Q[:, 0], Q[:, 1])
        thq = np.radians(np.degrees(np.arctan2(Q[:, 0] * sg, Q[:, 1])))
        s = thq * np.median(r)
        resid = []
        for k in range(len(Q)):
            dx, dz = s - s[k], Q[:, 2] - Q[k, 2]
            near = dx ** 2 + dz ** 2 < 25 ** 2
            M = np.c_[np.ones(near.sum()), dx[near], dz[near], dx[near] ** 2, dx[near] * dz[near], dz[near] ** 2]
            cc = np.linalg.lstsq(M, r[near], rcond=None)[0]
            resid.append(r[k] - cc[0])
        resid = np.abs(np.array(resid))
        res[side] = dict(points=int(len(Q)), max_abs_mm=round(float(resid.max()), 2),
                         p95_abs_mm=round(float(np.percentile(resid, 95)), 2),
                         at_z_above_floor_mm=round(float(Q[np.argmax(resid), 2] - z0), 1))
    out["drape_folds_under_arm"] = dict(band="bust z - 110 to + 15 mm, 55-125 deg round from the front", **res)
    out["rows_every_5mm"] = np.round(rows, 1).tolist()
    (D / "mdblock-measure.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "rows_every_5mm"}, indent=1))


if __name__ == "__main__":
    if sys.argv[1:2] == ["measure"]:
        measure()
    else:
        raise SystemExit(__doc__)
